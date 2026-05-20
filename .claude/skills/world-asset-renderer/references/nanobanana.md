# Google Nanobanana Pro 画像生成エンジンリファレンス

> エンジン名: `nanobanana`（プロジェクト内呼称）
> 実APIモデル名: `gemini-3-pro-image-preview`（Gemini API、別名「Nano Banana Pro」）
> 旧モデル: `gemini-2.5-flash-image-preview`（Nano Banana、軽量版）
> Imagen 4: `imagen-4.0-generate-preview-05-20`（独立系統。multi-ref 顔保持には不向き、Pro NG時の fallback として残置）
> 最終確認日: 2026-04-29

このファイルは `world-asset-renderer` および将来の `cut-image-renderer` 双方が読む。

---

## 1. エンドポイント

### 1.1 Nanobanana Pro = Gemini 3 Pro Image Preview（推奨・主力）

| 用途 | Method | URL |
|------|--------|-----|
| 画像生成（text-only） | POST | `https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image-preview:generateContent` |
| Multi-image 入力（顔参照／キャラ三面図） | 同上 | `parts` array に複数 `inline_data` を含める |

**Skill 6 既定:** `gemini-3-pro-image-preview`。識別性最優先のキャラ三面図、特に face_refs を使う主人公は必ずこれ。

### 1.2 Imagen 4（fallback only）

| 用途 | Method | URL |
|------|--------|-----|
| 画像生成 | POST | `https://generativelanguage.googleapis.com/v1beta/models/imagen-4.0-generate-preview-05-20:predict` |

**用途:** Pro が moderation で連続拒否される場合の fallback。または背景・空間（人物が登場しない）でコスト最適化したい場合。

---

## 2. 認証

```
x-goog-api-key: $GOOGLE_API_KEY
```

または URL の `?key=$GOOGLE_API_KEY` クエリパラメータ。`.env` の `GOOGLE_API_KEY` から取得。

---

## 3. リクエストスキーマ

### 3.1 Nanobanana Pro（gemini-3-pro-image-preview）

**重要:** REST API は **camelCase**。snake_case は誤りで silently 無視される。

#### 3.1.1 text-only 生成

```json
{
  "contents": [
    {
      "role": "user",
      "parts": [
        { "text": "<英語プロンプト>" }
      ]
    }
  ],
  "generationConfig": {
    "responseModalities": ["IMAGE"],
    "imageConfig": {
      "aspectRatio": "1:1",
      "imageSize": "2K"
    },
    "temperature": 0.4
  },
  "safetySettings": [
    { "category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH" },
    { "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH" }
  ]
}
```

#### 3.1.2 multi-image 入力（顔参照／三面図用途）

```json
{
  "contents": [
    {
      "role": "user",
      "parts": [
        { "text": "Generate three-view costume reference sheet. Same person identity as in the reference photos. Costume: ..." },
        { "inline_data": { "mime_type": "image/jpeg", "data": "<base64 face_front>" } },
        { "inline_data": { "mime_type": "image/jpeg", "data": "<base64 face_3q>" } },
        { "inline_data": { "mime_type": "image/jpeg", "data": "<base64 face_profile>" } }
      ]
    }
  ],
  "generationConfig": {
    "responseModalities": ["IMAGE"],
    "imageConfig": { "aspectRatio": "1:1", "imageSize": "2K" },
    "temperature": 0.4
  },
  "safetySettings": [
    { "category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH" }
  ]
}
```

**有効な値:**
- `aspectRatio`: `"1:1"`, `"2:3"`, `"3:2"`, `"3:4"`, `"4:3"`, `"4:5"`, `"5:4"`, `"9:16"`, `"16:9"`, `"21:9"`
- `imageSize`: `"512"` / `"1K"` / `"2K"` / `"4K"`（Skill 6 推奨: `"2K"`）
- `responseModalities`: 画像のみ生成は `["IMAGE"]`、テキスト併用は `["TEXT", "IMAGE"]`

**multi-ref 上限:** 14 reference image / 同時 5 人 identity 維持を Pro が公式保証。
**inline_data サイズ上限:** 7MB / 画像。それ以上は GCS file API（30MB上限）経由。

