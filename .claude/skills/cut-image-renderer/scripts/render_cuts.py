#!/usr/bin/env python3
"""
render_cuts.py — cut-image-renderer のオーケストレータ (Skill 7)

入力:
    productions/{slug}/00_inputs/image-prompts.yaml  ← Skill 4 出力 verbatim
    productions/{slug}/00_inputs/world.md            ← face_refs ソース
    productions/{slug}/manifest.json                 ← 状態追跡 + Skill 6 出力解決

処理（Identity Stack methodology）:
    1. image-prompts.yaml から各 cut entry を読む
    2. cut の reference_assets.characters[] / location からタグを取り出し manifest で解決
    3. **Identity Stack 構築**: world.md の character.face_refs + Phase 1 ref + location ref
    4. プロンプトから <<<...>>> タグを除去（テキスト本文だけ送る）
    5. adapter.generate(prompt, ..., refs=identity_stack) で 2 PNG 生成 (start_frame + main_frame)
    6. manifest.cuts[] を更新（images.start_frame / main_frame / history append）
    7. stages.cut_images.status を更新

CLI:
    render_cuts.py <production_dir>
        [--engine ENGINE] [--review] [--max-cost N]
        [--filter CUT_ID] [--frames start,main] [--dry-run]
"""
from __future__ import annotations

import argparse
import importlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as e:
    raise RuntimeError("PyYAML 未インストール。`pip install pyyaml` を実行してください。") from e

# プロジェクト lib/ を import path に追加
_PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_PROJECT_ROOT / "lib"))
import manifest as mf  # noqa: E402

# Skill 6 と engines/ を symlink 共有
_ENGINES_DIR = Path(__file__).parent / "engines"
sys.path.insert(0, str(_ENGINES_DIR))

# ============================================================
# Visual Signature 自動注入 (docs/visual-signature.md 第1節)
# ============================================================

_VISUAL_SIGNATURE_PATH = _PROJECT_ROOT / "docs" / "visual-signature.md"
_SIGNATURE_ANCHOR_KEY = "cinematic anamorphic photography"   # この語が prompt に既存なら二重注入しない


def load_visual_signature() -> str:
    """docs/visual-signature.md 第1節の短縮トークンブロックを抽出して返す。

    第1節の ``` ... ``` ブロックの中身がそのまま署名トークン。
    ファイル無しなら空文字列。
    """
    if not _VISUAL_SIGNATURE_PATH.exists():
        return ""
    content = _VISUAL_SIGNATURE_PATH.read_text(encoding="utf-8")
    # 第1節以降に出てくる最初の ``` ブロックを取る
    sec1 = content.split("## 第1節:", 1)
    if len(sec1) < 2:
        return ""
    code_blocks = re.findall(r"```\s*\n(.*?)\n```", sec1[1], re.DOTALL)
    if not code_blocks:
        return ""
    return code_blocks[0].strip()


def inject_visual_signature(prompt: str, signature: str) -> str:
    """prompt 末尾に Visual Signature を append。既に anchor key が含まれていればスキップ。"""
    if not signature:
        return prompt
    if _SIGNATURE_ANCHOR_KEY.lower() in prompt.lower():
        return prompt
    return f"{prompt.rstrip()}\n\n{signature}"


# ============================================================
# タグパース
# ============================================================

_TAG_CHAR_RE = re.compile(r"<<<character:([a-z0-9_-]+):(phase_[0-9]{2}_[a-z0-9_]+)>>>")
_TAG_LOC_RE  = re.compile(r"<<<location:(loc_[0-9]{2}_[a-z0-9_]+)>>>")


def parse_tags(text: str) -> tuple[list[tuple[str, str]], list[str]]:
    """テキスト中の <<<character:N:P>>> / <<<location:L>>> タグを抽出。
    Returns: ([(char_name, phase_id), ...], [loc_id, ...])
    """
    chars = [(m.group(1), m.group(2)) for m in _TAG_CHAR_RE.finditer(text)]
    locs  = [m.group(1) for m in _TAG_LOC_RE.finditer(text)]
    return chars, locs


def strip_tags(text: str) -> str:
    """プロンプトから <<<...>>> タグを除去（顔・場所はrefs画像から取るためテキストには不要）"""
    text = _TAG_CHAR_RE.sub("", text)
    text = _TAG_LOC_RE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


# ============================================================
# world.md から character.face_refs を取得
# ============================================================

_YAML_BLOCK_RE = re.compile(r"```ya?ml\s*\n(.*?)\n```", re.DOTALL | re.IGNORECASE)


