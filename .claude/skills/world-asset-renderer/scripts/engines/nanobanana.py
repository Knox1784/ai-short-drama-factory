"""
nanobanana.py — Google Nanobanana Pro / Imagen 4 adapter

詳細仕様: ../references/nanobanana.md
共通インターフェース: generate(prompt, negative_prompt, aspect_ratio, output_path, refs) -> dict

主力モデル: gemini-3-pro-image-preview （Nano Banana Pro、識別性最優先）
fallback: imagen-4.0-generate-preview-05-20 / gemini-2.5-flash-image-preview

REST API は camelCase。snake_case で送ると silently 無視されるので注意。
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

# 単価表（references/nanobanana.md §5、2026-04-29時点）
_COST_USD = {
    ("gemini-3-pro-image-preview", "512"): 0.0335,
    ("gemini-3-pro-image-preview", "1K"):  0.067,
    ("gemini-3-pro-image-preview", "2K"):  0.134,
    ("gemini-3-pro-image-preview", "4K"):  0.27,
    ("gemini-2.5-flash-image-preview", "_any"): 0.039,
    ("imagen-4.0-standard", "_any"): 0.04,
    ("imagen-4.0-ultra",    "_any"): 0.06,
}

_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
_API_URL_IMAGEN = f"{_API_BASE}/imagen-4.0-generate-preview-05-20:predict"

_RETRY_DELAYS_SEC = [0, 2, 8, 30]

_PRO_MODEL_DEFAULT = "gemini-3-pro-image-preview"
_FLASH_MODEL = "gemini-2.5-flash-image-preview"

# 画像 MIME 判定
_MIME_MAP = {
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png":  "image/png",
    ".webp": "image/webp",
    ".heic": "image/heic",
    ".heif": "image/heif",
}


def _api_key() -> str:
    key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "GOOGLE_API_KEY が未設定です。.env に追加してください。"
        )
    return key


def _model() -> str:
    return os.environ.get("NANOBANANA_MODEL", _PRO_MODEL_DEFAULT)


def _image_size() -> str:
    return os.environ.get("NANOBANANA_IMAGE_SIZE", "2K")


def _temperature() -> float:
    try:
        return float(os.environ.get("NANOBANANA_TEMPERATURE", "0.4"))
    except ValueError:
        return 0.4


def _is_pro_or_flash(model: str) -> bool:
    """Gemini API (generateContent) を使うモデルか。Imagen は predict なので別。"""
    return "gemini" in model and "image" in model


def _cost_for(model: str, image_size: str) -> float:
    return _COST_USD.get((model, image_size)) or _COST_USD.get((model, "_any"), 0.05)


def generate(
    prompt: str,
    negative_prompt: str | None,
    aspect_ratio: str,
    output_path: Path,
    refs: list[Path] | None = None,
) -> dict[str, Any]:
    """Nanobanana Pro / Imagen 4 で画像生成。

    refs が指定されていれば multi-image 入力（Pro / Flash のみ対応、Imagen は ref無視）。
    APIキー未設定時は ok=False, error="api_key_not_provided" を返す。
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        key = _api_key()
    except RuntimeError as e:
        return {
            "ok": False, "file": None, "cost_usd": 0.0,
            "error": "api_key_not_provided",
            "engine_meta": {"hint": str(e)},
        }

    # negative_prompt は API 未サポート → prompt 末尾に "Avoid: ..." として連結
    final_prompt = prompt
    if negative_prompt and negative_prompt.strip():
        final_prompt = f"{prompt}\n\nAvoid: {negative_prompt.strip()}"

    model = _model()

    if _is_pro_or_flash(model):
        return _generate_gemini(final_prompt, aspect_ratio, output_path, refs, key, model)
    # Imagen 4 fallback path（refs は無視）
    return _generate_imagen(final_prompt, aspect_ratio, output_path, key, model)


# ============================================================
# Nanobanana Pro / Flash (generateContent endpoint)
# ============================================================

