#!/usr/bin/env python3
"""
render_videos.py — cut-video-renderer のオーケストレータ (Skill 8)

入力:
    productions/{slug}/00_inputs/video-prompts.md  ← Skill 5 出力 verbatim
    productions/{slug}/manifest.json               ← Skill 7 出力解決 + 状態追跡
    productions/{slug}/20_cut_images/{cut_id}/{start,main}_frame.png  ← Skill 7 出力

処理:
    1. video-prompts.md をパースして cut entries / group entries を抽出
    2. 各 cut/group の <<<image_N>>> スロットを manifest 経由で実 PNG パスに resolve
    3. プロンプトに Visual Signature を末尾自動注入
    4. cut.group_id 有無でエンジン分岐 (solo=Seedance / group=Kling Omni)
    5. adapter.generate_video(...) で MP4 生成
    6. グループは raw mp4 → split_multishot.sh で shot 別に分割
    7. manifest を更新 (cuts[*].video / groups[*].raw_video / split_videos)
    8. stages.cut_videos.status を更新

CLI:
    render_videos.py <production_dir>
        [--solo-engine seedance|kling-omni]
        [--group-engine kling-omni]
        [--review] [--max-cost N]
        [--filter CUT_OR_GROUP_ID] [--dry-run]
"""
from __future__ import annotations

import argparse
import importlib
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# プロジェクト lib/ を import path に追加
_PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_PROJECT_ROOT / "lib"))
import manifest as mf  # noqa: E402

# engines/ を import path に追加
_ENGINES_DIR = Path(__file__).parent / "engines"
sys.path.insert(0, str(_ENGINES_DIR))

# ============================================================
# Visual Signature 自動注入 (docs/visual-signature.md 第1節)
# ============================================================

_VISUAL_SIGNATURE_PATH = _PROJECT_ROOT / "docs" / "visual-signature.md"
_SIGNATURE_ANCHOR_KEY = "cinematic anamorphic photography"


def load_visual_signature() -> str:
    if not _VISUAL_SIGNATURE_PATH.exists():
        return ""
    content = _VISUAL_SIGNATURE_PATH.read_text(encoding="utf-8")
    sec1 = content.split("## 第1節:", 1)
    if len(sec1) < 2:
        return ""
    code_blocks = re.findall(r"```\s*\n(.*?)\n```", sec1[1], re.DOTALL)
    if not code_blocks:
        return ""
    return code_blocks[0].strip()


def inject_visual_signature(prompt: str, signature: str) -> str:
    if not signature:
        return prompt
    if _SIGNATURE_ANCHOR_KEY.lower() in prompt.lower():
        return prompt
    return f"{prompt.rstrip()}\n\n{signature}"


# ============================================================
# video-prompts.md パーサ
# ============================================================

# 単独カット: "## カット 1-S1-C1" / グループ: "## グループカット G1"
_HEAD_CUT_RE = re.compile(r"^##\s+カット\s+([0-9A-Za-z\-]+)\s*$", re.MULTILINE)
_HEAD_GROUP_RE = re.compile(r"^##\s+グループカット\s+(G[0-9]+)\s*$", re.MULTILINE)
_META_RE = re.compile(r"^-\s+(\w+):\s+(.+)$", re.MULTILINE)
_EN_PROMPT_RE = re.compile(
    r"###\s+EN\s+prompt\s*\n(.*?)(?=\n###\s+|\n##\s+|\Z)", re.DOTALL | re.IGNORECASE
)
_NEG_PROMPT_RE = re.compile(
    r"###\s+Negative\s+prompt\s*\n(.*?)(?=\n###\s+|\n##\s+|\Z)", re.DOTALL | re.IGNORECASE
)
_IMAGE_SLOT_RE = re.compile(r"<<<image_([0-9]+)>>>")