def load_world_face_refs(world_md_path: Path) -> dict[str, list[str]]:
    """world.md の各 character.face_refs を {char_name: [path, ...]} として返す。"""
    if not world_md_path.exists():
        return {}
    content = world_md_path.read_text(encoding="utf-8")
    result: dict[str, list[str]] = {}
    for match in _YAML_BLOCK_RE.finditer(content):
        try:
            data = yaml.safe_load(match.group(1))
        except yaml.YAMLError:
            continue
        if not isinstance(data, dict):
            continue
        char = data.get("character")
        if not isinstance(char, dict):
            continue
        name = char.get("name")
        face_refs = char.get("face_refs")
        if name and isinstance(face_refs, list):
            result[name] = [str(r) for r in face_refs]
    return result


# ============================================================
# manifest からタグ解決
# ============================================================

def resolve_character_ref(manifest: dict, char_name: str, phase_id: str) -> Path | None:
    for c in manifest.get("characters", []):
        if c.get("name") == char_name:
            for p in c.get("phases", []):
                if p.get("phase_id") == phase_id:
                    rel = p.get("ref_image")
                    return Path(rel) if rel else None
    return None


def resolve_location_ref(manifest: dict, loc_id: str) -> Path | None:
    for l in manifest.get("locations", []):
        if l.get("loc_id") == loc_id:
            rel = l.get("ref_image")
            return Path(rel) if rel else None
    return None


# ============================================================
# Identity Stack 構築（核心）
# ============================================================

def build_identity_stack(
    production_dir: Path,
    manifest: dict,
    world_face_refs: dict[str, list[str]],
    cut_text: str,
    max_face_refs_per_char: int = 6,
    max_total_refs: int = 14,
) -> tuple[list[Path], list[str]]:
    """カットのプロンプト文から identity stack（refs リスト）を構築。

    Returns: (refs_paths, warnings)
        refs_paths は production_dir 起点の絶対 Path リスト
        warnings は欠損や警告のメッセージリスト
    """
    chars, locs = parse_tags(cut_text)
    refs: list[Path] = []
    warnings: list[str] = []

    # Layer 1: source_faces（character.face_refs から）
    for char_name, _phase_id in chars:
        face_refs_rel = world_face_refs.get(char_name, [])
        for fr in face_refs_rel[:max_face_refs_per_char]:
            p = production_dir / fr
            if p.exists():
                refs.append(p)
            else:
                warnings.append(f"face_ref not found: {fr}")
        if not face_refs_rel:
            warnings.append(f"no face_refs for character: {char_name}（顔保持を要求しない場合は OK）")

    # Layer 2: Phase 1 三面図 (character ref)
    for char_name, phase_id in chars:
        char_ref = resolve_character_ref(manifest, char_name, phase_id)
        if char_ref:
            p = production_dir / char_ref
            if p.exists():
                refs.append(p)
            else:
                warnings.append(f"character ref file missing: {char_ref}")
        else:
            warnings.append(f"character ref unresolved in manifest: {char_name}/{phase_id}")

    # Layer 3: location ref
    for loc_id in locs:
        loc_ref = resolve_location_ref(manifest, loc_id)
        if loc_ref:
            p = production_dir / loc_ref
            if p.exists():
                refs.append(p)
            else:
                warnings.append(f"location ref file missing: {loc_ref}")
        else:
            warnings.append(f"location ref unresolved in manifest: {loc_id}")

    # 重複除去（同じファイルパスが複数 cut で参照されることがある）
    seen = set()
    deduped: list[Path] = []
    for r in refs:
        if r not in seen:
            seen.add(r)
            deduped.append(r)

    # 14枚上限（Pro 公式）
    return deduped[:max_total_refs], warnings


# ============================================================
# image-prompts.yaml パース
# ============================================================

def parse_image_prompts(yaml_path: Path) -> list[dict]:
    """image-prompts.yaml をパースしてカットエントリのリストを返す。"""
    content = yaml_path.read_text(encoding="utf-8")
    data = yaml.safe_load(content)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # ヘッダー後にリストが入っているケースを想定
        for key in ("cuts", "prompts", "items"):
            if key in data and isinstance(data[key], list):
                return data[key]
        # 上記が無ければ、dict の値リストから list を探す
        for v in data.values():
            if isinstance(v, list) and v and isinstance(v[0], dict) and ("cut_number" in v[0] or "cut_id" in v[0]):
                return v
    return []


def normalize_cut_id(entry: dict) -> str:
    cid = entry.get("cut_id") or entry.get("cut_number") or ""
    return str(cid).strip()


# ============================================================
# adapter dispatch
# ============================================================

def get_adapter(engine: str):
    if engine in ("gpt-image-2", "gpt_image_2", "openai"):
        return importlib.import_module("gpt_image_2")
    if engine in ("nanobanana", "imagen", "gemini"):
        return importlib.import_module("nanobanana")
    raise ValueError(f"unknown engine: {engine}. options: gpt-image-2, nanobanana")


