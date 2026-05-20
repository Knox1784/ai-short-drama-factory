# OpenAI 画像生成エンジンリファレンス

> エンジン名: `gpt-image-2`（プロジェクト内呼称）
> 実APIモデル名: `gpt-image-1`（OpenAI公式、2025年4月リリース、現行最新）/ `gpt-image-2` が出たら切替
> 最終確認日: 2026-04-27

このファイルは `world-asset-renderer` および将来の `cut-image-renderer` 双方が読む。両Skillは異なるパラメータ（aspect_ratio、ref画像の有無）を渡すが、HTTPレイヤは共通。

---

## 1. エンドポイント

| 用途 | Method | URL |
|------|--------|-----|
| 画像生成 (text-to-image) | POST | `https://api.openai.com/v1/images/generations` |
| 画像編集 (multi-ref input) | POST | `https://api.openai.com/v1/images/edits` |

**Skill 6（参照画像生成）は `generations` のみ使用**。multi-ref input が必要な Skill 7（カット静止画）では `edits` も使う。

## 2. 認証

```
Authorization: Bearer $OPENAI_API_KEY
```

`.env` の `OPENAI_API_KEY` から取得。`OPENAI_PROJECT_ID` 等の追加ヘッダは不要（プロジェクトキー `sk-proj-...` の場合は自動的に該当プロジェクトに紐付く）。

## 3. リクエストスキーマ（generations）

```json
{
  "model": "gpt-image-1",
  "prompt": "<英語プロンプト、最大32000文字>",
  "n": 1,
  "size": "1024x1024" | "1024x1536" | "1536x1024" | "auto",
  "quality": "low" | "medium" | "high" | "auto",
  "background": "auto" | "transparent" | "opaque",
  "moderation": "auto" | "low",
  "output_format": "png" | "jpeg" | "webp",
  "output_compression": 0-100
}
```

**重要な注意:**
- `negative_prompt` は **gpt-image-1 では未サポート**。Skill 2.5 が出した `negative_prompt` は `prompt` 末尾に `Avoid: <list>` 形式で連結する（adapter 内で変換）。
- `size` は固定値のみ。**`9:16` の縦型は `1024x1536`（実比率2:3）で代替**。Remotion 段階で 1080×1920 にリスケール。
- 1:1 三面図 → `1024x1024` が最適。

## 4. レスポンス

```json
{
  "created": 1719876543,
  "data": [
    {
      "b64_json": "<base64 PNG>",
      "revised_prompt": "<OpenAIが内部で書き換えたprompt（参考表示用）>"
    }
  ],
  "usage": {
    "input_tokens": 100,
    "output_tokens": 4096,
    "total_tokens": 4196
  }
}
```

`b64_json` を base64 デコードして PNG として保存する。

## 5. 単価（2026-04-27時点）

| size | quality | 1枚あたり |
|------|---------|---------|
| 1024×1024 | low | $0.011 |
| 1024×1024 | medium | $0.042 |
| 1024×1024 | high | $0.167 |
| 1024×1536 | medium | $0.063 |
| 1024×1536 | high | $0.250 |

**Skill 6 デフォルト:** `quality=medium`（$0.04〜0.06/枚）。三面図とロケで合計15枚なら ~$0.7/作品。high は要 `--quality high` 明示指定。

## 6. リトライ・エラーハンドリング

| HTTP Code | 意味 | 対応 |
|-----------|------|------|
| 200 | 成功 | b64_json デコードして保存 |
| 400 | プロンプト不正・パラメータ違反 | history に記録、abort（リトライ無意味） |
| 401 | 認証失敗 | abort、APIキー確認 |
| 429 | rate limit | 指数バックオフ 2/8/30秒 で3回 |
| 500/502/503 | サーバー側エラー | 同上、3回リトライ |
| `error.code = "content_policy_violation"` | moderation 拒否 | history に `moderation_blocked` 記録、operator にプロンプト改訂候補3つ提示 |

```python
# adapter 共通リトライロジックの擬似コード
for attempt, wait in enumerate([0, 2, 8, 30]):
    if wait: time.sleep(wait)
    resp = call_api(...)
    if resp.status == 200: return success(resp)
    if resp.status == 400 or "content_policy" in resp.error: return fail(resp)  # リトライ無意味
    # 429/5xx はループ続行
return fail(last_resp)
```

## 7. content moderation の挙動

- 拒否されると `400 / error.code = "content_policy_violation"` が返る
- error.message に **どのカテゴリで拒否されたか**が含まれる場合がある（暴力・性的・固有名詞等）
- 改訂候補生成ロジック（adapter で実装）:
  1. 元 prompt から拒否理由に該当しそうな単語を削除した版
  2. 抽象表現に置換した版（"weapon" → "tool"、"blood" → "red liquid" 等）
  3. style を強化した版（"cinematic" を追加して芸術的文脈を強調）
- これらを history に保存し operator に提示、`--review` モードでは選択させる

## 8. multi-reference 入力（Skill 7用、Skill 6では未使用）

Skill 7 では参照キャラ画像 + ロケ画像を渡してカット画像を生成する。`/v1/images/edits` を使用：

```python
files = {
    'image': open('shoma__phase_01.png', 'rb'),
    'mask': None,  # マスクなしなら全体を編集対象
}
data = {
    'model': 'gpt-image-1',
    'prompt': '<カットの動作・表情・構図>',
    'size': '1024x1536',
    'n': 1,
}
```

**制約:** `images/edits` は単一参照のみサポート（複数 ref は images.gen 内の他機能、または Nanobanana の方が向く）。Skill 7 ではキャラ参照を主、ロケは prompt 内テキストで指示する戦略。

## 9. Adapter 実装ノート

`scripts/engines/gpt_image_2.py` の `generate()` シグネチャ:

```python
def generate(
    prompt: str,
    negative_prompt: str | None,
    aspect_ratio: str,         # "1:1" / "9:16"
    output_path: Path,
    refs: list[Path] | None = None,  # Skill 6 では None
) -> dict:
    # aspect_ratio "1:1" → size "1024x1024"
    # aspect_ratio "9:16" → size "1024x1536"
    # negative_prompt は prompt + "\n\nAvoid: " で連結
    # refs が None → /v1/images/generations
    # refs が non-empty → /v1/images/edits（Skill 7用）
    # 戻り値: {"ok": bool, "file": Path|None, "cost_usd": float, "error": str|None,
    #          "engine_meta": {"revised_prompt": "...", "model": "gpt-image-1"}}
```

## 10. 環境変数

```
OPENAI_API_KEY=sk-proj-...      # 必須
OPENAI_IMAGE_MODEL=gpt-image-1  # 任意。デフォルトは gpt-image-1
                                # gpt-image-2 が利用可能になったら切替
```

## 11. 既知の制約・注意点

- 同一プロンプトでも seed 指定不可 → 生成結果は完全には再現できない（Nanobanana も同様）
- `revised_prompt` は OpenAI が安全のため自動書き換えしている版で、operator のレビュー対象
- 1リクエストあたり最大1枚（`n=1` 推奨）。バッチは Skill 側のループで実装
- API 全体のレート上限: Tier 1 で 5 RPM、Tier 4+ で 500 RPM。Skill 6 は連続生成するので Tier 確認推奨
