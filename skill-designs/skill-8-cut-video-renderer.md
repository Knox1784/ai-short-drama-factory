# Skill 8: cut-video-renderer — 個別設計書

> **Skill名:** `cut-video-renderer`
> **機能:** Skill 4 (image-prompt-generator) と Skill 7 (cut-image-renderer) が用意した start_frame.png / main_frame.png を入力に、Skill 5 (video-prompt-generator) のプロンプトで image-to-video し、各カットの MP4 を生成する。グループカットは Multi-shot で 1 本生成 → FFmpeg で shot 別に split。
> **構築優先度:** 8th（Phase 3 ＝ しょうま優先順位③）
> **前工程:** Skill 5 `video-prompt-generator`、Skill 7 `cut-image-renderer`
> **後工程:** Skill 9 `audio-renderer`（並列実行可）、Skill 10 `drama-editor`

---

## 1. このSkillが解決する問題

Skill 5 が出力した映像プロンプトは Markdown テキスト。実際の MP4 にするには Kling Omni / Seedance などの映像生成 API を呼ぶ必要があり、**カット数 × エンジン仕様の組み合わせを手動で運用するのは破綻する**。本Skillはそれを自動化する。

加えて、**グループカット（Multi-shot 連続セリフ）** は image-to-video の重要技法だが、エンジンによって構文が違い、生成後の shot 境界 split を正しく扱わないと音声連続性が壊れる。本Skillは Multi-shot → 自動 split までを 1 パスで担う。

### Skill 5 / Skill 7 との関係（命名ペア再確認）

| Skill | 役割 |
|---|---|
| Skill 5 (`video-prompt-generator`) | 設計：完全脚本＋画像プロンプトから映像プロンプト Markdown を出力 |
| Skill 7 (`cut-image-renderer`) | 実行：start_frame / main_frame PNG を生成 |
| **Skill 8 (`cut-video-renderer`)** | **実行：上記を入力に映像生成 API を呼んで MP4 を出力** |

`-generator`(設計) ↔ `-renderer`(API実行) の命名ペアを継承。

---

## 2. 入力

| 必須 | パス | 説明 |
|------|------|------|
| ✅ | `productions/{slug}/manifest.json` | Skill 7 で `cuts[*].images.start_frame / main_frame` が埋まっている必要 |
| ✅ | `productions/{slug}/00_inputs/video-prompts.md` | Skill 5 出力 verbatim。**EN版のみ使用**（JA は operator 確認用） |
| ✅ | `productions/{slug}/20_cut_images/{cut_id}/start_frame.png` | Skill 7 出力。image_1 として送る |
| ✅ | `productions/{slug}/20_cut_images/{cut_id}/main_frame.png` | Skill 7 出力。image_2 として送る |
| ✅ | `.env` の `KLING_API_KEY` または `SEEDANCE_API_KEY` | エンジンに応じて |

### video-prompts.md の必要スキーマ（Skill 5 契約）

各カットセクションに下記が含まれる：

```markdown
## カット 1-S1-C1
- duration_sec: 3
- camera_angle: ECU
- group_id: null
- shot_label: null

### EN prompt
<<<image_1>>> <<<image_2>>>
A single muddy hand polishing a leather shoe in dim window light,
hand pauses mid-motion, slight tremor begins...
[Visual Signature tokens auto-injected]

### Audio cues
- dialogue: "...again" (INNER, contemplative, slow)
- sfx: chains creaking, cloth on leather

### Negative prompt
no background music, no soundtrack, ...
```

### グループカット（Multi-shot）の Skill 5 出力形式

```markdown
## グループカット G1
- shots: [1-S3-C8, 1-S3-C9]
- total_duration_sec: 6
- speaker_order: [chun → shoma]

### EN prompt (Multi-shot syntax)
Shot A (3 sec): <<<image_1>>> <<<image_2>>> [Chun side profile prompt...]
Shot B (3 sec): <<<image_3>>> <<<image_4>>> [Shoma side profile prompt...]
[Visual Signature tokens auto-injected]
```

