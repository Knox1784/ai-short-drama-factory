---
name: cut-video-renderer
description: Skill 5 (video-prompt-generator) が生成した video-prompts.md と Skill 7 (cut-image-renderer) が生成した start_frame.png / main_frame.png を消費して、各カットの **MP4** を image-to-video で生成する Skill。グループカット（連続セリフ Multi-shot）は Kling Omni で 1 本生成 → FFmpeg stream-copy で shot 別に split。Use this skill whenever the user says 'カット映像を生成して', 'カット動画を作って', 'image-to-video で MP4 を作って', 'render cut videos', 'Skill 8 を実行', 'cut-video-renderer'. Do NOT use this skill to write video prompts (use video-prompt-generator instead), to render cut images (use cut-image-renderer instead), or to generate audio/edit final cut (use audio-renderer / drama-editor instead).
---

# cut-video-renderer — カット映像生成 Skill (Skill 8)

このSkillは AIショートドラマ量産工場 Phase 3 の実行レイヤー。`video-prompt-generator`(Skill 5) が出力した `video-prompts.md` と `cut-image-renderer`(Skill 7) が出力した start_frame / main_frame の PNG を消費して、各カットの **MP4** を生成する。

詳細設計: `skill-designs/skill-8-cut-video-renderer.md`
プロジェクト全体計画: `docs/automation-plan.md`

---

## 何をするSkillか（一言で）

「**Skill 5 のカット別映像プロンプト Markdown と Skill 7 の start/main 静止画を、実際の MP4 動画に変える**」

start_frame と main_frame を **2-keyframe anchor** として image-to-video エンジンに渡す。これにより Skill 7 で確立した face identity がそのまま動画に流れ込む（Identity Stack の効果が連鎖）。

---

## 起動条件

ユーザーから以下のような依頼があった時、このSkillを実行する：

- 「カット映像を生成して」
- 「カット動画を作って」
- 「image-to-video で MP4 を作って」
- 「Skill 8 を実行」
- 「render cut videos」
- 「`productions/2026/04/<slug>/` の動画を作って」

---

## 入力（前提条件）

| 必須 | パス | 説明 |
|------|------|------|
| ✅ | `productions/{slug}/manifest.json` | Skill 7 で `cuts[*].images.start_frame / main_frame` が埋まっている必要 |
| ✅ | `productions/{slug}/00_inputs/video-prompts.md` | Skill 5 出力 verbatim。**EN prompt のみ使用**（JA は operator 確認用） |
| ✅ | `productions/{slug}/20_cut_images/{cut_id}/start_frame.png` | image_1 として送る |
| ✅ | `productions/{slug}/20_cut_images/{cut_id}/main_frame.png` | image_2 として送る |
| ✅ | `.env` の `KLING_API_KEY` および/または `SEEDANCE_API_KEY` | エンジンに応じて |

### video-prompts.md の必要スキーマ

各カットセクション：

```markdown
## カット 1-S1-C1
- duration_sec: 3
- camera_angle: ECU
- group_id: null
- shot_label: null

### EN prompt
<<<image_1>>> <<<image_2>>>
A single muddy hand polishing a leather shoe in dim window light,
hand pauses mid-motion, slight tremor begins,
[Visual Signature tokens auto-injected]

### Audio cues
- dialogue: "...again" (INNER, contemplative, slow)
- sfx: chains creaking, cloth on leather

### Negative prompt
no background music, no soundtrack, no on-screen text
```

### グループカット（Multi-shot）の Skill 5 出力形式

```markdown
## グループカット G1
- shots: [1-S3-C8, 1-S3-C9]
- total_duration_sec: 6
- speaker_order: [chun, shoma]

### EN prompt (Multi-shot syntax)
Shot A (3 sec): <<<image_1>>> <<<image_2>>> [Chun side profile, ...]
Shot B (3 sec): <<<image_3>>> <<<image_4>>> [Shoma side profile, ...]
[Visual Signature tokens auto-injected]
```

