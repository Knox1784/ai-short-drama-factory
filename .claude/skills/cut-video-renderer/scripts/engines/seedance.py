"""
seedance.py — Seedance image-to-video adapter (Skill 8, 単独カット専用)

詳細仕様: ../references/seedance.md
共通インターフェース: generate_video(prompt, image_refs, duration_sec, output_path, multishot=False, ...) -> dict

multishot=True を渡された場合は error 返却 → orchestrator が Kling Omni に自動 fallback。
"""
from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# 単価（仮、references/seedance.md §6 で精査）
_COST_USD = {
    ("seedance-pro-v1", "720p"):  0.30,
    ("seedance-pro-v1", "1080p"): 0.50,
}

_RETRY_DELAYS_SEC = [0, 2, 8, 30]
_POLL_INTERVAL_SEC = 5
_POLL_TIMEOUT_SEC = 360

_DEFAULT_MODEL = "seedance-pro-v1"
_DEFAULT_RESOLUTION = "1080p"

_MIME_MAP = {
    ".png":  "image/png",
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


def _api_key() -> str:
    key = os.environ.get("SEEDANCE_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "SEEDANCE_API_KEY が未設定です。.env に追加してください（Phase 3 着手時にユーザーから受領）。"
        )
    return key


def _api_base() -> str:
    return os.environ.get("SEEDANCE_API_BASE", "https://api.seedance.com").rstrip("/")


def _model() -> str:
    return os.environ.get("SEEDANCE_MODEL", _DEFAULT_MODEL)


def _resolution() -> str:
    return os.environ.get("SEEDANCE_RESOLUTION", _DEFAULT_RESOLUTION)


def _b64_image(path: Path) -> str:
    suffix = path.suffix.lower()
    mime = _MIME_MAP.get(suffix, "image/png")
    data = path.read_bytes()
    if len(data) > 7 * 1024 * 1024:
        raise ValueError(f"image too large for inline ({len(data)} bytes > 7MB): {path}")
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def _cost() -> float:
    return _COST_USD.get((_model(), _resolution()), 0.50)


def generate_video(
    prompt: str,
    image_refs: list[Path],
    duration_sec: float,
    output_path: Path,
    multishot: bool = False,
    shot_durations: list[float] | None = None,
    aspect_ratio: str = "9:16",
    negative_prompt: str | None = None,
) -> dict[str, Any]:
    """Seedance で image-to-video 生成（単独カット専用）。

    multishot=True が渡されたら即時 error 返却（orchestrator が Kling Omni にフォールバック）。
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if multishot:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": "multishot_not_supported",
            "shot_boundaries": None,
            "engine_meta": {"hint": "Use kling-omni for grouped cuts"},
        }

    try:
        key = _api_key()
    except RuntimeError as e:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": "api_key_not_provided",
            "shot_boundaries": None,
            "engine_meta": {"hint": str(e)},
        }

    if not image_refs:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": "no_image_refs",
            "shot_boundaries": None,
            "engine_meta": {},
        }

    payload: dict[str, Any] = {
        "model": _model(),
        "first_frame": _b64_image(Path(image_refs[0])),
        "prompt": prompt,
        "duration_sec": int(round(duration_sec)),
        "aspect_ratio": aspect_ratio,
        "fps": 30,
        "seed": 0,
    }
    if len(image_refs) >= 2:
        payload["last_frame"] = _b64_image(Path(image_refs[1]))
    if negative_prompt:
        payload["negative_prompt"] = negative_prompt

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    url = f"{_api_base()}/v1/videos/generate"

    # submit
    submit_resp: dict[str, Any] | None = None
    last_err: str | None = None
    for attempt, wait in enumerate(_RETRY_DELAYS_SEC):
        if wait:
            time.sleep(wait)
        try:
            req = urllib.request.Request(
                url, data=json.dumps(payload).encode("utf-8"),
                headers=headers, method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                submit_resp = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            err_class = _classify_http_error(e.code, body)
            last_err = f"{err_class}: {body[:500]}"
            if err_class in ("moderation_blocked", "auth_failed", "bad_request"):
                return {
                    "ok": False, "file": None, "cost_usd": 0.0,
                    "error": last_err, "shot_boundaries": None,
                    "engine_meta": {"model": _model(), "phase": "submit"},
                }
        except urllib.error.URLError as e:
            last_err = f"url_error: {e.reason}"
        except Exception as e:
            last_err = f"unexpected_submit: {type(e).__name__}: {e}"

    if not submit_resp:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": last_err or "submit_failed",
            "shot_boundaries": None,
            "engine_meta": {"model": _model(), "phase": "submit"},
        }

    task_id = submit_resp.get("task_id") or submit_resp.get("id")
    if not task_id:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": f"no_task_id_in_submit_response: {json.dumps(submit_resp)[:500]}",
            "shot_boundaries": None,
            "engine_meta": {"model": _model()},
        }

    # poll
    poll_url = f"{_api_base()}/v1/videos/tasks/{task_id}"
    poll_req = urllib.request.Request(poll_url, headers={"Authorization": f"Bearer {key}"})
    elapsed = 0
    final_status: dict[str, Any] | None = None
    while elapsed < _POLL_TIMEOUT_SEC:
        try:
            with urllib.request.urlopen(poll_req, timeout=30) as resp:
                status = json.loads(resp.read().decode("utf-8"))
            s = status.get("status", "").lower()
            if s in ("completed", "success", "succeeded"):
                final_status = status
                break
            if s in ("failed", "error", "moderation_blocked"):
                return {
                    "ok": False, "file": None, "cost_usd": 0.0,
                    "error": f"task_{s}: {status.get('error') or json.dumps(status)[:400]}",
                    "shot_boundaries": None,
                    "engine_meta": {"model": _model(), "task_id": task_id},
                }
        except Exception as e:
            last_err = f"poll_error: {type(e).__name__}: {e}"
        time.sleep(_POLL_INTERVAL_SEC)
        elapsed += _POLL_INTERVAL_SEC

    if not final_status:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": f"poll_timeout after {_POLL_TIMEOUT_SEC}s: task_id={task_id}",
            "shot_boundaries": None,
            "engine_meta": {"model": _model(), "task_id": task_id},
        }

    video_url = (
        final_status.get("video_url")
        or (final_status.get("video") or {}).get("url")
        or final_status.get("output_url")
    )
    if not video_url:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": f"no_video_url_in_status: {json.dumps(final_status)[:500]}",
            "shot_boundaries": None,
            "engine_meta": {"model": _model(), "task_id": task_id},
        }
    try:
        with urllib.request.urlopen(video_url, timeout=180) as resp:
            output_path.write_bytes(resp.read())
    except Exception as e:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": f"download_failed: {type(e).__name__}: {e}",
            "shot_boundaries": None,
            "engine_meta": {"model": _model(), "task_id": task_id, "video_url": video_url},
        }

    return {
        "ok": True, "file": output_path, "cost_usd": _cost(),
        "error": None,
        "shot_boundaries": None,   # 単独カットなので常に None
        "engine_meta": {"model": _model(), "task_id": task_id},
    }


def _classify_http_error(code: int, body: str) -> str:
    body_lower = body.lower() if body else ""
    if code == 401 or code == 403:
        if "moderation" in body_lower or "safety" in body_lower:
            return "moderation_blocked"
        return "auth_failed"
    if code == 400:
        return "bad_request"
    if code == 429:
        return "rate_limit"
    if 500 <= code < 600:
        return "server_error"
    return f"http_{code}"
