"""
manifest.py — 作品manifest.jsonへの安全な読み書きを全Skillに提供。

公開API:
    load(production_dir)          — schema検証付き読み込み
    save_atomic(production_dir, m) — tmpfile+os.replaceで原子的書き込み
    mark_cut(production_dir, cut_id, field, value)
                                  — 排他ロック付き部分更新（race対策）
    is_done(production_dir, cut_id, stage) — 冪等性判定の単一定義
    validate(manifest)            — schemaに対する検証、違反リストを返す
    new_manifest_skeleton(production_id, title, format, language_target)
                                  — 新規作品の最小manifest雛形

依存: 標準ライブラリ + jsonschema (`pip install jsonschema`)
"""
from __future__ import annotations

import fcntl
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import jsonschema
except ImportError as e:
    raise RuntimeError(
        "jsonschema がインストールされていません。`pip install jsonschema` を実行してください。"
    ) from e

_SCHEMA_PATH = Path(__file__).parent / "manifest.schema.json"
_MANIFEST_FILENAME = "manifest.json"
_LOCK_FILENAME = "manifest.json.lock"


def _schema() -> dict[str, Any]:
    with _SCHEMA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _manifest_path(production_dir: Path | str) -> Path:
    return Path(production_dir) / _MANIFEST_FILENAME


def _lock_path(production_dir: Path | str) -> Path:
    return Path(production_dir) / _LOCK_FILENAME


class _ProductionLock:
    """save_atomic の os.replace で inode が変わるため、lock は manifest.json 本体ではなく
    manifest.json.lock 専用ファイルに掛ける（こちらは置換されない）。"""

    def __init__(self, production_dir: Path | str):
        self.lock_path = _lock_path(production_dir)
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self._fp = None

    def __enter__(self):
        self._fp = open(self.lock_path, "a+")
        fcntl.flock(self._fp.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        try:
            fcntl.flock(self._fp.fileno(), fcntl.LOCK_UN)
        finally:
            self._fp.close()


def validate(manifest: dict[str, Any]) -> list[str]:
    """schema違反を文字列リストで返す。空リスト = 完全に有効。"""
    validator = jsonschema.Draft202012Validator(_schema())
    errors = sorted(validator.iter_errors(manifest), key=lambda e: e.path)
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in errors]


def load(production_dir: Path | str) -> dict[str, Any]:
    path = _manifest_path(production_dir)
    with path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)
    errs = validate(manifest)
    if errs:
        raise ValueError(f"manifest schema違反 ({path}):\n  - " + "\n  - ".join(errs))
    return manifest


def save_atomic(production_dir: Path | str, manifest: dict[str, Any]) -> None:
    """tmpfileに書いてから os.replace で差し替え、書き込み中にreaderが半端なJSONを見ない。"""
    errs = validate(manifest)
    if errs:
        raise ValueError("save前のschema違反:\n  - " + "\n  - ".join(errs))
    target = _manifest_path(production_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".manifest.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, target)
    except Exception:
        try: os.unlink(tmp_path)
        except OSError: pass
        raise


def _find_cut(manifest: dict[str, Any], cut_id: str) -> dict[str, Any]:
    for cut in manifest["cuts"]:
        if cut["cut_id"] == cut_id:
            return cut
    raise KeyError(f"cut_id={cut_id} が manifest に見つかりません")


def mark_cut(
    production_dir: Path | str,
    cut_id: str,
    field: str,
    value: Any,
) -> None:
    """ロック付き read-modify-write で1カットの1フィールドを更新。

    field は cut直下のキー、または "images.start_frame" / "audio.dialogue" のドット記法。
    並列race対策のため manifest.json.lock を排他ロック中に read→modify→save_atomic を行う。
    """
    with _ProductionLock(production_dir):
        manifest = load(production_dir)
        cut = _find_cut(manifest, cut_id)
        if "." in field:
            head, tail = field.split(".", 1)
            if head not in cut or not isinstance(cut[head], dict):
                cut[head] = {}
            cut[head][tail] = value
        else:
            cut[field] = value
        errs = validate(manifest)
        if errs:
            raise ValueError(
                f"mark_cut後のschema違反 (cut_id={cut_id}, field={field}):\n  - "
                + "\n  - ".join(errs)
            )
        save_atomic(production_dir, manifest)


def is_done(production_dir: Path | str, cut_id: str, stage: str) -> bool:
    """指定カットの指定stageが完了しているかを単一の真実として判定。

    stage = "cut_image" / "cut_video" / "audio_dialogue" など。
    """
    manifest = load(production_dir)
    cut = _find_cut(manifest, cut_id)
    checks = {
        "cut_image":      lambda c: bool(c.get("images", {}).get("start_frame")) and bool(c.get("images", {}).get("main_frame")),
        "cut_video":      lambda c: bool(c.get("video")),
        "audio_dialogue": lambda c: bool(c.get("audio", {}).get("dialogue")),
        "audio_sfx":      lambda c: bool(c.get("audio", {}).get("sfx")),
    }
    if stage not in checks:
        raise ValueError(f"未知のstage: {stage}. 既知: {list(checks.keys())}")
    return checks[stage](cut)


def new_manifest_skeleton(
    production_id: str,
    title: str,
    format: str = "vertical-short",
    language_target: str = "JA",
) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    pending = lambda: {
        "status": "pending", "engine": None, "mode": None,
        "started_at": None, "completed_at": None, "error": None,
    }
    return {
        "production_id": production_id,
        "title": title,
        "format": format,
        "language_target": language_target,
        "subtitle_policy": {"burn": ["ja"], "sidecar": ["ja"]},
        "created_at": now,
        "stages": {
            "references": pending(), "cut_images": pending(), "cut_videos": pending(),
            "audio": pending(), "edit": pending(), "upload": pending(),
        },
        "characters": [],
        "locations": [],
        "cuts": [],
        "groups": [],
        "total_cost_usd": 0.0,
    }
