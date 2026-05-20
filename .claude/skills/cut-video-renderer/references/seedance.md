# Seedance — image-to-video エンジン仕様（単独カット）

> 本ファイルは `cut-video-renderer` (Skill 8) で使われる Seedance adapter の参照仕様。
> 公式仕様は API 提供時に精査して確定する。本ファイルは設計時点の前提を明記したスキャフォルダ。

---

## 1. 役割

- **単独カット専用** image-to-video 生成。コスト効率が Kling Omni より良い
- グループカット（Multi-shot）は **非対応**。orchestrator は cut の `group_id` が non-null なら自動的に Kling Omni にフォールバック
- 戦闘 / 暴力描写は safety filter が厳しいので、moderation 拒否時は Kling に切替

---

## 2. 認証 / 環境変数

```bash
# .env
SEEDANCE_API_KEY=...
SEEDANCE_API_BASE=https://api.seedance.com   # 仕様書で確定後に固定
SEEDANCE_MODEL=seedance-pro-v1               # 仮値、確定したら更新
```

`api_key_not_provided` を返した場合は orchestrator が graceful に skip → operator にキー要求。

---

## 3. リクエスト構造（image-to-video, 単独カット）

```jsonc
POST {SEEDANCE_API_BASE}/v1/videos/generate
Authorization: Bearer {SEEDANCE_API_KEY}
Content-Type: application/json

{
  "model": "seedance-pro-v1",
  "first_frame": "data:image/png;base64,...",   // start_frame
  "last_frame":  "data:image/png;base64,...",   // main_frame  (image-to-video の末尾 anchor)
  "prompt": "...EN prompt + Visual Signature tokens...",
  "negative_prompt": "no background music, ...",
  "duration_sec": 3,
  "aspect_ratio": "9:16",
  "fps": 30,
  "seed": 0
}
```

**注意:**
- `first_frame` / `last_frame` の 2-keyframe anchor。Skill 7 の Identity Stack 効果を継承
- `prompt` は EN のみ。**Visual Signature ブロック必須**（orchestrator が自動付与）
- `negative_prompt` は `no background music, no soundtrack, no on-screen text` を最低限含む
- `seed=0` でランダム、再現性が必要なときのみ固定値

### レスポンス（非同期）

```jsonc
{
  "task_id": "seedance_xxxxx",
  "status": "queued",
  "estimated_completion_sec": 60
}
```

→ `GET /v1/videos/tasks/{task_id}` を 5 秒間隔で polling。`status: "completed"` で `video_url` 取得 → DL。

---

## 4. Multi-shot 非対応

Seedance は単独 cut のみ対応。`group_id` が non-null のカットを渡された場合は **adapter 側でエラー返却** し、orchestrator が Kling Omni にフォールバックする。

```python
# seedance.py 側
if multishot:
    return {
        "ok": False, "file": None, "cost_usd": 0.0,
        "error": "multishot_not_supported",
        "engine_meta": {"hint": "Use kling-omni for grouped cuts"},
    }
```

orchestrator はこのエラーを検知して自動的に Kling Omni に再投入する（operator 確認は経由しない、これは自動 fallback の一例）。

---

## 5. ポーリング / リトライ

| エラー種別 | 対応 |
|---|---|
| `429 rate_limit` | 指数バックオフ 2s → 8s → 30s（最大 3 回） |
| `503 service_unavailable` | 同上 |
| `400 bad_request` | 即時 fail（プロンプト改訂が必要） |
| `403 moderation_blocked` | 即時 fail。orchestrator が Kling Omni 切替を提案 |
| timeout (180s) | task ID 保存して bg job 化、operator に通知 |

実装は標準ライブラリ `urllib` のみ。再試行 `_RETRY_DELAYS_SEC = [0, 2, 8, 30]`。

---

## 6. 単価（仮、確定後に更新）

| モデル | 解像度 | duration | 単価 USD |
|---|---|---|---|
| seedance-pro-v1 | 720p | 3〜5 sec | ~$0.30 / clip |
| seedance-pro-v1 | 1080p | 3〜5 sec | ~$0.50 / clip |

Kling Omni より ~半額。単独カット主体の作品ではコスト差が大きい。

---

## 7. Visual Signature 規律

**必須:** `docs/visual-signature.md` 第1節の短縮トークンブロックを **prompt 末尾に必ず付与**する。

実装は orchestrator (`render_videos.py`) の `inject_visual_signature()` が adapter 呼び出し直前に処理。本 adapter 自体は signature を意識しない。

---

## 8. 出力フォーマット契約

- コンテナ: MP4 (H.264 / AAC / yuv420p)
- アスペクト: 9:16 (1080×1920 推奨)
- フレームレート: 30 fps
- 音声トラック: 無音（音声は Skill 9 で別生成）

Kling Omni と同じ契約。Skill 10 (drama-editor) はこれを前提に Remotion Series 連結する。

---

## 9. アダプタ共通インターフェース

Kling Omni と同じ署名:

```python
def generate_video(
    prompt: str,
    image_refs: list[Path],          # [start, main] のみ（multishot 不可）
    duration_sec: float,
    output_path: Path,
    multishot: bool = False,         # True を渡されたら error 返却
    shot_durations: list[float] | None = None,
    aspect_ratio: str = "9:16",
    negative_prompt: str | None = None,
) -> dict[str, Any]:
    """Returns:
    {
      "ok": bool,
      "file": Path | None,
      "cost_usd": float,
      "error": str | None,
      "shot_boundaries": None,        # 単独カットなので常に None
      "engine_meta": {"model": ..., "task_id": ..., ...}
    }
    """
```

---

## 10. 既知の制限・運用注意

- **base64 inline 上限:** 画像 1 枚あたり 7MB 想定
- **同時タスク上限:** Tier 1 で並列 3、Tier 2 で 8 程度
- **モデルバージョン更新時:** `references/seedance.md` を更新 + `_COST_USD` 表を更新 + smoke test 1 本

---

## 11. References / 公式リンク

- 公式 API ドキュメント: 未登録（API キー受領時に確定）
- Pricing: 未確認
- Model card: 未公開
