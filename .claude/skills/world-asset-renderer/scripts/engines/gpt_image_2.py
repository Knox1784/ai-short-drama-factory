"""
gpt_image_2.py — OpenAI 画像生成エンジン adapter

詳細仕様: ../references/gpt-image-2.md
共通インターフェース: generate(prompt, negative_prompt, aspect_ratio, output_path, refs) -> dict

実APIモデル: gpt-image-1 (2025年4月リリース、現行最新)
gpt-image-2 が利用可能になったら OPENAI_IMAGE_MODEL=gpt-image-2 で切替可能。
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

# 1:1 → 1024x1024 / 9:16 → 1024x1536（OpenAI最大が1536）
_ASPECT_TO_SIZE = {
    "1:1":  "1024x1024",
    "9:16": "1024x1536",
    "16:9": "1536x1024",
    "3:2":  "1536x1024",
    "2:3":  "1024x1536",
}

# 単価表（gpt-image-2.md §5）— quality=medium基準
_COST_USD = {
    ("1024x1024", "low"):    0.011,
    ("1024x1024", "medium"): 0.042,
    ("1024x1024", "high"):   0.167,
    ("1024x1536", "medium"): 0.063,
    ("1024x1536", "high"):   0.250,
    ("1536x1024", "medium"): 0.063,
    ("1536x1024", "high"):   0.250,
}

_API_URL_GENERATIONS = "https://api.openai.com/v1/images/generations"
_API_URL_EDITS       = "https://api.openai.com/v1/images/edits"
_RETRY_DELAYS_SEC    = [0, 2, 8, 30]


def _api_key() -> str:
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY が未設定です。.env を確認してください。")
    return key


def _model() -> str:
    return os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1")


def _quality() -> str:
    return os.environ.get("OPENAI_IMAGE_QUALITY", "medium")


def _post_json(url: str, payload: dict[str, Any], timeout: int = 120) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {_api_key()}",
            "Content-Type":  "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


_MODERATION_PATTERNS = (
    "content_policy",
    "moderation_blocked",
    "safety_violations",
    "safety system",
    "image_generation_user_error",
)


def _classify_error(status: int, body_text: str) -> str:
    body_lower = body_text.lower()
    if status == 400 and any(p in body_lower for p in _MODERATION_PATTERNS):
        return "moderation_blocked"
    if status in (401, 403):
        return "auth_failed"
    if status == 429:
        return "rate_limit"
    if status >= 500:
        return "server_error"
    if status == 400:
        return "bad_request"
    return f"http_{status}"


def generate(
    prompt: str,
    negative_prompt: str | None,
    aspect_ratio: str,
    output_path: Path,
    refs: list[Path] | None = None,
) -> dict[str, Any]:
    """OpenAI gpt-image-1/2 で画像を生成し output_path に保存。

    Returns: {
        "ok": bool,
        "file": Path | None,
        "cost_usd": float,
        "error": str | None,
        "engine_meta": {"model": str, "size": str, "quality": str, "revised_prompt": str | None}
    }
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if aspect_ratio not in _ASPECT_TO_SIZE:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": f"unsupported_aspect_ratio: {aspect_ratio}",
            "engine_meta": {},
        }
    size = _ASPECT_TO_SIZE[aspect_ratio]
    quality = _quality()
    cost = _COST_USD.get((size, quality), 0.05)

    # gpt-image-1 は negative_prompt 未サポート → prompt 末尾に "Avoid: ..." 連結
    final_prompt = prompt
    if negative_prompt and negative_prompt.strip():
        final_prompt = f"{prompt}\n\nAvoid: {negative_prompt.strip()}"

    if refs:
        # Skill 7 用パス。Skill 6 では None 想定。
        return _generate_with_refs(final_prompt, size, output_path, refs, cost)

    payload = {
        "model": _model(),
        "prompt": final_prompt,
        "n": 1,
        "size": size,
        "quality": quality,
        "output_format": "png",
    }

    last_error = None
    for attempt, wait in enumerate(_RETRY_DELAYS_SEC):
        if wait:
            time.sleep(wait)
        try:
            data = _post_json(_API_URL_GENERATIONS, payload)
            b64 = data["data"][0].get("b64_json")
            if not b64:
                last_error = "no_b64_in_response"
                continue
            output_path.write_bytes(base64.b64decode(b64))
            return {
                "ok": True,
                "file": output_path,
                "cost_usd": cost,
                "error": None,
                "engine_meta": {
                    "model": _model(),
                    "size": size,
                    "quality": quality,
                    "revised_prompt": data["data"][0].get("revised_prompt"),
                },
            }
        except urllib.error.HTTPError as e:
            body_text = e.read().decode("utf-8", errors="replace")
            err_class = _classify_error(e.code, body_text)
            last_error = f"{err_class}: {body_text[:500]}"
            # リトライ無意味なエラーは即抜ける
            if err_class in ("moderation_blocked", "auth_failed", "bad_request"):
                break
        except urllib.error.URLError as e:
            last_error = f"url_error: {e.reason}"
        except Exception as e:
            last_error = f"unexpected: {type(e).__name__}: {e}"

    return {
        "ok": False, "file": None, "cost_usd": 0.0,
        "error": last_error,
        "engine_meta": {"model": _model(), "size": size, "quality": quality},
    }


