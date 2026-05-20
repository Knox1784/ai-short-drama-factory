#!/usr/bin/env python3
"""
render_references.py — world-asset-renderer のオーケストレータ

入力:
    productions/{slug}/00_inputs/world.md   ← Skill 2.5 出力 verbatim
    productions/{slug}/manifest.json        ← 状態追跡

処理:
    1. world.md から ```yaml character: ...``` / ```yaml location: ...``` ブロックを抽出
    2. manifest に登録（characters[], locations[]）
    3. 各アセットについて:
       - manifest.history で既に done なら skip
       - adapter (gpt-image-2 / nanobanana) で生成
       - PNG を 10_references/ に保存
       - manifest 更新（ref_image, engine, generated_at）
       - history に append
    4. stages.references.status を更新

CLI:
    render_references.py <production_dir> [--engine ENGINE] [--review] [--max-cost N] [--filter PATTERN] [--dry-run]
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

_ENGINES_DIR = Path(__file__).parent / "engines"
sys.path.insert(0, str(_ENGINES_DIR))

_YAML_BLOCK_RE = re.compile(
    r"```ya?ml\s*\n(.*?)\n```",
    re.DOTALL | re.IGNORECASE,
)


# ============================================================
# world.md パース
# ============================================================

def parse_world_md(world_md_path: Path) -> tuple[list[dict], list[dict]]:
    """world.md から character / location ブロックを抽出。

    Returns: (characters, locations)
    各 character: {name, display_name, visual_keywords, phases: [{phase_id, image_prompt}]}
    各 location:  {loc_id, image_prompt}
    """
    content = world_md_path.read_text(encoding="utf-8")
    characters: list[dict] = []
    locations: list[dict] = []

    for match in _YAML_BLOCK_RE.finditer(content):
        block = match.group(1)
        try:
            data = yaml.safe_load(block)
        except yaml.YAMLError:
            continue
        if not isinstance(data, dict):
            continue
        if "character" in data and isinstance(data["character"], dict):
            characters.append(data["character"])
        elif "location" in data and isinstance(data["location"], dict):
            locations.append(data["location"])

    return characters, locations


# ============================================================
# manifest 同期
# ============================================================

def sync_manifest_from_world(production_dir: Path, characters: list[dict], locations: list[dict]) -> None:
    """world.md パース結果を manifest.characters/locations に投影（既存エントリは保持）。"""
    m = mf.load(production_dir)
    existing_chars = {c["name"]: c for c in m["characters"]}
    existing_locs = {l["loc_id"]: l for l in m["locations"]}

    for char in characters:
        name = char["name"]
        phases = char.get("phases", [])
        if name not in existing_chars:
            existing_chars[name] = {
                "name": name,
                "display_name": char.get("display_name"),
                "voice_id": None,
                "phases": [],
            }
        existing_phase_ids = {p["phase_id"] for p in existing_chars[name]["phases"]}
        for ph in phases:
            if ph["phase_id"] not in existing_phase_ids:
                existing_chars[name]["phases"].append({
                    "phase_id": ph["phase_id"],
                    "ref_image": None,
                    "engine": None,
                    "generated_at": None,
                })

    for loc in locations:
        loc_id = loc["loc_id"]
        if loc_id not in existing_locs:
            existing_locs[loc_id] = {
                "loc_id": loc_id,
                "ref_image": None,
                "engine": None,
                "generated_at": None,
            }

    m["characters"] = list(existing_chars.values())
    m["locations"] = list(existing_locs.values())
    mf.save_atomic(production_dir, m)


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
# 生成1単位（キャラフェーズ or ロケ）
# ============================================================

def _resolve_face_refs(production_dir: Path, char_world: dict, phase_world: dict) -> list[Path]:
    """face_refs を解決。phase レベル優先、なければ character レベル。
    相対パスは production_dir 起点で絶対化。存在しないファイルは除外し警告。
    """
    raw = phase_world.get("face_refs") or char_world.get("face_refs") or []
    if not isinstance(raw, list):
        return []
    resolved: list[Path] = []
    for r in raw:
        p = Path(r)
        if not p.is_absolute():
            p = production_dir / p
        if p.exists():
            resolved.append(p)
        else:
            print(f"  WARN: face_ref not found: {p}")
    return resolved


def render_character_phase(
    production_dir: Path, char_world: dict, phase_world: dict,
    engine: str, review: bool, dry_run: bool,
) -> dict:
    name = char_world["name"]
    phase_id = phase_world["phase_id"]
    ref_path_rel = f"10_references/characters/{name}__{phase_id}.png"
    ref_path_abs = production_dir / ref_path_rel

    # 既に done か確認
    m = mf.load(production_dir)
    char_in_manifest = next((c for c in m["characters"] if c["name"] == name), None)
    if char_in_manifest:
        phase_in_manifest = next((p for p in char_in_manifest["phases"] if p["phase_id"] == phase_id), None)
        if phase_in_manifest and phase_in_manifest.get("ref_image") and ref_path_abs.exists():
            return {"action": "skip", "reason": "already_done", "file": ref_path_rel, "cost_usd": 0.0}

    image_prompt = phase_world.get("image_prompt", {}) or {}
    prompt = image_prompt.get("prompt", "")
    negative = image_prompt.get("negative_prompt")
    aspect = image_prompt.get("aspect_ratio", "1:1")

    # キャラの不変要素（visual_keywords）を prompt 末尾に追記
    visual_keywords = char_world.get("visual_keywords") or []
    if visual_keywords:
        prompt = f"{prompt}\n\nKey visual traits: {', '.join(visual_keywords)}"

    # 顔参照（face_refs）を解決。プロンプト本文には**顔記述を追加しない**
    # （ユーザー方針: テキスト顔記述は model を迷わせる。顔は refs 画像のみで条件付け）
    face_refs = _resolve_face_refs(production_dir, char_world, phase_world)

    if dry_run:
        return {"action": "dry_run", "would_call": engine, "prompt_chars": len(prompt),
                "aspect": aspect, "file": ref_path_rel, "cost_usd": 0.0,
                "face_refs": [str(p) for p in face_refs]}

    refs_label = f", refs={len(face_refs)}" if face_refs else ""
    print(f"  生成中: character {name} / {phase_id} → {engine} ({aspect}{refs_label})")
    adapter = get_adapter(engine)
    result = adapter.generate(prompt, negative, aspect, ref_path_abs, refs=face_refs or None)

    if review and result["ok"]:
        ans = input(f"    [{name}/{phase_id}] OK? (y=accept / n=reject / r=regenerate): ").strip().lower()
        if ans == "n":
            ref_path_abs.unlink(missing_ok=True)
            return {"action": "rejected", "file": None, "cost_usd": result["cost_usd"]}
        if ans == "r":
            return render_character_phase(production_dir, char_world, phase_world, engine, review, dry_run)

    if result["ok"]:
        engine_normalized = normalize_engine_name(engine)
        # manifest 更新（character の phase だけ書き換える操作は mark_cut では不可なので直接更新）
        m = mf.load(production_dir)
        for c in m["characters"]:
            if c["name"] != name:
                continue
            for p in c["phases"]:
                if p["phase_id"] == phase_id:
                    p["ref_image"] = ref_path_rel
                    p["engine"] = engine_normalized
                    p["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        m["total_cost_usd"] = round(m.get("total_cost_usd", 0.0) + result["cost_usd"], 4)
        mf.save_atomic(production_dir, m)

    return {
        "action": "generated" if result["ok"] else "failed",
        "file": ref_path_rel if result["ok"] else None,
        "cost_usd": result["cost_usd"],
        "error": result.get("error"),
        "engine_meta": result.get("engine_meta"),
    }


def render_location(
    production_dir: Path, loc_world: dict,
    engine: str, review: bool, dry_run: bool,
) -> dict:
    loc_id = loc_world["loc_id"]
    ref_path_rel = f"10_references/locations/{loc_id}.png"
    ref_path_abs = production_dir / ref_path_rel

    m = mf.load(production_dir)
    loc_in_manifest = next((l for l in m["locations"] if l["loc_id"] == loc_id), None)
    if loc_in_manifest and loc_in_manifest.get("ref_image") and ref_path_abs.exists():
        return {"action": "skip", "reason": "already_done", "file": ref_path_rel, "cost_usd": 0.0}

    image_prompt = loc_world.get("image_prompt", {}) or {}
    prompt = image_prompt.get("prompt", "")
    negative = image_prompt.get("negative_prompt")
    aspect = image_prompt.get("aspect_ratio", "9:16")

    if dry_run:
        return {"action": "dry_run", "would_call": engine, "prompt_chars": len(prompt),
                "aspect": aspect, "file": ref_path_rel, "cost_usd": 0.0}

    print(f"  生成中: location {loc_id} → {engine} ({aspect})")
    adapter = get_adapter(engine)
    result = adapter.generate(prompt, negative, aspect, ref_path_abs, refs=None)

    if review and result["ok"]:
        ans = input(f"    [{loc_id}] OK? (y/n/r): ").strip().lower()
        if ans == "n":
            ref_path_abs.unlink(missing_ok=True)
            return {"action": "rejected", "file": None, "cost_usd": result["cost_usd"]}
        if ans == "r":
            return render_location(production_dir, loc_world, engine, review, dry_run)

    if result["ok"]:
        engine_normalized = normalize_engine_name(engine)
        m = mf.load(production_dir)
        for l in m["locations"]:
            if l["loc_id"] == loc_id:
                l["ref_image"] = ref_path_rel
                l["engine"] = engine_normalized
                l["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        m["total_cost_usd"] = round(m.get("total_cost_usd", 0.0) + result["cost_usd"], 4)
        mf.save_atomic(production_dir, m)

    return {
        "action": "generated" if result["ok"] else "failed",
        "file": ref_path_rel if result["ok"] else None,
        "cost_usd": result["cost_usd"],
        "error": result.get("error"),
        "engine_meta": result.get("engine_meta"),
    }


# ============================================================
# メイン
# ============================================================

def update_stage_status(production_dir: Path, status: str, engine: str | None = None) -> None:
    m = mf.load(production_dir)
    s = m["stages"]["references"]
    s["status"] = status
    if engine:
        s["engine"] = engine
    if status == "in_progress" and not s.get("started_at"):
        s["started_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if status == "complete":
        s["completed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    mf.save_atomic(production_dir, m)


def main() -> int:
    p = argparse.ArgumentParser(description="world-asset-renderer オーケストレータ")
    p.add_argument("production_dir", type=Path, help="例: productions/2026/04/2026-04-27-daishogun-ep01")
    p.add_argument("--engine", default="gpt-image-2", help="gpt-image-2 / nanobanana")
    p.add_argument("--review", action="store_true", help="生成1枚ごとに operator確認")
    p.add_argument("--max-cost", type=float, default=10.0, help="累積コスト上限 USD")
    p.add_argument("--filter", default=None, help="特定キャラ/ロケのみ生成（部分一致）")
    p.add_argument("--dry-run", action="store_true", help="API呼ばずに manifest 投影と計画のみ表示")
    args = p.parse_args()

    production_dir = args.production_dir.resolve()
    if not (production_dir / "manifest.json").exists():
        print(f"ERROR: manifest.json が見つかりません: {production_dir}", file=sys.stderr)
        return 1

    world_md = production_dir / "00_inputs" / "world.md"
    if not world_md.exists():
        print(f"ERROR: 00_inputs/world.md が見つかりません: {world_md}", file=sys.stderr)
        return 1

    print(f"=== world.md パース: {world_md} ===")
    characters, locations = parse_world_md(world_md)
    print(f"  抽出: characters={len(characters)} locations={len(locations)}")
    if not characters and not locations:
        print("WARNING: world.md から ```yaml character: / location: ブロックが見つかりませんでした。")
        print("  Skill 2.5 の出力フォーマットを確認してください。")
        return 1

    print(f"=== manifest 同期 ===")
    sync_manifest_from_world(production_dir, characters, locations)
    update_stage_status(production_dir, "in_progress", normalize_engine_name(args.engine))

    print(f"=== 生成開始 (engine={args.engine}, --max-cost=${args.max_cost}, --review={args.review}, --dry-run={args.dry_run}) ===")
    cumulative_cost = 0.0
    summary = {"generated": [], "skipped": [], "failed": [], "rejected": []}

    # キャラ phases
    for char in characters:
        if args.filter and args.filter not in char.get("name", ""):
            continue
        for phase in char.get("phases", []) or []:
            if cumulative_cost >= args.max_cost:
                print(f"  --max-cost ${args.max_cost} 到達、abort")
                break
            r = render_character_phase(production_dir, char, phase, args.engine, args.review, args.dry_run)
            cumulative_cost += r.get("cost_usd", 0.0)
            label = f"{char['name']}/{phase['phase_id']}"
            face_info = f" [face_refs={len(r['face_refs'])}]" if r.get("face_refs") else ""
            print(f"    → {r['action']}: {r.get('file') or r.get('error') or r.get('reason')}{face_info}")
            if r["action"] == "generated":
                summary["generated"].append(label)
            elif r["action"] == "skip":
                summary["skipped"].append(label)
            elif r["action"] == "failed":
                summary["failed"].append((label, r.get("error")))
            elif r["action"] == "rejected":
                summary["rejected"].append(label)

    # locations
    for loc in locations:
        if args.filter and args.filter not in loc.get("loc_id", ""):
            continue
        if cumulative_cost >= args.max_cost:
            print(f"  --max-cost ${args.max_cost} 到達、abort")
            break
        r = render_location(production_dir, loc, args.engine, args.review, args.dry_run)
        cumulative_cost += r.get("cost_usd", 0.0)
        label = loc["loc_id"]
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
    all_chars_done = all(
        all(p.get("ref_image") for p in c.get("phases", []))
        for c in m["characters"]
    )
    all_locs_done = all(l.get("ref_image") for l in m["locations"])
    if all_chars_done and all_locs_done and not summary["failed"]:
        update_stage_status(production_dir, "complete")
    elif summary["failed"]:
        update_stage_status(production_dir, "failed" if not summary["generated"] and not summary["skipped"] else "in_progress")

    print()
    print("=== サマリ ===")
    print(f"  生成: {len(summary['generated'])} - {summary['generated']}")
    print(f"  skip: {len(summary['skipped'])} - {summary['skipped']}")
    print(f"  失敗: {len(summary['failed'])} - {summary['failed']}")
    print(f"  却下: {len(summary['rejected'])} - {summary['rejected']}")
    print(f"  累積コスト: ${cumulative_cost:.4f}")
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