`<<<image_1>>>` ... `<<<image_N>>>` のスロットを Skill 8 が manifest 経由で実ファイルに resolve する。

---

## 3. 出力

### ファイルアセット

```
productions/{slug}/30_cut_videos/
├── 1-S1-C1.mp4                # 単独カット
├── 1-S1-C2.mp4
├── ...
├── G1__raw.mp4                # グループ Multi-shot 生 (Kling)
├── G1__shotA.mp4              # FFmpeg stream-copy で split
├── G1__shotB.mp4
├── G2__raw.mp4
├── G2__shotA.mp4
└── G2__shotB.mp4
```

### manifest 更新

```json
"cuts": [
  {
    "cut_id": "1-S1-C1",
    "video": "30_cut_videos/1-S1-C1.mp4",
    "history": [
      {"stage": "cut_videos", "engine": "seedance", "ts": "...", "status": "ok", "cost_usd": 0.42}
    ]
  },
  {
    "cut_id": "1-S3-C8",
    "video": "30_cut_videos/G1__shotA.mp4",
    "group_id": "G1",
    "shot_label": "A"
  }
],
"groups": [
  {
    "group_id": "G1",
    "shots": ["1-S3-C8", "1-S3-C9"],
    "raw_video": "30_cut_videos/G1__raw.mp4",
    "raw_video_hash": "sha256:...",
    "split_videos": {
      "1-S3-C8": "30_cut_videos/G1__shotA.mp4",
      "1-S3-C9": "30_cut_videos/G1__shotB.mp4"
    },
    "engine": "kling-omni"
  }
]
```

---

## 4. Identity 維持戦略（image-anchored）

Skill 7 の Identity Stack（multi-ref で identity を毎カット再 anchor）は **画像生成** 用。映像生成では **start_frame と main_frame を keyframe として渡す image-to-video** が identity 維持の主戦力。

```
[ start_frame.png ]  ← image_1（カット冒頭の見た目）
        +
[ main_frame.png ]   ← image_2（カット末尾の見た目）
        +
[ EN prompt text + Visual Signature ]
        ↓
[ Kling Omni / Seedance image-to-video ]
        ↓
[ MP4 (cut.duration_sec の長さ) ]
```

**理由:**
- 映像エンジンは frame anchor を最も重視する。start/main の 2 フレーム間を補間する。
- text-to-video よりはるかに identity drift が少ない。
- Skill 7 で確立した face identity がそのまま動画に流れ込む（Identity Stack の効果が連鎖）。

### Multi-shot の場合

```
Shot A: image_1=C8.start, image_2=C8.main
Shot B: image_3=C9.start, image_4=C9.main
+ "Shot A (3s) ... Shot B (3s) ..." 構文の prompt
```

Kling Omni は内部で shot 境界を保持しつつ 1 動画として連続生成（音声・カメラ運動が連続）。

---

## 5. 人間（しょうま）の判断ポイント

### エンジン選択ルール

| カット種別 | 推奨エンジン | 理由 |
|---|---|---|
| 単独カット（face / hand / location） | Seedance | 単発生成で安定。コスト低 |
| グループカット（Multi-shot） | **Kling Omni 必須** | Multi-shot 連続セリフを1本で生成できる唯一の選択肢 |
| 戦闘・暴力描写 | Kling Omni | safety filter が緩い |
| moderation で連続拒否 | Kling Omni に切替 | Seedance より柔軟 |

**既定: 単独カットは Seedance、グループは Kling Omni**。

### Multi-shot vs 個別生成のフォールバック判断

Multi-shot が拒否された場合：
- a) 個別カットで生成（音声連続性は失うが映像は復旧）
- b) prompt を soft 表現に書き直して再試行
- c) 該当カットだけ別エンジン

operator (しょうま) が選択。

---

## 6. references/ に格納すべき資料

```
.claude/skills/cut-video-renderer/
├── SKILL.md
├── references/
│   ├── kling-omni.md          # Kling Omni エンジン仕様
│   └── seedance.md            # Seedance エンジン仕様
└── scripts/
    ├── generate.py            # オーケストレータ
    ├── engines/
    │   ├── kling_omni.py
    │   └── seedance.py
    └── split_multishot.sh     # FFmpeg shot split
```