`<<<image_1>>>` ... `<<<image_N>>>` のスロットは orchestrator が manifest 経由で実 PNG パスに resolve する：
- 単独カット: image_1 = cut.start_frame, image_2 = cut.main_frame
- グループカット: image_1/2 = shot1.{start,main}, image_3/4 = shot2.{start,main}, ...

### Identity 維持戦略（image-anchored）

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
- 映像エンジンは frame anchor を最も重視する。start/main の 2 フレーム間を補間する
- text-to-video よりはるかに identity drift が少ない
- Skill 7 で確立した face identity が動画に伝搬

### Visual Signature 自動注入 (orchestrator safety net)

`render_videos.py` は adapter に prompt を投げる直前に `docs/visual-signature.md` 第1節の短縮トークンブロックを **prompt 末尾に必ず付与する**。`cinematic anamorphic photography` アンカーが既存なら二重注入しない。

これにより Skill 5 が書き忘れても Skill 8 が補完。ログに `[+sig]` マーカー出るカットは新規注入されたもの。

参照: `docs/visual-signature.md` 第4節、および `scripts/render_videos.py` の `inject_visual_signature()`。

---

## 実行手順（Claude のフロー）

### Step 1: 前提確認

ユーザーから production_dir を受け取る。なければ「どの作品ですか？」と聞く。

```bash
ls productions/<YYYY>/<MM>/<slug>/manifest.json
ls productions/<YYYY>/<MM>/<slug>/00_inputs/video-prompts.md
ls productions/<YYYY>/<MM>/<slug>/20_cut_images/*/start_frame.png | wc -l
ls productions/<YYYY>/<MM>/<slug>/20_cut_images/*/main_frame.png  | wc -l
```

不足があればエラー報告。Skill 5 / Skill 7 を先に実行するよう案内。

### Step 2: エンジン選択

| カット種別 | 推奨エンジン | 理由 |
|---|---|---|
| 単独カット (face / hand / location) | `seedance` | 単発生成で安定、コスト低 |
| グループカット (Multi-shot) | **`kling-omni` 必須** | Multi-shot 連続セリフを 1 本で生成できる唯一の選択肢 |
| 戦闘・暴力描写 | `kling-omni` | safety filter が Seedance より緩い |
| moderation で連続拒否 | `kling-omni` に切替 | 柔軟性が高い |

**既定: 単独 = `seedance`、グループ = `kling-omni`**。orchestrator が cut の `group_id` で自動振り分け。

### Step 3: 実行

```bash
.claude/skills/cut-video-renderer/scripts/render_videos.py \
  productions/<YYYY>/<MM>/<slug> \
  --solo-engine seedance \
  --group-engine kling-omni \
  [--review]                       # 1 動画ごとに operator 確認
  [--max-cost 30.0]                # コスト上限
  [--filter 1-S1-C1]               # 特定 cut/group のみ
  [--dry-run]                      # API 呼ばず計画のみ表示
```

`scripts/` から `.env` を直接読まないので、実行前に環境変数を export：

```bash
set -a; source .env; set +a; \
.claude/skills/cut-video-renderer/scripts/render_videos.py productions/...
```

### Step 4: 結果確認

スクリプトはサマリを出力：

```
=== サマリ ===
  生成: 27 - ['1-S1-C1', '1-S1-C2', ..., 'G1__raw', 'G2__raw']
  split: 4 - ['G1__shotA', 'G1__shotB', 'G2__shotA', 'G2__shotB']
  skip: 0 - []
  失敗: 0 - []
  累積コスト: $24.30
```

manifest.json 確認：
```bash
cat productions/<.../>/manifest.json | jq '.stages.cut_videos, .cuts[0].video, .groups'
```

### Step 5: 報告

