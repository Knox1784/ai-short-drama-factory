---
name: cut-image-renderer
description: Skill 4 (image-prompt-generator) が生成した image-prompts.yaml の各カットから、start_frame.png と main_frame.png を実生成する Skill。Skill 6 が用意した character ref / location ref に加え、しょうま本人の source_faces を multi-ref で重ねる **Identity Stack** で顔一貫性を保つ。Skill 4 の execution backend として動作。Use this skill whenever the user says 'カット画像を生成して', 'カットの静止画を作って', 'start_frame と main_frame を生成', 'render cut images', 'Skill 7を実行', 'cut-image-renderer'. Do NOT use this skill to write image prompts (use image-prompt-generator instead), to generate world reference sheets (use world-asset-renderer instead), or to generate videos (use cut-video-renderer instead).
---

# cut-image-renderer — カット画像生成Skill (Skill 7)

このSkillは AIショートドラマ量産工場 Phase 2 の実行レイヤー。`image-prompt-generator`(Skill 4) が出力した `image-prompts.yaml` を消費して、各カットの **start_frame.png** と **main_frame.png** を生成する。

詳細設計: `skill-designs/skill-7-cut-image-renderer.md`
プロジェクト全体計画: `docs/automation-plan.md`

---

## 何をするSkillか（一言で）

「**Skill 4 のカット別プロンプト YAML を、実際の PNG 画像に変える**」

Skill 6 が用意した character ref（三面図）と location ref（空間）を素材に、**Identity Stack methodology**（後述）で multi-ref を組み合わせて Nanobanana Pro / gpt-image-2 に投げる。

---

## 起動条件

ユーザーから以下のような依頼があった時、このSkillを実行する：

- 「カット画像を生成して」
- 「カットの静止画を作って」
- 「start_frame と main_frame を生成」
- 「Skill 7を実行」
- 「render cut images」
- 「`productions/2026/04/<slug>/` のカット画像を作って」

---

## 入力（前提条件）

| 必須 | パス | 説明 |
|------|------|------|
| ✅ | `productions/{slug}/manifest.json` | Skill 6 で characters/locations の ref_image が埋まっている必要 |
| ✅ | `productions/{slug}/00_inputs/image-prompts.yaml` | Skill 4 (image-prompt-generator) の出力。下記スキーマに準拠 |
| ✅ | `productions/{slug}/00_inputs/world.md` | Skill 2.5 出力。character の **face_refs** を読む |
| ✅ | `productions/{slug}/10_references/characters/*.png` | Skill 6 の出力（Phase 1 三面図） |
| ✅ | `productions/{slug}/10_references/locations/*.png` | Skill 6 の出力（空間） |
| 主人公出演時必須 | `productions/{slug}/10_references/source_faces/*.{jpg,jpeg,png}` | しょうま本人の顔素材（face_refs で参照される） |
| ✅ | `.env` の `GOOGLE_API_KEY` および/または `OPENAI_API_KEY` | エンジンに応じて |

### image-prompts.yaml の必要スキーマ

```yaml
- cut_number: "1-S1-C1"   # または cut_id
  scene: "..."
  duration_sec: 3
  camera_angle: "ECU"
  phase_id: "phase_01_slave"

  reference_assets:
    characters:
      - tag: "<<<character:shoma:phase_01_slave>>>"
        file: "..."
    location:
      tag: "<<<location:loc_01_slave_quarters>>>"
      file: "..."

  start_frame:
    prompt: >
      <<<character:shoma:phase_01_slave>>> <<<location:loc_01_slave_quarters>>>
      hand polishing leather shoe slowly, calm tension,
      tight close-up of muddy hands only, shallow DOF,
      single beam of dim window light, photorealistic, 9:16
    negative_prompt: "..."
    style: photorealistic
    aspect_ratio: "9:16"

  main_frame:
    prompt: >
      <<<character:shoma:phase_01_slave>>> <<<location:loc_01_slave_quarters>>>
      hand pauses mid-motion, slight tremor begins,
      ECU same composition, shadow deepening,
      photorealistic, 9:16
    negative_prompt: "..."
    style: photorealistic
    aspect_ratio: "9:16"

  environment:
    source: "loc_01_slave_quarters"
    reuse_from: null
    light_override: null

  notes: "..."
```

