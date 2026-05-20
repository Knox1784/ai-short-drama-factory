"""
kling_omni.py — Kling Omni image-to-video adapter (Skill 8)

詳細仕様: ../references/kling-omni.md
共通インターフェース: generate_video(prompt, image_refs, duration_sec, output_path, multishot=False, ...) -> dict

公式 API 仕様未確定（2026-04-30 時点）。base URL / payload 形状は references/kling-omni.md
の前提で実装してあり、API キー受領後に smoke test で確定する。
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

# 単価（仮、references/kling-omni.md §6 で精査）
_COST_USD = {
    ("kling-omni-1.5", "720p",  "solo"):       0.50,
    ("kling-omni-1.5", "1080p", "solo"):       1.00,
    ("kling-omni-1.5", "720p",  "multishot"):  1.20,
    ("kling-omni-1.5", "1080p", "multishot"):  2.00,
}

_RETRY_DELAYS_SEC = [0, 2, 8, 30]
_POLL_INTERVAL_SEC = 5
_POLL_TIMEOUT_SEC = 600  # 10 分（multishot は重い）

_DEFAULT_MODEL = "kling-omni-1.5"
_DEFAULT_RESOLUTION = "1080p"

_MIME_MAP = {
    ".png":  "image/png",
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


def _api_key() -> str:
    key = os.environ.get("KLING_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "KLING_API_KEY が未設定です。.env に追加してください（Phase 3 着手時にユーザーから受領）。"
        )
    return key


def _api_base() -> str:
    return os.environ.get("KLING_API_BASE", "https://api.klingai.com").rstrip("/")


def _model() -> str:
    return os.environ.get("KLING_OMNI_MODEL", _DEFAULT_MODEL)


def _resolution() -> str:
    return os.environ.get("KLING_RESOLUTION", _DEFAULT_RESOLUTION)


def _b64_image(path: Path) -> str:
    suffix = path.suffix.lower()
    mime = _MIME_MAP.get(suffix, "image/png")
    data = path.read_bytes()
    if len(data) > 7 * 1024 * 1024:
        raise ValueError(f"image too large for inline ({len(data)} bytes > 7MB): {path}")
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def _cost(multishot: bool) -> float:
    key = (_model(), _resolution(), "multishot" if multishot else "solo")
    return _COST_USD.get(key, 1.0)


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
    """Kling Omni で image-to-video / Multi-shot 生成。

    image_refs:
      - solo: [start_frame, main_frame] の 2 枚
      - multishot: [s1.start, s1.main, s2.start, s2.main, ...] の 2N 枚
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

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

    if multishot:
        return _generate_multishot(
            prompt, image_refs, duration_sec, shot_durations or [],
            output_path, aspect_ratio, negative_prompt, key,
        )
    return _generate_solo(
        prompt, image_refs, duration_sec, output_path, aspect_ratio, negative_prompt, key,
    )


# ============================================================
# 単独カット
# ============================================================

def _generate_solo(
    prompt: str,
    image_refs: list[Path],
    duration_sec: float,
    output_path: Path,
    aspect_ratio: str,
    negative_prompt: str | None,
    key: str,
) -> dict[str, Any]:
    if len(image_refs) < 1:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": "need_at_least_start_frame",
            "shot_boundaries": None,
            "engine_meta": {"model": _model()},
        }
    payload: dict[str, Any] = {
        "model": _model(),
        "image": _b64_image(Path(image_refs[0])),
        "prompt": prompt,
        "duration": int(round(duration_sec)),
        "aspect_ratio": aspect_ratio,
        "cfg_scale": 0.5,
    }
    if len(image_refs) >= 2:
        payload["image_tail"] = _b64_image(Path(image_refs[1]))
    if negative_prompt:
        payload["negative_prompt"] = negative_prompt

    url = f"{_api_base()}/v1/videos/image2video"
    return _submit_and_poll(url, payload, key, output_path, multishot=False)


# ============================================================
# Multi-shot（グループカット）
# ============================================================

def _generate_multishot(
    prompt: str,
    image_refs: list[Path],
    total_duration_sec: float,
    shot_durations: list[float],
    output_path: Path,
    aspect_ratio: str,
    negative_prompt: str | None,
    key: str,
) -> dict[str, Any]:
    if len(image_refs) % 2 != 0 or len(image_refs) < 4:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": "multishot_needs_2N_image_refs (start+main per shot)",
            "shot_boundaries": None,
            "engine_meta": {"model": _model()},
        }
    n_shots = len(image_refs) // 2
    if not shot_durations or len(shot_durations) != n_shots:
        # 均等割り fallback
        per = total_duration_sec / n_shots
        shot_durations = [per] * n_shots

    shots: list[dict[str, Any]] = []
    for i in range(n_shots):
        start = Path(image_refs[i * 2])
        main = Path(image_refs[i * 2 + 1])
        shots.append({
            "image": _b64_image(start),
            "image_tail": _b64_image(main),
            "duration": int(round(shot_durations[i])),
            "prompt_segment": f"Shot {chr(ord('A') + i)}",
        })

    payload: dict[str, Any] = {
        "model": _model(),
        "shots": shots,
        "global_prompt": prompt,
        "aspect_ratio": aspect_ratio,
    }
    if negative_prompt:
        payload["negative_prompt"] = negative_prompt

    url = f"{_api_base()}/v1/videos/multishot"
    return _submit_and_poll(url, payload, key, output_path, multishot=True,
                            fallback_boundaries=_compute_boundaries(shot_durations))


def _compute_boundaries(durations: list[float]) -> list[float]:
    """累積秒で shot 境界を返す（最後のは含めない）。
    例: [3, 3] → [3.0]、[2, 3, 4] → [2.0, 5.0]
    """
    boundaries: list[float] = []
    cumulative = 0.0
    for d in durations[:-1]:
        cumulative += d
        boundaries.append(round(cumulative, 3))
    return boundaries


# ============================================================
# 共通: submit → poll → download
# ============================================================

def _submit_and_poll(
    url: str,
    payload: dict[str, Any],
    key: str,
    output_path: Path,
    multishot: bool,
    fallback_boundaries: list[float] | None = None,
) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }

    # submit
    last_err: str | None = None
    submit_resp: dict[str, Any] | None = None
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
            # 一時的なエラーは無視して polling 継続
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

    # video URL → download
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

    # shot 境界（API 取得 → fallback）
    boundaries = final_status.get("shot_boundaries")
    if boundaries is None and multishot:
        boundaries = fallback_boundaries
    boundaries_source = "api" if final_status.get("shot_boundaries") is not None else (
        "fallback" if multishot else None
    )

    return {
        "ok": True, "file": output_path, "cost_usd": _cost(multishot),
        "error": None,
        "shot_boundaries": boundaries,
        "engine_meta": {
            "model": _model(), "task_id": task_id,
            "boundaries_source": boundaries_source,
        },
    }


# ============================================================
# HTTP error classification
# ============================================================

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