def parse_video_prompts(md_path: Path) -> dict[str, list[dict]]:
    """video-prompts.md をパースして cuts/groups リストを返す。

    Returns: {"cuts": [...], "groups": [...]}
        各 entry に id, type, meta(dict), en_prompt(str), negative_prompt(str|None)
    """
    if not md_path.exists():
        return {"cuts": [], "groups": []}
    content = md_path.read_text(encoding="utf-8")

    # セクション分割: ## (カット|グループカット) の見出しで chunk 化
    sections = []
    head_pattern = re.compile(
        r"^##\s+(カット|グループカット)\s+(\S+)\s*$", re.MULTILINE
    )
    matches = list(head_pattern.finditer(content))
    for i, m in enumerate(matches):
        kind = m.group(1)
        ident = m.group(2)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        body = content[start:end]
        sections.append({"kind": kind, "id": ident, "body": body})

    cuts: list[dict] = []
    groups: list[dict] = []

    for sec in sections:
        meta: dict[str, str] = {}
        for mm in _META_RE.finditer(sec["body"]):
            meta[mm.group(1).strip()] = mm.group(2).strip()

        en_match = _EN_PROMPT_RE.search(sec["body"])
        en_prompt = en_match.group(1).strip() if en_match else ""

        neg_match = _NEG_PROMPT_RE.search(sec["body"])
        neg_prompt = neg_match.group(1).strip() if neg_match else None

        entry = {
            "id": sec["id"],
            "kind": sec["kind"],
            "meta": meta,
            "en_prompt": en_prompt,
            "negative_prompt": neg_prompt,
        }
        if sec["kind"] == "カット":
            cuts.append(entry)
        else:
            groups.append(entry)

    return {"cuts": cuts, "groups": groups}


def _parse_shot_list(meta_value: str) -> list[str]:
    """'[1-S3-C8, 1-S3-C9]' → ['1-S3-C8', '1-S3-C9']"""
    s = meta_value.strip().strip("[]")
    return [x.strip() for x in s.split(",") if x.strip()]


# ============================================================
# manifest からタグ解決
# ============================================================

def resolve_cut_frames(manifest: dict, cut_id: str) -> tuple[Path | None, Path | None]:
    """manifest.cuts[*] から start_frame / main_frame の相対パスを取得。"""
    for c in manifest.get("cuts", []):
        if c.get("cut_id") == cut_id:
            imgs = c.get("images") or {}
            start = imgs.get("start_frame")
            main = imgs.get("main_frame")
            return (Path(start) if start else None, Path(main) if main else None)
    return (None, None)


def resolve_image_slots(
    production_dir: Path,
    manifest: dict,
    en_prompt: str,
    cut_id: str | None = None,
    group_shots: list[str] | None = None,
) -> tuple[list[Path], list[str]]:
    """<<<image_N>>> スロットを start/main PNG に解決。

    単独カット: cut_id 指定 → [start, main]
    グループ: group_shots = [cut_id_1, cut_id_2, ...] → [s1.start, s1.main, s2.start, s2.main, ...]

    Returns: (refs_paths, warnings)
    """
    refs: list[Path] = []
    warnings: list[str] = []

    if cut_id:
        # 単独カット
        start_rel, main_rel = resolve_cut_frames(manifest, cut_id)
        if start_rel:
            p = production_dir / start_rel
            if p.exists():
                refs.append(p)
            else:
                warnings.append(f"start_frame missing on disk: {start_rel}")
        else:
            warnings.append(f"start_frame unresolved in manifest: {cut_id}")
        if main_rel:
            p = production_dir / main_rel
            if p.exists():
                refs.append(p)
            else:
                warnings.append(f"main_frame missing on disk: {main_rel}")
        else:
            warnings.append(f"main_frame unresolved in manifest: {cut_id}")

    elif group_shots:
        for shot_cut_id in group_shots:
            start_rel, main_rel = resolve_cut_frames(manifest, shot_cut_id)
            for label, rel in (("start_frame", start_rel), ("main_frame", main_rel)):
                if rel:
                    p = production_dir / rel
                    if p.exists():
                        refs.append(p)
                    else:
                        warnings.append(f"{label} missing on disk: {rel}")
                else:
                    warnings.append(f"{label} unresolved in manifest: {shot_cut_id}")

    return refs, warnings


def strip_image_slots(text: str) -> str:
    """プロンプトから <<<image_N>>> を除去（refs として送るのでテキストには不要）"""
    text = _IMAGE_SLOT_RE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


# ============================================================
# adapter dispatch
# ============================================================

