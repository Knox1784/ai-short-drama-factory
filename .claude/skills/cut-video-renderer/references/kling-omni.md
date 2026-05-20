# Kling Omni — image-to-video エンジン仕様

> 本ファイルは `cut-video-renderer` (Skill 8) で使われる Kling Omni adapter の参照仕様。
> 公式仕様は API 提供時に精査して確定する。本ファイルは設計時点の前提を明記したスキャフォルダ。

---

## 1. 役割

- 単独カットの image-to-video 生成（Seedance の代替）
- **グループカットの Multi-shot 連続生成（必須経路、Seedance では不可）**
- 戦闘・暴力描写など safety filter が緩い経路が必要な場面

---

## 2. 認証 / 環境変数

```bash
# .env
KLING_API_KEY=...
KLING_API_BASE=https://api.klingai.com   # 仕様書で確定後に固定
KLING_OMNI_MODEL=kling-omni-1.5          # 仮値、確定したら更新
```

`api_key_not_provided` を返した場合は orchestrator が graceful に skip → operator にキー要求。

---

## 3. リクエスト構造（image-to-video, 単独カット）

```jsonc
POST {KLING_API_BASE}/v1/videos/image2video
Authorization: Bearer {KLING_API_KEY}
Content-Type: application/json

{
  "model": "kling-omni-1.5",
  "image": "data:image/png;base64,...",          // start_frame (image_1)
  "image_tail": "data:image/png;base64,...",     // main_frame  (image_2) — 末尾フレーム anchor
  "prompt": "...EN prompt + Visual Signature tokens...",
  "negative_prompt": "no background music, ...",
  "duration": 3,                                  // cut.duration_sec
  "aspect_ratio": "9:16",
  "cfg_scale": 0.5
}
```

**注意:**
- `image` / `image_tail` が image-to-video の 2-keyframe anchor。Skill 7 の Identity Stack 効果を継承
- `prompt` は EN のみ。**Visual Signature ブロック必須**（orchestrator が自動付与、anchor key で二重注入防止）
- `negative_prompt` は `no background music, no soundtrack, no on-screen text` を最低限含む

### レスポンス（非同期）

```jsonc
{
  "task_id": "kling_xxxxx",
  "status": "submitted",
  "estimated_completion_sec": 90
}
```

→ `GET /v1/videos/tasks/{task_id}` を 5 秒間隔で polling し、`status: "completed"` になったら `video_url` を取得して MP4 をダウンロード。

---

## 4. リクエスト構造（Multi-shot, グループカット）

```jsonc
POST {KLING_API_BASE}/v1/videos/multishot
Authorization: Bearer {KLING_API_KEY}
Content-Type: application/json

{
  "model": "kling-omni-1.5",
  "shots": [
    {
      "image": "data:...,base64...",       // shot1 start_frame
      "image_tail": "data:...,base64...",  // shot1 main_frame
      "duration": 3,
      "prompt_segment": "Shot A: ..."
    },
    {
      "image": "data:...,base64...",       // shot2 start_frame
      "image_tail": "data:...,base64...",  // shot2 main_frame
      "duration": 3,
      "prompt_segment": "Shot B: ..."
    }
  ],
  "global_prompt": "...overall prompt + Visual Signature...",
  "aspect_ratio": "9:16"
}
```

**重要:**
- API レスポンスに各 shot の境界 timestamp が含まれる場合は採用（`shot_boundaries: [3.0, 6.0]` のような配列）
- 含まれない場合は **Skill 5 の shot duration を累積した秒数で fallback split**（後段の `split_multishot.sh` が処理）

---

## 5. ポーリング / リトライ

| エラー種別 | 対応 |
|---|---|
| `429 rate_limit` | 指数バックオフ 2s → 8s → 30s（最大 3 回） |
| `503 service_unavailable` | 同上 |
| `400 bad_request` | 即時 fail（プロンプト改訂が必要） |
| `403 moderation_blocked` | 即時 fail。orchestrator が softer 候補を提示 |
| timeout (180s 経過しても polling 完了せず) | task ID を保存して bg job 化、operator に通知 |

実装は `urllib` のみ標準ライブラリで完結。再試行 `_RETRY_DELAYS_SEC = [0, 2, 8, 30]`。

---

## 6. 単価（仮、確定後に更新）

| モデル | 解像度 | duration | 単価 USD |
|---|---|---|---|
| kling-omni-1.5 | 720p | 3〜5 sec | ~$0.50 / clip |
| kling-omni-1.5 | 1080p | 3〜5 sec | ~$1.00 / clip |
| kling-omni-1.5 multishot | 1080p | 6〜10 sec | ~$2.00 / clip |

`render_videos.py` は内部表 `_COST_USD` を持ち、`cost_usd` を manifest に積み上げる。

---

## 7. Visual Signature 規律

**必須:** `docs/visual-signature.md` 第1節の短縮トークンブロックを **prompt 末尾に必ず付与**する。

実装は orchestrator (`render_videos.py`) の `inject_visual_signature()` が adapter 呼び出し直前に処理。本 adapter 自体は signature を意識しない（受け取った prompt をそのまま送る）。

---

## 8. 出力フォーマット契約

- コンテナ: MP4 (H.264 / AAC / yuv420p)
- アスペクト: 9:16 (1080×1920 推奨)
- フレームレート: 30 fps（24fps 出力エンジンの場合は orchestrator が ffmpeg で 30fps へ uplift）
- 音声トラック: 無音（音声は Skill 9 で別生成）
- メタデータ: なし（後段で Remotion が再 mux）

---

## 9. アダプタ共通インターフェース

```python
def generate_video(
    prompt: str,
    image_refs: list[Path],          # [start_frame] または [start, main] または Multi-shot の [s1.start, s1.main, s2.start, s2.main, ...]
    duration_sec: float,
    output_path: Path,
    multishot: bool = False,
    shot_durations: list[float] | None = None,    # multishot=True のとき shot 別 duration
    aspect_ratio: str = "9:16",
    negative_prompt: str | None = None,
) -> dict[str, Any]:
    """Returns:
    {
      "ok": bool,
      "file": Path | None,
      "cost_usd": float,
      "error": str | None,
      "shot_boundaries": list[float] | None,    # multishot=True のとき API or fallback で取得
      "engine_meta": {"model": ..., "task_id": ..., ...}
    }
    """
```

---

## 10. 既知の制限・運用注意

- **base64 inline 上限:** 画像 1 枚あたり 7MB 想定。Skill 7 出力 PNG (2K) は ~3MB 想定なので余裕
- **同時タスク上限:** Tier 1 で並列 2、Tier 2 で 5 程度。orchestrator は逐次実行（並列化は将来）
- **Multi-shot の最大 shot 数:** 公式 4 程度。本プロジェクトのグループ G1/G2 は 2 shots なので問題なし
- **モデルバージョン更新時:** `references/kling-omni.md` を更新 + `_COST_USD` 表を更新 + smoke test 1 本

---

## 11. References / 公式リンク

- 公式 API ドキュメント: 未登録（API キー受領時に確定）
- Pricing: https://klingai.com/pricing （受領時確認）
- Model card: 未公開