### 3.2 Imagen 4（fallback）

```json
{
  "instances": [{ "prompt": "<英語プロンプト>" }],
  "parameters": {
    "sampleCount": 1,
    "aspectRatio": "1:1",
    "personGeneration": "ALLOW_ADULT",
    "safetyFilterLevel": "BLOCK_ONLY_HIGH"
  }
}
```

**注:** Imagen 4 は `personGeneration` パラメータあり、Pro は **ない**（`safetySettings` のみで制御）。

---

## 4. レスポンス

### 4.1 Nanobanana Pro

```json
{
  "candidates": [{
    "content": {
      "parts": [
        { "text": "..." },
        { "inline_data": { "mime_type": "image/png", "data": "<base64 PNG>" } }
      ]
    },
    "finishReason": "STOP"
  }],
  "usageMetadata": { "promptTokenCount": ..., "totalTokenCount": ... }
}
```

**重要:** `parts` は **text と image が混在**する。`parts[0]` が text の場合があるので、必ずループで `inline_data` を持つ要素を探す:

```python
for part in candidates[0]["content"]["parts"]:
    if "inline_data" in part:
        b64 = part["inline_data"]["data"]
        break
```

`finishReason` の値:
- `STOP` — 正常完了
- `SAFETY` — safetyRatings で BLOCK
- `IMAGE_SAFETY` — 画像生成固有の safety トリップ
- `PROHIBITED_CONTENT` — 入力プロンプト自体が拒否
- `RECITATION` — 著作権抵触
- `MAX_TOKENS` — 出力上限
- `BLOCKLIST` / `LANGUAGE` / `SPII` / `OTHER` — その他

### 4.2 Imagen 4

```json
{
  "predictions": [
    { "bytesBase64Encoded": "<base64 PNG>" }
  ]
}
```

---

## 5. 単価（2026-04-29時点）

| Model | 解像度 | 1枚あたり USD | 備考 |
|-------|--------|---|------|
| Nanobanana Pro `gemini-3-pro-image-preview` | 2K | **$0.134** | 主力、multi-ref + identity 保持 |
| Nanobanana Pro | 1K | $0.067 | 低解像度オプション |
| Nanobanana Pro | 4K | $0.27 | 超高解像度（実機で要確認） |
| Nano Banana `gemini-2.5-flash-image-preview` | — | $0.039 | 旧版、軽量・高速 |
| Imagen 4 Standard | — | $0.04 | fallback |
| Imagen 4 Ultra | — | $0.06 | 最高品質 fallback |

**Skill 6 既定コスト見積:** 主人公キャラ 2 phase × $0.134 = $0.268 / 副将 1 phase + ロケ 3 + back-up phase 数枚 ≈ $0.7〜1.0 / 作品。

---

## 6. リトライ・エラーハンドリング

| HTTP Code | 意味 | 対応 |
|-----------|------|------|
| 200 | 成功 | `candidates[0].content.parts` ループで inline_data 抽出 |
| 400 | プロンプト不正 / モデル ID typo | abort、エラー文を user に提示 |
| 401/403 | 認証失敗 | abort、API キー再確認 |
| 429 | rate limit | 指数バックオフ 2/8/30秒で3回 |
| 500/503 | サーバーエラー | 同上 |
| `finishReason == "SAFETY"` / `"IMAGE_SAFETY"` / `"PROHIBITED_CONTENT"` | safety 拒否 | `moderation_blocked` 記録、改訂候補提示 |

---

## 7. safety filter の挙動

### Nanobanana Pro
- `safetySettings` 配列で各カテゴリの閾値を設定:
  - `HARM_CATEGORY_HARASSMENT`
  - `HARM_CATEGORY_HATE_SPEECH`
  - `HARM_CATEGORY_SEXUALLY_EXPLICIT`
  - `HARM_CATEGORY_DANGEROUS_CONTENT`