def normalize_engine_name(engine: str) -> str:
    if engine in ("gpt-image-2", "gpt_image_2", "openai"):
        return "gpt-image-2"
    if engine in ("nanobanana", "imagen", "gemini"):
        return "nanobanana"
    return engine


# ============================================================
# 1 frame 生成（start_frame または main_frame）
# ============================================================

def render_one_frame(
    production_dir: Path,
    cut_id: str,
    frame_name: str,            # "start_frame" or "main_frame"
    frame_def: dict,
    refs: list[Path],
    engine: str,
    review: bool,
    dry_run: bool,
    cut_entry: dict | None = None,   # 元 yaml の cut 全体（duration_sec 等）
) -> dict:
    out_path_rel = f"20_cut_images/{cut_id}/{frame_name}.png"
    out_path_abs = production_dir / out_path_rel

    # 既に done か確認
    m = mf.load(production_dir)
    cut_in_manifest = next((c for c in m.get("cuts", []) if c.get("cut_id") == cut_id), None)
    if cut_in_manifest:
        existing = (cut_in_manifest.get("images") or {}).get(frame_name)
        if existing and out_path_abs.exists():
            return {"action": "skip", "reason": "already_done", "file": out_path_rel, "cost_usd": 0.0}

    raw_prompt = frame_def.get("prompt", "") or ""
    cleaned_prompt = strip_tags(raw_prompt)
    # Visual Signature safety net: prompt 末尾に必ず cinematic look アンカーを注入
    signature = load_visual_signature()
    final_prompt = inject_visual_signature(cleaned_prompt, signature)
    signature_injected = final_prompt is not cleaned_prompt and len(final_prompt) > len(cleaned_prompt)
    negative = frame_def.get("negative_prompt")
    aspect = frame_def.get("aspect_ratio", "9:16")

    if dry_run:
        return {"action": "dry_run", "would_call": engine, "prompt_chars": len(final_prompt),
                "aspect": aspect, "file": out_path_rel, "cost_usd": 0.0,
                "ref_count": len(refs), "signature_injected": signature_injected}

    sig_marker = " [+sig]" if signature_injected else ""
    print(f"  生成中: {cut_id}/{frame_name} → {engine} ({aspect}, refs={len(refs)}{sig_marker})")
    adapter = get_adapter(engine)
    result = adapter.generate(final_prompt, negative, aspect, out_path_abs, refs=refs or None)

    if review and result["ok"]:
        ans = input(f"    [{cut_id}/{frame_name}] OK? (y/n/r): ").strip().lower()
        if ans == "n":
            out_path_abs.unlink(missing_ok=True)
            return {"action": "rejected", "file": None, "cost_usd": result["cost_usd"]}
        if ans == "r":
            return render_one_frame(production_dir, cut_id, frame_name, frame_def, refs, engine, review, dry_run)

    if result["ok"]:
        # cuts entry を upsert
        m = mf.load(production_dir)
        cuts = m.setdefault("cuts", [])
        cut_in_m = next((c for c in cuts if c.get("cut_id") == cut_id), None)
        if cut_in_m is None:
            ce = cut_entry or {}
            cut_in_m = {
                "cut_id": cut_id,
                "duration_sec": float(ce.get("duration_sec", 0)),
                "images": {},
                "history": [],
            }
            for fld in ("scene", "phase_id", "group_id", "shot_label"):
                v = ce.get(fld)
                if v is not None:
                    cut_in_m[fld] = v
            cuts.append(cut_in_m)
        cut_in_m.setdefault("images", {})[frame_name] = out_path_rel
        cut_in_m.setdefault("history", []).append({
            "stage": f"cut_images:{frame_name}",
            "engine": normalize_engine_name(engine),
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "ok",
            "cost_usd": result["cost_usd"],
        })
        m["total_cost_usd"] = round(m.get("total_cost_usd", 0.0) + result["cost_usd"], 4)
        mf.save_atomic(production_dir, m)

    return {
        "action": "generated" if result["ok"] else "failed",
        "file": out_path_rel if result["ok"] else None,
        "cost_usd": result["cost_usd"],
        "error": result.get("error"),
    }


# ============================================================
# ステージ更新
# ============================================================