def get_adapter(engine: str):
    if engine in ("kling-omni", "kling_omni", "kling"):
        return importlib.import_module("kling_omni")
    if engine in ("seedance", "seedance-pro"):
        return importlib.import_module("seedance")
    raise ValueError(f"unknown engine: {engine}. options: kling-omni, seedance")


def normalize_engine_name(engine: str) -> str:
    if engine in ("kling-omni", "kling_omni", "kling"):
        return "kling-omni"
    if engine in ("seedance", "seedance-pro"):
        return "seedance"
    return engine


# ============================================================
# 単独カット 1 本生成
# ============================================================

def render_one_cut(
    production_dir: Path,
    cut_entry: dict,
    engine: str,
    review: bool,
    dry_run: bool,
) -> dict:
    cut_id = cut_entry["id"]
    out_path_rel = f"30_cut_videos/{cut_id}.mp4"
    out_path_abs = production_dir / out_path_rel

    m = mf.load(production_dir)

    # 既に done か
    cut_in_m = next((c for c in m.get("cuts", []) if c.get("cut_id") == cut_id), None)
    if cut_in_m and cut_in_m.get("video") and out_path_abs.exists():
        return {"action": "skip", "reason": "already_done", "file": out_path_rel, "cost_usd": 0.0}

    # image slots resolve
    refs, warnings = resolve_image_slots(production_dir, m, cut_entry["en_prompt"], cut_id=cut_id)
    for w in warnings:
        print(f"  WARN [{cut_id}]: {w}")

    if not refs:
        return {"action": "failed", "file": None, "cost_usd": 0.0,
                "error": "no_image_refs_resolved (Skill 7 を rerun してください)"}

    # prompt cleanup + Visual Signature 注入
    raw_prompt = cut_entry["en_prompt"]
    cleaned = strip_image_slots(raw_prompt)
    signature = load_visual_signature()
    final_prompt = inject_visual_signature(cleaned, signature)
    sig_injected = (final_prompt is not cleaned and len(final_prompt) > len(cleaned))

    # duration
    try:
        duration_sec = float(cut_entry["meta"].get("duration_sec", 3))
    except ValueError:
        duration_sec = 3.0

    if dry_run:
        return {"action": "dry_run", "would_call": engine, "duration": duration_sec,
                "ref_count": len(refs), "prompt_chars": len(final_prompt),
                "signature_injected": sig_injected, "file": out_path_rel,
                "cost_usd": 0.0}

    sig_marker = " [+sig]" if sig_injected else ""
    print(f"  生成中: {cut_id} → {engine} ({duration_sec}s, refs={len(refs)}{sig_marker})")
    adapter = get_adapter(engine)
    result = adapter.generate_video(
        prompt=final_prompt,
        image_refs=refs,
        duration_sec=duration_sec,
        output_path=out_path_abs,
        multishot=False,
        aspect_ratio="9:16",
        negative_prompt=cut_entry.get("negative_prompt"),
    )

    # multishot_not_supported (group が solo engine に来たケース) は orchestrator 側で処理する。
    # ここでは普通の error として返す。

    if review and result.get("ok"):
        ans = input(f"    [{cut_id}] OK? (y/n/r): ").strip().lower()
        if ans == "n":
            out_path_abs.unlink(missing_ok=True)
            return {"action": "rejected", "file": None, "cost_usd": result["cost_usd"]}
        if ans == "r":
            return render_one_cut(production_dir, cut_entry, engine, review, dry_run)

    if result.get("ok"):
        m = mf.load(production_dir)
        cuts = m.setdefault("cuts", [])
        cut_in_m = next((c for c in cuts if c.get("cut_id") == cut_id), None)
        if cut_in_m is None:
            cut_in_m = {
                "cut_id": cut_id,
                "duration_sec": duration_sec,
                "history": [],
            }
            cuts.append(cut_in_m)
        cut_in_m["video"] = out_path_rel
        cut_in_m.setdefault("history", []).append({
            "stage": "cut_videos",
            "engine": normalize_engine_name(engine),
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "ok",
            "cost_usd": result["cost_usd"],
        })
        m["total_cost_usd"] = round(m.get("total_cost_usd", 0.0) + result["cost_usd"], 4)
        mf.save_atomic(production_dir, m)

    return {
        "action": "generated" if result.get("ok") else "failed",
        "file": out_path_rel if result.get("ok") else None,
        "cost_usd": result.get("cost_usd", 0.0),
        "error": result.get("error"),
    }