### references/kling-omni.md に必須記載

- Endpoint, auth, request schema
- Multi-shot 構文（"Shot A / Shot B / Shot C"）
- image_1..N input encoding (base64 / URL)
- 非同期 polling パターン
- Shot-boundary 取得：API レスポンスから境界が取れない場合は **Skill 3 が宣言した shot 別 duration_sec を累積した秒数で fallback split**
- Retry/backoff（3回, 2/8/30秒）
- Content moderation handling
- 単価表
- Visual Signature 注入規律（prompt 末尾）

### references/seedance.md に必須記載

- 同様の項目を Seedance 仕様で
- **グループ未対応の旨を明記**し Kling フォールバック手順
- Visual Signature 注入規律

---

## 7. scripts/ に格納するコード

### `scripts/generate.py`（オーケストレータ）

- video-prompts.md パース → 各カットの EN prompt 抽出
- `<<<image_N>>>` タグを manifest 経由で 20_cut_images/{cut_id}/{start,main}_frame.png に解決
- グループカット判定 → Kling Omni 経路、単独 → エンジン引数指定
- Visual Signature 自動注入 (Skill 7 と同じ safety net パターン)
- adapter.generate_video(prompt, image_1, image_2, ..., duration) → MP4 path
- グループの場合: raw mp4 → `split_multishot.sh` 呼び出し → __shotA/B/C.mp4
- manifest 更新（cuts[*].video / groups[*].raw_video / split_videos）

### `scripts/engines/kling_omni.py`（Multi-shot 対応）

- 共通インターフェース: `generate_video(prompt, refs, duration_sec, output_path) -> {ok, file, cost_usd, error, shot_boundaries}`
- Multi-shot は `prompt` に "Shot A / Shot B / Shot C" 構文込みで送る
- API レスポンスから shot_boundaries を取れたら返す。取れない場合は None で fallback split

### `scripts/engines/seedance.py`（単独カット代替）

- 同じインターフェースだが Multi-shot 非対応
- グループカット渡された場合はエラー返却（orchestrator が Kling Omni にフォールバック）

### `scripts/split_multishot.sh`

```bash
#!/bin/bash
# usage: split_multishot.sh raw.mp4 boundary1 boundary2 ... output_prefix
# FFmpeg stream-copy で再エンコードなしで分割（劣化ゼロ）
ffmpeg -ss 0 -t $1 -c copy -i raw.mp4 prefix__shotA.mp4
ffmpeg -ss $1 -t $(($2-$1)) -c copy -i raw.mp4 prefix__shotB.mp4
...
```

API レスポンス境界 → fallback で Skill 3 shot duration 累積秒数。

---

## 8. 冪等性

- 既に `manifest.cuts[*].video` non-null かつ実 MP4 存在 → skip
- グループは `groups[*].raw_video` + 全 split_videos 揃い → skip
- 部分失敗時は失敗 cut/group のみ rerun
- 全部作り直す: `30_cut_videos/{cut_id}.mp4` 削除 + manifest の `cuts[*].video = null`

---

## 9. ステージ更新

| state | 条件 |
|---|---|
| `pending` | 初期状態 |
| `in_progress` | 1本以上生成済み、未完了 cut あり |
| `complete` | 全 cut の video が揃った（グループは split_videos が揃った） |
| `failed` | generated == 0 |

`stages.cut_videos` を更新。

---

## 10. エラー対応

| エラー | 対応 |
|--------|------|
| `video-prompts.md が見つかりません` | Skill 5 を先に実行 |
| `start_frame / main_frame 欠落` | Skill 7 を当該カットだけ rerun |
| `<<<image_N>>> 解決失敗` | manifest の cuts[*].images を確認 |
| `Multi-shot 拒否` | 個別カットへフォールバック (operator 確認) |
| `moderation_blocked` | prompt softer 化して rerun、または別エンジン |
| `rate_limit` | 指数バックオフ済み（2/8/30s） |
| `shot_boundary 取得不可` | Skill 3 shot duration での fallback split |