ユーザーに：
- 生成本数 / split 本数 / skipped / failed の内訳
- 累積コスト
- `30_cut_videos/{cut_id}.mp4` のサンプルパス（先頭 3 本くらい）
- グループカットの shot 境界精度（accurate / fallback どちらで split したか）
- 拒否（content moderation）があった場合は元プロンプトと改訂候補

---

## エンジン選択ガイド

詳細は `skill-designs/skill-8-cut-video-renderer.md` §5。

| 状況 | 推奨 |
|---|---|
| グループカット（連続セリフ） | `kling-omni` 必須 |
| 1 カット内で複雑なカメラ運動 | `kling-omni` |
| 単純な image-to-video（faces / hands / static） | `seedance` でコスト最適化 |
| moderation で連続拒否 | `--solo-engine kling-omni` で全部 kling に切替 |

---

## エラー対応

| エラー | 対応 |
|--------|------|
| `video-prompts.md が見つかりません` | Skill 5 (video-prompt-generator) を先に実行 |
| `start_frame / main_frame 欠落` | Skill 7 を当該カットだけ rerun |
| `<<<image_N>>> 解決失敗` | manifest の `cuts[*].images` を確認 |
| `Multi-shot 拒否` | 個別カットへフォールバック (operator 確認後) |
| `moderation_blocked` | prompt softer 化して rerun、または別エンジン |
| `rate_limit` | 指数バックオフ済み（2/8/30s） |
| `shot_boundary 取得不可` | Skill 5 の shot duration 累積で fallback split |
| `api_key_not_provided` | `.env` に `KLING_API_KEY` / `SEEDANCE_API_KEY` を追加 |

---

## 冪等性

スクリプトは下記条件で skip する：
- 単独カット: `manifest.cuts[i].video` が non-null かつ実 MP4 存在 → skip
- グループ: `manifest.groups[i].raw_video` + 全 `split_videos` 揃い → skip

未生成だけ作りたい: 普通に rerun。
全部作り直す: 該当 MP4 削除 + manifest の `cuts[*].video` / `groups[*].raw_video` を null。
特定カット/グループだけ: `--filter 1-S1-C1` または `--filter G1`、または MP4 削除 + manifest reset。

---

## ステージ更新

| state | 条件 |
|---|---|
| `pending` | 初期状態 |
| `in_progress` | 1 本以上生成済み、未完了あり |
| `complete` | 全 cut の video が揃った（グループは split_videos が揃った） |
| `failed` | generated == 0（全部失敗） |

---

## Skill 5 / Skill 7 と Skill 9 / Skill 10 との関係

- **上流 (Skill 5 = video-prompt-generator)**: video-prompts.md を生成。本Skillはそれを消費
- **上流 (Skill 7 = cut-image-renderer)**: start_frame / main_frame PNG を生成。本Skillはそれを keyframe として消費
- **並列 (Skill 9 = audio-renderer)**: Skill 3 完成時点で並列スタート可。本Skillの完了を待たない
- **下流 (Skill 10 = drama-editor)**: 本Skill出力の MP4 を Remotion Series で連結。グループは split 済みで並ぶので editor は単独カットと同じく扱える

`scripts/engines/` は本Skill固有（image系の `nanobanana.py` / `gpt_image_2.py` とはAPI仕様が違うので共有しない）。共通の signature 注入ロジックは将来 `lib/` 化候補。

---

## 設計判断の根拠（参考）

詳細: `skill-designs/skill-8-cut-video-renderer.md` §14。

要点:
- 入力契約が違う（image-prompts.yaml vs video-prompts.md + image refs）
- 出力単位が違う（PNG×2/cut vs MP4×1/cut + group split）
- API 仕様が違う（inline_data multi-ref vs image-to-video keyframe）
- 失敗コストが違う（$0.13/枚 vs $0.4〜$2/cut）
- グループ処理が違う（各 shot 独立 vs Multi-shot 1 本生成 + split）