# ============================================================
# グループカット 1 本生成 + split
# ============================================================

def render_one_group(
    production_dir: Path,
    group_entry: dict,
    engine: str,
    review: bool,
    dry_run: bool,
) -> dict:
    group_id = group_entry["id"]
    raw_path_rel = f"30_cut_videos/{group_id}__raw.mp4"
    raw_path_abs = production_dir / raw_path_rel

    m = mf.load(production_dir)

    # shots 抽出
    shots_meta = group_entry["meta"].get("shots", "")
    shots = _parse_shot_list(shots_meta)
    if not shots:
        return {"action": "failed", "file": None, "cost_usd": 0.0,
                "error": f"shots not declared in {group_id} meta"}

    # 既に done か（raw + 全 split_videos）
    group_in_m = next((g for g in m.get("groups", []) if g.get("group_id") == group_id), None)
    if group_in_m and group_in_m.get("raw_video") and raw_path_abs.exists():
        sv = group_in_m.get("split_videos") or {}
        if all(s in sv and (production_dir / sv[s]).exists() for s in shots):
            return {"action": "skip", "reason": "already_done",
                    "file": raw_path_rel, "cost_usd": 0.0}

    # image slots resolve（各 shot の start/main を 2N 枚分）
    refs, warnings = resolve_image_slots(production_dir, m, group_entry["en_prompt"],
                                          group_shots=shots)
    for w in warnings:
        print(f"  WARN [{group_id}]: {w}")

    if len(refs) != len(shots) * 2:
        return {"action": "failed", "file": None, "cost_usd": 0.0,
                "error": f"need {len(shots)*2} image refs, got {len(refs)}"}

    # prompt cleanup + Visual Signature 注入
    raw_prompt = group_entry["en_prompt"]
    cleaned = strip_image_slots(raw_prompt)
    signature = load_visual_signature()
    final_prompt = inject_visual_signature(cleaned, signature)
    sig_injected = (final_prompt is not cleaned and len(final_prompt) > len(cleaned))

    # shot durations: group_entry に総尺、各 shot は manifest.cuts[shot_id].duration_sec
    shot_durations: list[float] = []
    for shot_id in shots:
        cut = next((c for c in m.get("cuts", []) if c.get("cut_id") == shot_id), None)
        if cut and cut.get("duration_sec"):
            shot_durations.append(float(cut["duration_sec"]))
        else:
            shot_durations.append(3.0)
    total_duration = sum(shot_durations)

    if dry_run:
        return {"action": "dry_run", "would_call": engine, "shots": shots,
                "total_duration": total_duration, "shot_durations": shot_durations,
                "ref_count": len(refs), "prompt_chars": len(final_prompt),
                "signature_injected": sig_injected, "file": raw_path_rel,
                "cost_usd": 0.0}

    sig_marker = " [+sig]" if sig_injected else ""
    print(f"  生成中: {group_id} (multishot, {len(shots)} shots, {total_duration}s) → {engine}{sig_marker}")
    adapter = get_adapter(engine)
    result = adapter.generate_video(
        prompt=final_prompt,
        image_refs=refs,
        duration_sec=total_duration,
        output_path=raw_path_abs,
        multishot=True,
        shot_durations=shot_durations,
        aspect_ratio="9:16",
        negative_prompt=group_entry.get("negative_prompt"),
    )

    if not result.get("ok"):
        return {
            "action": "failed", "file": None,
            "cost_usd": result.get("cost_usd", 0.0),
            "error": result.get("error"),
        }

    if review:
        ans = input(f"    [{group_id} raw multishot] OK? (y/n/r): ").strip().lower()
        if ans == "n":
            raw_path_abs.unlink(missing_ok=True)
            return {"action": "rejected", "file": None, "cost_usd": result["cost_usd"]}
        if ans == "r":
            return render_one_group(production_dir, group_entry, engine, review, dry_run)

    # split
    boundaries = result.get("shot_boundaries")
    if not boundaries:
        # API から取れない → fallback: shot_durations 累積
        boundaries = []
        cum = 0.0
        for d in shot_durations[:-1]:
            cum += d
            boundaries.append(round(cum, 3))
        boundaries_source = "fallback"
    else:
        boundaries_source = "api"

    split_script = Path(__file__).parent / "split_multishot.sh"
    split_args = [
        str(split_script),
        str(raw_path_abs),
        group_id,
        *[str(b) for b in boundaries],
    ]
    print(f"  split: {' '.join(split_args[1:])} (source={boundaries_source})")
    try:
        subprocess.run(split_args, check=True, cwd=production_dir)
    except subprocess.CalledProcessError as e:
        return {"action": "failed", "file": None, "cost_usd": result["cost_usd"],
                "error": f"split_failed: {e}"}

    # split 結果を manifest に書く
    split_videos: dict[str, str] = {}
    labels = ["A", "B", "C", "D", "E"]
    for i, shot_id in enumerate(shots):
        rel = f"30_cut_videos/{group_id}__shot{labels[i]}.mp4"
        if (production_dir / rel).exists():
            split_videos[shot_id] = rel
        else:
            return {"action": "failed", "file": raw_path_rel, "cost_usd": result["cost_usd"],
                    "error": f"split_video_missing: {rel}"}

    m = mf.load(production_dir)
    groups = m.setdefault("groups", [])
    g = next((x for x in groups if x.get("group_id") == group_id), None)
    if g is None:
        g = {"group_id": group_id, "shots": shots}
        groups.append(g)
    g["raw_video"] = raw_path_rel
    g["split_videos"] = split_videos
    g["engine"] = normalize_engine_name(engine)

    # 各 shot の cut entry にも video パスを書く
    cuts = m.setdefault("cuts", [])
    for shot_id, rel in split_videos.items():
        c = next((x for x in cuts if x.get("cut_id") == shot_id), None)
        if c is None:
            c = {"cut_id": shot_id, "duration_sec": 3.0, "history": []}
            cuts.append(c)
        c["video"] = rel
        c["group_id"] = group_id
        # shot_label
        idx = shots.index(shot_id)
        c["shot_label"] = labels[idx]
        c.setdefault("history", []).append({
            "stage": "cut_videos:multishot_split",
            "engine": normalize_engine_name(engine),
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "ok",
            "cost_usd": 0.0,   # raw のコストは group 側で計上済み
        })

    # 1 group の API コストは raw 1 本分
    m["total_cost_usd"] = round(m.get("total_cost_usd", 0.0) + result["cost_usd"], 4)
    mf.save_atomic(production_dir, m)

    return {
        "action": "generated", "file": raw_path_rel,
        "split_files": list(split_videos.values()),
        "boundaries_source": boundaries_source,
        "cost_usd": result["cost_usd"],
    }