- 閾値: `BLOCK_LOW_AND_ABOVE` / `BLOCK_MEDIUM_AND_ABOVE` / `BLOCK_ONLY_HIGH` / `BLOCK_NONE`（一部カテゴリ）
- 戦争・歴史物（大将軍 ep01 等）は `BLOCK_ONLY_HIGH` 推奨
- **`personGeneration` パラメータは存在しない** — 人物生成は default で許可、safetySettings のみで制御

### Imagen 4
- `personGeneration: "ALLOW_ADULT" | "DONT_ALLOW"` で粒度大きい制御
- `safetyFilterLevel` 単一スイッチ

---

## 8. Multi-reference 入力（Skill 6 主人公キャラ・Skill 7 全カット）

Pro の真価。`parts` array に最大 14 image を `inline_data` として埋め込む:

```python
parts = [{"text": prompt_with_role_labels}]
for ref in face_refs[:14]:
    suffix = ref.suffix.lower()
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}.get(suffix, "image/jpeg")
    b64 = base64.b64encode(ref.read_bytes()).decode("ascii")
    parts.append({"inline_data": {"mime_type": mime, "data": b64}})
```

**プロンプト中の image label:**
- 公式 Cookbook 例: `"Reference 1: front view of person. Reference 2: 3/4 view. Generate a three-view turnaround sheet of the same person in [costume]."`
- ただし当プロジェクトでは **顔特徴をテキスト記述しない方針**（user 指示）。label は最小限にする。
- 試行錯誤の結論次第で「最低限の identity hint」を追加する余地あり。

---

## 9. Adapter 実装ノート

`scripts/engines/nanobanana.py` の `generate()`:

```python
def generate(
    prompt: str,
    negative_prompt: str | None,
    aspect_ratio: str,
    output_path: Path,
    refs: list[Path] | None = None,
) -> dict:
    # negative_prompt → prompt 末尾に "Avoid: ..." として連結
    # refs が None → text-only Pro 呼び出し
    # refs が non-empty → multi-image Pro 呼び出し（parts に inline_data 連続追加）
    # safetySettings = [HARM_CATEGORY_DANGEROUS_CONTENT: BLOCK_ONLY_HIGH, ...]
    # imageSize = "2K"（環境変数 NANOBANANA_IMAGE_SIZE で上書き可）
    # response: candidates[0].content.parts を loop して inline_data を探す
    # finishReason をチェックして SAFETY / IMAGE_SAFETY / PROHIBITED_CONTENT は moderation_blocked として記録
```

---

## 10. 環境変数

```
GOOGLE_API_KEY=...                       # 必須
NANOBANANA_MODEL=gemini-3-pro-image-preview   # 既定。"imagen-4.0" で fallback、"gemini-2.5-flash-image-preview" で旧版
NANOBANANA_IMAGE_SIZE=2K                 # 任意。512 / 1K / 2K / 4K
NANOBANANA_TEMPERATURE=0.4               # 任意。識別性重視で低め推奨
```

---

## 11. 既知の制約・注意点

- **無料枠なし** — Tier 1 課金有効化必須
- 同一プロンプト・同一 seed でも完全な再現性なし
- 2K 1枚で **約 25〜45秒**（Pro は重い、Flash の3〜5倍）
- 三面図は **1枚に 3 ビュー grid 配置するプロンプト**が顔ブレ最小（1 ビューずつ別 API 呼ぶよりも安定）
- ベクター（テキスト・ロゴ）は精度が高いが、文字を含む歴史的旗等で誤読が起こる場合あり
- safetySettings は AI Studio API では一部カテゴリで `BLOCK_NONE` 不可（Vertex AI のみ可）

---

## 12. 公式情報源

- [Gemini 3 Pro Image Preview model card](https://ai.google.dev/gemini-api/docs/models/gemini-3-pro-image-preview)
- [Nano Banana / image-generation guide](https://ai.google.dev/gemini-api/docs/image-generation)
- [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)
- [Safety settings](https://ai.google.dev/gemini-api/docs/safety-settings)
- [generateContent API reference (FinishReason enum)](https://ai.google.dev/api/generate-content)
- [Google blog: Nano Banana Pro announcement](https://blog.google/innovation-and-ai/products/nano-banana-pro/)