def update_stage_status(production_dir: Path, status: str, engine: str | None = None) -> None:
    m = mf.load(production_dir)
    stages = m.setdefault("stages", {})
    s = stages.setdefault("cut_images", {})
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
    p = argparse.ArgumentParser(description="cut-image-renderer (Skill 7) オーケストレータ")
    p.add_argument("production_dir", type=Path)
    p.add_argument("--engine", default="nanobanana", help="nanobanana / gpt-image-2")
    p.add_argument("--review", action="store_true")
    p.add_argument("--max-cost", type=float, default=20.0)
    p.add_argument("--filter", default=None, help="特定 cut_id のみ (例: 1-S1-C1)")
    p.add_argument("--frames", default="start,main", help="生成するフレーム (start / main / start,main)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    production_dir = args.production_dir.resolve()
    if not (production_dir / "manifest.json").exists():
        print(f"ERROR: manifest.json が見つかりません: {production_dir}", file=sys.stderr)
        return 1

    yaml_path = production_dir / "00_inputs" / "image-prompts.yaml"
    if not yaml_path.exists():
        print(f"ERROR: 00_inputs/image-prompts.yaml が見つかりません: {yaml_path}", file=sys.stderr)
        print("  Skill 4 (image-prompt-generator) を先に走らせてください。", file=sys.stderr)
        return 1

    world_md = production_dir / "00_inputs" / "world.md"
    world_face_refs = load_world_face_refs(world_md)
    print(f"=== world.md face_refs: {[(k, len(v)) for k, v in world_face_refs.items()]} ===")

    print(f"=== image-prompts.yaml パース: {yaml_path} ===")
    cuts = parse_image_prompts(yaml_path)
    print(f"  抽出: {len(cuts)} cuts")
    if not cuts:
        print("ERROR: image-prompts.yaml から cut entry が抽出できません。", file=sys.stderr)
        return 1

    frames_to_render = [f.strip() for f in args.frames.split(",") if f.strip()]
    frames_to_render = [f"{f}_frame" if not f.endswith("_frame") else f for f in frames_to_render]

    update_stage_status(production_dir, "in_progress", normalize_engine_name(args.engine))

    print(f"=== 生成開始 (engine={args.engine}, frames={frames_to_render}, --max-cost=${args.max_cost}, --review={args.review}, --dry-run={args.dry_run}) ===")
    cumulative_cost = 0.0
    summary = {"generated": [], "skipped": [], "failed": [], "rejected": []}

    for cut_entry in cuts:
        cut_id = normalize_cut_id(cut_entry)
        if not cut_id:
            continue
        if args.filter and args.filter not in cut_id:
            continue
        if cumulative_cost >= args.max_cost:
            print(f"  --max-cost ${args.max_cost} 到達、abort")
            break

        # この cut で必要な refs を構築（start と main で同じ refs を使う）
        # cut entry のテキストを連結してタグ抽出
        m_now = mf.load(production_dir)
        ref_text = ""
        for fname in frames_to_render:
            ref_text += " " + (cut_entry.get(fname, {}) or {}).get("prompt", "")
        # reference_assets フィールドからもタグを拾う（プロンプト本文に欠けても OK）
        ra = cut_entry.get("reference_assets", {}) or {}
        for c in ra.get("characters", []) or []:
            ref_text += " " + (c.get("tag") or "")
        loc_ra = ra.get("location") or {}
        ref_text += " " + (loc_ra.get("tag") or "")

        refs, warnings = build_identity_stack(production_dir, m_now, world_face_refs, ref_text)
        for w in warnings:
            print(f"  WARN [{cut_id}]: {w}")

        for fname in frames_to_render:
            if cumulative_cost >= args.max_cost:
                break
            frame_def = cut_entry.get(fname)
            if not isinstance(frame_def, dict):
                continue
            r = render_one_frame(
                production_dir, cut_id, fname, frame_def, refs,
                args.engine, args.review, args.dry_run,
                cut_entry=cut_entry,
            )
            cumulative_cost += r.get("cost_usd", 0.0)
            label = f"{cut_id}/{fname}"
            print(f"    → {r['action']}: {r.get('file') or r.get('error') or r.get('reason')}")
            if r["action"] == "generated":
                summary["generated"].append(label)
            elif r["action"] == "skip":
                summary["skipped"].append(label)
            elif r["action"] == "failed":
                summary["failed"].append((label, r.get("error")))
            elif r["action"] == "rejected":
                summary["rejected"].append(label)

    # ステージ完了判定
    m = mf.load(production_dir)
    cuts_in_m = m.get("cuts", [])
    all_done = bool(cuts_in_m) and all(
        (c.get("images") or {}).get("start_frame") and (c.get("images") or {}).get("main_frame")
        for c in cuts_in_m
    )
    if all_done and not summary["failed"]:
        update_stage_status(production_dir, "complete")
    elif summary["failed"] and not summary["generated"] and not summary["skipped"]:
        update_stage_status(production_dir, "failed")

    print()
    print("=== サマリ ===")
    print(f"  生成: {len(summary['generated'])} - {summary['generated'][:5]}{'...' if len(summary['generated']) > 5 else ''}")
    print(f"  skip: {len(summary['skipped'])} - {summary['skipped'][:5]}{'...' if len(summary['skipped']) > 5 else ''}")
    print(f"  失敗: {len(summary['failed'])} - {summary['failed']}")
    print(f"  却下: {len(summary['rejected'])} - {summary['rejected']}")
    print(f"  累積コスト: ${cumulative_cost:.4f}")
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