def _generate_gemini(
    prompt: str,
    aspect_ratio: str,
    output_path: Path,
    refs: list[Path] | None,
    key: str,
    model: str,
) -> dict[str, Any]:
    image_size = _image_size()
    cost = _cost_for(model, image_size)

    parts: list[dict[str, Any]] = [{"text": prompt}]

    # multi-image 入力（最大14枚、Pro公式上限）
    if refs:
        for i, ref in enumerate(refs[:14]):
            ref_path = Path(ref)
            if not ref_path.exists():
                return {
                    "ok": False, "file": None, "cost_usd": 0.0,
                    "error": f"ref_not_found: {ref_path}",
                    "engine_meta": {"model": model},
                }
            suffix = ref_path.suffix.lower()
            mime = _MIME_MAP.get(suffix, "image/jpeg")
            data = ref_path.read_bytes()
            if len(data) > 7 * 1024 * 1024:
                # 7MB inline 上限 → 簡易対応として警告のみ（GCS file API 未実装）
                return {
                    "ok": False, "file": None, "cost_usd": 0.0,
                    "error": f"ref_too_large: {ref_path.name} ({len(data)} bytes, max 7MB inline)",
                    "engine_meta": {"model": model},
                }
            b64 = base64.b64encode(data).decode("ascii")
            parts.append({"inline_data": {"mime_type": mime, "data": b64}})

    payload: dict[str, Any] = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {
                "aspectRatio": aspect_ratio,
                "imageSize": image_size,
            },
            "temperature": _temperature(),
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT",  "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",  "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HARASSMENT",         "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH",        "threshold": "BLOCK_ONLY_HIGH"},
        ],
    }

    url = f"{_API_BASE}/{model}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": key,
        },
        method="POST",
    )

    last_error: str | None = None
    for attempt, wait in enumerate(_RETRY_DELAYS_SEC):
        if wait:
            time.sleep(wait)
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body_text = e.read().decode("utf-8", errors="replace")
            err_class = _classify_http_error(e.code, body_text)
            last_error = f"{err_class}: {body_text[:500]}"
            if err_class in ("moderation_blocked", "auth_failed", "bad_request"):
                break
            continue
        except urllib.error.URLError as e:
            last_error = f"url_error: {e.reason}"
            continue
        except Exception as e:
            last_error = f"unexpected: {type(e).__name__}: {e}"
            continue

        # 成功レスポンスの解析
        candidates = data.get("candidates") or []
        if not candidates:
            last_error = f"no_candidates: {json.dumps(data)[:500]}"
            continue
        cand = candidates[0]
        finish = cand.get("finishReason")
        if finish in ("SAFETY", "IMAGE_SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST"):
            last_error = f"moderation_blocked: finishReason={finish}"
            break
        content = cand.get("content") or {}
        cand_parts = content.get("parts") or []
        b64 = None
        for p in cand_parts:
            inline = p.get("inline_data") or p.get("inlineData")  # camel/snake どちらでも拾う
            if inline and inline.get("data"):
                b64 = inline["data"]
                break
        if not b64:
            last_error = f"no_image_in_response: finishReason={finish}, parts_keys={[list(p.keys()) for p in cand_parts]}"
            continue

        output_path.write_bytes(base64.b64decode(b64))
        return {
            "ok": True, "file": output_path, "cost_usd": cost,
            "error": None,
            "engine_meta": {
                "model": model,
                "image_size": image_size,
                "aspect_ratio": aspect_ratio,
                "ref_count": len(refs) if refs else 0,
                "finish_reason": finish,
            },
        }

    return {
        "ok": False, "file": None, "cost_usd": 0.0,
        "error": last_error,
        "engine_meta": {"model": model, "image_size": image_size},
    }


# ============================================================
# Imagen 4 (predict endpoint, fallback)
# ============================================================

def _generate_imagen(
    prompt: str, aspect_ratio: str, output_path: Path, key: str, model_label: str,
) -> dict[str, Any]:
    quality = "ultra" if "ultra" in model_label else "standard"
    cost = _COST_USD.get((f"imagen-4.0-{quality}", "_any"), 0.04)

    payload = {
        "instances": [{"prompt": prompt}],
        "parameters": {
            "sampleCount": 1,
            "aspectRatio": aspect_ratio,
            "personGeneration": "ALLOW_ADULT",
            "safetyFilterLevel": "BLOCK_ONLY_HIGH",
        },
    }
    req = urllib.request.Request(
        f"{_API_URL_IMAGEN}?key={key}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    last_error: str | None = None
    for attempt, wait in enumerate(_RETRY_DELAYS_SEC):
        if wait:
            time.sleep(wait)
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            preds = data.get("predictions") or []
            if not preds:
                last_error = f"no_predictions: {json.dumps(data)[:500]}"
                continue
            b64 = preds[0].get("bytesBase64Encoded")
            if not b64:
                last_error = "no_image_in_response"
                continue
            output_path.write_bytes(base64.b64decode(b64))
            return {
                "ok": True, "file": output_path, "cost_usd": cost,
                "error": None,
                "engine_meta": {"model": f"imagen-4.0-{quality}", "aspect_ratio": aspect_ratio},
            }
        except urllib.error.HTTPError as e:
            body_text = e.read().decode("utf-8", errors="replace")
            err_class = _classify_http_error(e.code, body_text)
            last_error = f"{err_class}: {body_text[:500]}"
            if err_class in ("moderation_blocked", "auth_failed", "bad_request"):
                break
        except Exception as e:
            last_error = f"unexpected: {type(e).__name__}: {e}"

    return {
        "ok": False, "file": None, "cost_usd": 0.0,
        "error": last_error,
        "engine_meta": {"model": f"imagen-4.0-{quality}"},
    }


# ============================================================
# 共通: HTTP error 分類
# ============================================================

_MODERATION_TOKENS = ("PROHIBITED", "safety", "policy", "blocked")


def _classify_http_error(status: int, body_text: str) -> str:
    body_lower = body_text.lower()
    if status == 400 and any(t in body_lower for t in (s.lower() for s in _MODERATION_TOKENS)):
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


# ============================================================
# CLI smoke test
# ============================================================

if __name__ == "__main__":
    import argparse, sys
    p = argparse.ArgumentParser(description="nanobanana adapter smoke test")
    p.add_argument("prompt")
    p.add_argument("--out", type=Path, default=Path("/tmp/nanobanana_test.png"))
    p.add_argument("--aspect", default="1:1")
    p.add_argument("--negative", default=None)
    p.add_argument("--ref", action="append", help="参照画像パス（複数指定可）", default=[])
    args = p.parse_args()
    refs = [Path(r) for r in args.ref] if args.ref else None
    result = generate(args.prompt, args.negative, args.aspect, args.out, refs=refs)
    out = {k: (str(v) if isinstance(v, Path) else v) for k, v in result.items()}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    sys.exit(0 if result["ok"] else 1)