### Identity Stack（核心 methodology）

主人公（しょうま投影キャラ）出演カットでは、orchestrator が **3層 multi-ref** を構築する：

```
[ source_faces 3〜6枚 ]      ← world.md の character.face_refs から
       ↓ + 
[ Phase 1 三面図 1枚 ]       ← <<<character:shoma:phase_01_slave>>> の resolve 結果
       ↓ +
[ location ref 1枚 ]         ← <<<location:loc_01_slave_quarters>>> の resolve 結果
       ↓
[ 計 5〜8 inline_data → adapter.generate(refs=...) ]
```

**理由:** Phase 1 三面図単体では多カット間で identity drift する。source_faces を毎カット直接注入することで cut level で再 anchor。LoRA/DreamBooth と同じ哲学を multi-ref API で実現。

**プロンプト規律:** タグ除去後の本文には **顔・髪・目・表情・年齢・人種を一切記述しない**（Skill 6 と同じ）。行動・感情・カメラ画角・光のみ。

### Visual Signature 自動注入 (orchestrator safety net)

`render_cuts.py` は adapter に prompt を投げる直前に、`docs/visual-signature.md` 第1節の短縮トークンブロック（`cinematic anamorphic photography ...` で始まる ~440 chars）を **prompt 末尾に必ず付与する**。`cinematic anamorphic photography` アンカーが既存の場合は二重注入しない。

これにより:
- Skill 4 が image-prompts.yaml に signature を書き忘れても、Skill 7 が自動補正
- ログ出力に `[+sig]` マーカーが出るカットは signature が新規注入されたもの
- `docs/visual-signature.md` を更新するとすべての作品の今後の生成に反映される（Single Source of Truth）

参照: `docs/visual-signature.md` 第4節、および `scripts/render_cuts.py` の `inject_visual_signature()`。

---

## 実行手順（Claude のフロー）

### Step 1: 前提確認

ユーザーから production_dir を受け取る。なければ「どの作品ですか？」と聞く。

```bash
ls productions/<YYYY>/<MM>/<slug>/manifest.json
ls productions/<YYYY>/<MM>/<slug>/00_inputs/image-prompts.yaml
ls productions/<YYYY>/<MM>/<slug>/10_references/characters/
ls productions/<YYYY>/<MM>/<slug>/10_references/locations/
```

不足があればエラー報告。Skill 4 / Skill 6 を先に実行するよう案内。

### Step 2: エンジン選択

| カット種別 | 推奨エンジン | 理由 |
|---|---|---|
| 主人公（face_refs あり）出演 | `nanobanana` Pro | source_faces を multi-ref で送れる唯一の選択肢 |
| 副将のみ / インサート / location only | どちらも可 | 顔保持要求弱い |
| 戦闘・暴力描写 | `nanobanana` Pro | safetySettings で moderation 緩和 |

**既定: `nanobanana`**。コストは高めだが量産時の品質ばらつきが致命的損失。

### Step 3: 実行

```bash
.claude/skills/cut-image-renderer/scripts/render_cuts.py \
  productions/<YYYY>/<MM>/<slug> \
  --engine nanobanana \
  [--review]                       # 1枚ごとに operator確認
  [--max-cost 10.0]                # コスト上限
  [--filter 1-S1-C1]               # 特定カットのみ生成
  [--frames start,main]            # 特定フレームのみ生成（既定: 両方）
  [--dry-run]                      # API呼ばず計画のみ表示
```

`scripts/` から `.env` を直接読まないので、実行前に環境変数を export：