# ============================================================
# ステージ更新
# ============================================================

def update_stage_status(production_dir: Path, status: str, engine: str | None = None) -> None:
    m = mf.load(production_dir)
    stages = m.setdefault("stages", {})
    s = stages.setdefault("cut_videos", {})
    s["status"] = status
    if engine:
        s["engine"] = engine
    if status == "in_progress" and not s.get("started_at"):
        s["started_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if status == "complete":
        s["completed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    mf.save_atomic(production_dir, m)


# ============================================================
# メイン
# ============================================================

def main() -> int:
    p = argparse.ArgumentParser(description="cut-video-renderer (Skill 8) オーケストレータ")
    p.add_argument("production_dir", type=Path)
    p.add_argument("--solo-engine", default="seedance",
                   help="単独カット用 (seedance / kling-omni)")
    p.add_argument("--group-engine", default="kling-omni",
                   help="グループカット用 (kling-omni 必須)")
    p.add_argument("--review", action="store_true")
    p.add_argument("--max-cost", type=float, default=30.0)
    p.add_argument("--filter", default=None,
                   help="特定 cut_id または group_id のみ (例: 1-S1-C1, G1)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    production_dir = args.production_dir.resolve()
    if not (production_dir / "manifest.json").exists():
        print(f"ERROR: manifest.json が見つかりません: {production_dir}", file=sys.stderr)
        return 1

    md_path = production_dir / "00_inputs" / "video-prompts.md"
    if not md_path.exists():
        print(f"ERROR: 00_inputs/video-prompts.md が見つかりません: {md_path}", file=sys.stderr)
        print("  Skill 5 (video-prompt-generator) を先に走らせてください。", file=sys.stderr)
        return 1

    print(f"=== video-prompts.md パース: {md_path} ===")
    parsed = parse_video_prompts(md_path)
    cuts = parsed["cuts"]
    groups = parsed["groups"]
    print(f"  抽出: {len(cuts)} 単独カット, {len(groups)} グループカット")
    if not cuts and not groups:
        print("ERROR: video-prompts.md から cut/group entry が抽出できません。", file=sys.stderr)
        return 1

    update_stage_status(production_dir, "in_progress",
                        normalize_engine_name(args.solo_engine))

    print(f"=== 生成開始 (solo={args.solo_engine}, group={args.group_engine}, "
          f"--max-cost=${args.max_cost}, --review={args.review}, --dry-run={args.dry_run}) ===")

    cumulative_cost = 0.0
    summary = {"generated": [], "split": [], "skipped": [],
               "failed": [], "rejected": []}

    # 単独カット
    for cut in cuts:
        cut_id = cut["id"]
        # group_id 付きのカット (= グループの shot 単独エントリ) は skip：
        # グループ側で一括処理するため
        if cut["meta"].get("group_id") and cut["meta"]["group_id"] not in ("null", "None", ""):
            continue
        if args.filter and args.filter not in cut_id:
            continue
        if cumulative_cost >= args.max_cost:
            print(f"  --max-cost ${args.max_cost} 到達、abort")
            break

        r = render_one_cut(production_dir, cut, args.solo_engine, args.review, args.dry_run)
        cumulative_cost += r.get("cost_usd", 0.0)
        print(f"    → {r['action']}: {r.get('file') or r.get('error') or r.get('reason')}")
        if r["action"] == "generated":
            summary["generated"].append(cut_id)
        elif r["action"] == "skip":
            summary["skipped"].append(cut_id)
        elif r["action"] == "failed":
            summary["failed"].append((cut_id, r.get("error")))
        elif r["action"] == "rejected":
            summary["rejected"].append(cut_id)

    # グループカット
    for grp in groups:
        group_id = grp["id"]
        if args.filter and args.filter not in group_id:
            continue
        if cumulative_cost >= args.max_cost:
            print(f"  --max-cost ${args.max_cost} 到達、abort")
            break

        r = render_one_group(production_dir, grp, args.group_engine, args.review, args.dry_run)
        cumulative_cost += r.get("cost_usd", 0.0)
        print(f"    → {r['action']}: {r.get('file') or r.get('error') or r.get('reason')}")
        if r["action"] == "generated":
            summary["generated"].append(f"{group_id}__raw")
            for sf in r.get("split_files", []):
                summary["split"].append(sf)
        elif r["action"] == "skip":
            summary["skipped"].append(group_id)
        elif r["action"] == "failed":
            summary["failed"].append((group_id, r.get("error")))
        elif r["action"] == "rejected":
            summary["rejected"].append(group_id)

    # ステージ完了判定
    m = mf.load(production_dir)
    cuts_in_m = m.get("cuts", [])
    all_done = bool(cuts_in_m) and all(c.get("video") for c in cuts_in_m)
    if all_done and not summary["failed"]:
        update_stage_status(production_dir, "complete")
    elif summary["failed"] and not summary["generated"] and not summary["skipped"]:
        update_stage_status(production_dir, "failed")

    print()
    print("=== サマリ ===")
    print(f"  生成: {len(summary['generated'])} - {summary['generated'][:5]}{'...' if len(summary['generated']) > 5 else ''}")
    print(f"  split: {len(summary['split'])} - {summary['split'][:5]}{'...' if len(summary['split']) > 5 else ''}")
    print(f"  skip: {len(summary['skipped'])} - {summary['skipped'][:5]}{'...' if len(summary['skipped']) > 5 else ''}")
    print(f"  失敗: {len(summary['failed'])} - {summary['failed']}")
    print(f"  却下: {len(summary['rejected'])} - {summary['rejected']}")
    print(f"  累積コスト: ${cumulative_cost:.4f}")
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