---

## 11. Skill 5 出力との契約

Skill 5 (`video-prompts.md`) は本Skillが消費する。Skill 5 が変わったら本Skillのパーサも修正。**契約フィールド** は:

- カット見出し: `## カット 1-S1-C1` または `## グループカット G1`
- メタ行: `- duration_sec`, `- camera_angle`, `- group_id`, `- shot_label`, `- shots`（Group のみ）
- `### EN prompt` ブロックに `<<<image_N>>>` スロットを含む
- `### Audio cues` ブロック（dialogue + sfx 抽出用、本Skillでは使わないが Skill 9 に流す）
- `### Negative prompt` ブロック（**`no background music, no soundtrack` を含むこと**）

Skill 5 SKILL.md にこれらを契約として明記する。

---

## 12. 後続ステージとの契約

### Skill 9 (`audio-renderer`)

- 並列実行可。Skill 3 完成時点で起動可能（本Skill完了を待たない）
- Skill 9 が `40_audio/dialogue/{cut_id}__{speaker}.wav` / `sfx/...wav` を生成
- グループカットの dialogue は **shot 境界をまたいで配置**される（Multi-shot 連続セリフのため）

### Skill 10 (`drama-editor`)

- 本Skill出力の `30_cut_videos/{cut_id}.mp4` または `G{N}__shotA/B.mp4` を Remotion Series で連結
- グループは split 済みで並ぶので editor は単独カットと同じく扱える
- `manifest.groups` を読んで「同一グループ内では音声トラックが境界をまたぐ」演出を実現

---

## 13. Visual Signature 規律（しょうま視覚的署名の自動注入）

`docs/visual-signature.md` 第1節の短縮トークンブロックを **映像エンジンの prompt 末尾にも必ず付与する**。

実装パターンは Skill 7 と同じ:
- orchestrator (`scripts/generate.py`) が adapter 呼び出し直前に `cinematic anamorphic photography` アンカーを判定し、不在時のみ自動 append
- 二重注入防止
- ログに `[+sig]` マーカー出力

これにより**画像段階で確立した Look が映像でも維持**される。

参照: `docs/visual-signature.md` 第4節。

---

## 14. なぜ別 Skill か（Skill 7 拡張ではなく）

| 観点 | Skill 7 | Skill 8 |
|---|---|---|
| 入力 | image-prompts.yaml (静止画 prompt) | video-prompts.md (映像 prompt + image refs) |
| 出力 | PNG × 2/cut | MP4 × 1/cut（または raw + split） |
| エンジン | Pro / gpt-image-2 (静止画) | Kling Omni / Seedance (映像) |
| API 仕様 | inline_data multi-ref | image-to-video keyframe |
| 失敗コスト | 低（$0.13/枚） | 中〜高（$0.4〜$2/cut） |
| 並列性 | 高 | 中（rate limit 厳しい） |
| グループ処理 | 各 shot 独立 | Multi-shot 1本生成 + split |

**入力契約・出力単位・エンジン仕様・失敗コスト・並列性・グループ処理がすべて違う**ため、別 Skill にして責務を分離する。共通の signature 注入ロジックは将来 lib 化候補。

---

## 15. 実装中の運用ルール

- **API キー受領タイミング:** Phase 3 着手時に Kling / Seedance のキーをユーザーから受領
- **設計書なし実装なし:** 本ファイル + SKILL.md + skill-design-map.md の3点同期がコミット条件
- **smoke test 戦略:** 実装後、最初は 1 単独カット ($0.4) で接続テスト → 1 グループ ($1) で Multi-shot + split 検証 → 全カット一括（コスト見積を user に提示してから）
- **Visual Signature 注入の確実性:** orchestrator level の safety net で保証。Skill 5 が書き忘れても Skill 8 が補完
- **第一原理:** 「この選択はしょうまを人の夢に一歩近づけるか？」 — 映像になって初めて視聴者の網膜が反応する。Identity と Look の継承を最優先