```bash
set -a; source .env; set +a; \
.claude/skills/cut-image-renderer/scripts/render_cuts.py productions/...
```

### Step 4: 結果確認

スクリプトはサマリを出力：

```
=== サマリ ===
  生成: 56 - ['1-S1-C1/start_frame', '1-S1-C1/main_frame', ...]
  skip: 0 - []
  失敗: 0 - []
  累積コスト: $7.50
```

manifest.json 確認：
```bash
cat productions/<.../>/manifest.json | jq '.stages.cut_images, .cuts[0]'
```

### Step 5: 報告

ユーザーに：
- 生成枚数 / skipped / failed の内訳
- 累積コスト
- `20_cut_images/{cut_id}/start_frame.png` のサンプルパス
- 顔の identity 保持状況（先頭3カットくらい目視チェック）
- 拒否（content moderation）があった場合は元プロンプトと改訂候補

---

## エンジン選択ガイド

詳細は `skill-designs/skill-7-cut-image-renderer.md` §5。

| 状況 | 推奨 |
|---|---|
| 主人公出演 | `nanobanana` Pro 必須 |
| 顔がほぼ映らない（手・物・遠景） | `gpt-image-2` でコスト最適化 |
| moderation で連続拒否 | `--engine nanobanana` で BLOCK_ONLY_HIGH に切替 |
| Pro quota が逼迫（量産時） | Tier 2 / 3 への昇格を検討 |

---

## エラー対応

| エラー | 対応 |
|--------|------|
| `image-prompts.yaml が見つかりません` | Skill 4 (image-prompt-generator) を先に実行 |
| `タグ解決失敗: <<<character:shoma:phase_01_slave>>> → ref_image=null` | Skill 6 を当該アセットだけ rerun |
| `face_refs に書いた image が source_faces/ に無い` | gdown で追加 DL |
| `moderation_blocked` | image-prompts.yaml の該当カット prompt を softer に書き直して rerun |
| `Pro free tier quota=0` | billing 有効化（Tier 1 必須） |
| `inline_data > 7MB` | source_faces の重い JPEG を圧縮 or 別画像に差替 |
| `rate_limit` | バックオフ済み（2/8/30s）。さらに失敗なら `--max-cost` 下げて少しずつ |

---

## 冪等性

スクリプトは `manifest.cuts[*].images.start_frame` / `main_frame` の non-null + 実 PNG 存在 を見て **既に生成済みのカットは skip する**。同じ作品で何度叩いても安全。

未生成だけ作りたい: 普通に rerun。
全部作り直す: 該当 PNG 削除 + manifest の `images.*` を null。
特定カットだけ: `--filter 1-S1-C1`、または PNG 削除 + manifest reset。

---

## ステージ更新

| state | 条件 |
|---|---|
| `pending` | 初期状態 |
| `in_progress` | 1枚以上生成済み、未完了 cut あり |
| `complete` | 全 cut の start_frame.png + main_frame.png が揃った |
| `failed` | generated == 0（全カット失敗） |

---

## Skill 6 と Skill 8 との関係

- **上流 (Skill 6 = world-asset-renderer)**: characters[*].phases[*].ref_image / locations[*].ref_image を埋める。本Skillはそれを参照する
- **下流 (Skill 8 = cut-video-renderer)**: 本Skill出力の start_frame / main_frame を image-to-video の入力に使う

`scripts/engines/` は Skill 6 と symlink 共有（DRY）。エンジン仕様変更時の二重メンテを回避。

---

## 設計判断の根拠（参考）

詳細: `skill-designs/skill-7-cut-image-renderer.md` §13。

要点:
- 入力契約が違う（world.md vs image-prompts.yaml）
- 出力単位が違う（キャラ×phase の単発 vs カット×2frame）
- 参照解決ロジックが違う（face_refs 直読 vs Identity Stack 構築）
- 数量規模が違う（6〜15枚 vs 60枚/作品）