def _generate_with_refs(
    prompt: str,
    size: str,
    output_path: Path,
    refs: list[Path],
    cost: float,
) -> dict[str, Any]:
    """Skill 7用: /v1/images/edits で参照画像を渡してカット画像生成。

    OpenAI は単一参照のみサポート。複数 refs が来た場合は先頭1枚を使う。
    複数参照が必要なら nanobanana adapter を使うこと。
    """
    if not refs:
        return {"ok": False, "file": None, "cost_usd": 0.0, "error": "refs_empty", "engine_meta": {}}
    primary_ref = refs[0]
    if not primary_ref.exists():
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": f"ref_not_found: {primary_ref}",
            "engine_meta": {},
        }

    # 拡張子から MIME type を判定（OpenAI API は jpeg/png/webp 受付）
    suffix = primary_ref.suffix.lower()
    mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
    mime_type = mime_map.get(suffix, "image/png")

    # multipart/form-data 構築
    boundary = "----wrenderer" + str(int(time.time()))
    parts = []
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\n{_model()}\r\n")
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"prompt\"\r\n\r\n{prompt}\r\n")
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"n\"\r\n\r\n1\r\n")
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"size\"\r\n\r\n{size}\r\n")
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{primary_ref.name}\"\r\nContent-Type: {mime_type}\r\n\r\n")
    body_text = "".join(parts).encode("utf-8")
    body_image = primary_ref.read_bytes()
    body_close = f"\r\n--{boundary}--\r\n".encode("utf-8")
    body = body_text + body_image + body_close

    req = urllib.request.Request(
        _API_URL_EDITS,
        data=body,
        headers={
            "Authorization": f"Bearer {_api_key()}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )

    last_error = None
    for attempt, wait in enumerate(_RETRY_DELAYS_SEC):
        if wait:
            time.sleep(wait)
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            b64 = data["data"][0].get("b64_json")
            if not b64:
                last_error = "no_b64_in_response"
                continue
            output_path.write_bytes(base64.b64decode(b64))
            return {
                "ok": True, "file": output_path, "cost_usd": cost,
                "error": None,
                "engine_meta": {"model": _model(), "size": size, "ref_used": str(primary_ref)},
            }
        except urllib.error.HTTPError as e:
            body_text = e.read().decode("utf-8", errors="replace")
            err_class = _classify_error(e.code, body_text)
            last_error = f"{err_class}: {body_text[:500]}"
            if err_class in ("moderation_blocked", "auth_failed", "bad_request"):
                break
        except Exception as e:
            last_error = f"unexpected: {type(e).__name__}: {e}"

    return {
        "ok": False, "file": None, "cost_usd": 0.0,
        "error": last_error,
        "engine_meta": {"model": _model(), "size": size},
    }


# CLI として直接叩いて smoke test 可能
if __name__ == "__main__":
    import argparse, sys
    p = argparse.ArgumentParser(description="gpt-image-2 adapter smoke test")
    p.add_argument("prompt")
    p.add_argument("--out", type=Path, default=Path("/tmp/gpt_image_2_test.png"))
    p.add_argument("--aspect", default="1:1")
    p.add_argument("--negative", default=None)
    args = p.parse_args()
    result = generate(args.prompt, args.negative, args.aspect, args.out)
    print(json.dumps({k: str(v) if isinstance(v, Path) else v for k, v in result.items()}, indent=2, ensure_ascii=False))
    sys.exit(0 if result["ok"] else 1)
