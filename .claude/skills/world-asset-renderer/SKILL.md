---
name: world-asset-renderer
description: Skill 2.5 (world-designer) が生成した world.md から、キャラ三面図と場面/空間の参照画像 PNG を実生成し、productions/{slug}/10_references/ に保存して manifest を更新する Skill。Skill 2.5 の execution backend として動作。Nanobanana Pro と OpenAI gpt-image-2 をエンジン選択可能。Use this skill whenever the user says '参照画像を生成して', 'リファレンス画像を作って', 'キャラ三面図を生成', 'ロケーション画像を生成', 'world-asset-renderer', 'render references', 'Skill 6を実行'. Do NOT use this skill to write image prompts (use world-designer instead), to generate per-cut images (use cut-image-renderer instead), or to generate videos (use cut-video-renderer instead).
---

# world-asset-renderer — 参照画像生成Skill (Skill 6)

このSkillは AIショートドラマ量産工場 Phase 1 の実行レイヤー。`world-designer`(Skill 2.5) が出力した `world.md` を消費して **キャラクターの三面図** と **ロケーションの参照画像** を実生成する。

詳細設計: `skill-designs/skill-6-world-asset-renderer.md`
プロジェクト全体計画: `docs/automation-plan.md`

---

## 何をするSkillか（一言で）

「**Skill 2.5 のテキスト設計を、実際の PNG 画像に変える**」

これまではしょうまが Midjourney / Flux Web UI に手作業で貼っていた工程を、API経由で自動化する。

---

## 起動条件

ユーザーから以下のような依頼があった時、このSkillを実行する：

- 「参照画像を生成して」
- 「リファレンス画像を作って」
- 「キャラ三面図を生成」
- 「Skill 6を実行」
- 「render references」
- 「`productions/2026/04/<slug>/` の世界観画像を作って」

---

## 入力（前提条件）

| 必須 | パス | 説明 |
|------|------|------|
| ✅ | `productions/{slug}/manifest.json` | `scripts/new_production.sh` で先に作成しておく |
| ✅ | `productions/{slug}/00_inputs/world.md` | Skill 2.5 (world-designer) の出力。下記スキーマに準拠した ```yaml character: / location: ``` ブロック含む |
| ✅ | `.env` の `OPENAI_API_KEY` または `GOOGLE_API_KEY` | 使うエンジンに応じて |

### world.md の必要スキーマ

```yaml
character:
  name: shoma                # kebab-case ASCII 必須
  display_name: "匠瞬"
  visual_keywords:           # 不変要素、英語
    - young East Asian male
    - sharp dark eyes
  phases:
    - phase_id: phase_01_isolated   # ^phase_NN_descriptor$ パターン必須
      image_prompt:
        prompt: "..."        # 英語推奨
        negative_prompt: "..."
        style: photorealistic
        aspect_ratio: "1:1"  # キャラ三面図はデフォルト 1:1
```

```yaml
location:
  loc_id: loc_01_takashi_room    # ^loc_NN_descriptor$ パターン必須
  image_prompt:
    prompt: "..."
    negative_prompt: "..."
    style: photorealistic
    aspect_ratio: "9:16"          # ロケはデフォルト 9:16（縦型）
```

`world.md` 内に複数の YAML ブロックが順不同で並んでいてOK。`character:` または `location:` をトップキーに持つブロックのみ抽出される。

---

## Visual Signature 規律（しょうま視覚的署名の自動注入）

**character.phases[*].image_prompt.prompt と location.image_prompt.prompt の最末尾に、`docs/visual-signature.md` 第1節の短縮トークンブロックを必ず注入する。**

これによって**素材段階（リファレンス画像）から Look が統一**される。orchestrator (`scripts/render_references.py`) は画像生成 adapter に prompt を投げる直前に、`cinematic anamorphic photography` アンカーが既存でない場合のみ自動 append する safety net を持つ（Skill 7 と同じパターン）。

参照: `docs/visual-signature.md` 第4節 — 各 Skill での適用方法。

---

## 実行手順（Claude のフロー）

### Step 1: 前提確認

ユーザーから production_dir（または slug）を受け取る。なければ「どの作品ですか？」と聞く。

```bash
ls productions/<YYYY>/<MM>/<slug>/manifest.json    # 存在確認
ls productions/<YYYY>/<MM>/<slug>/00_inputs/world.md
```

両方なければエラー報告。

### Step 2: エンジン選択

デフォルト: `gpt-image-2`（OpenAI）
代替: `nanobanana`（Google Imagen 4 / Gemini Flash Image）

ユーザーから明示指定があればそれに従う。指定がなければ `--engine gpt-image-2` で実行。
両エンジン比較したい場合は `--filter <name>` で1キャラだけ両方で生成して見せる。

### Step 3: 実行

```bash
.claude/skills/world-asset-renderer/scripts/render_references.py \
  productions/<YYYY>/<MM>/<slug> \
  --engine gpt-image-2 \
  [--review]                      # 1枚ごとに operator確認したい場合
  [--max-cost 5.0]                # コスト上限
  [--filter shoma]                # 特定キャラ/ロケのみ
  [--dry-run]                     # API呼ばずに計画だけ表示
```

`scripts/` から `.env` を直接読まないので、実行前に環境変数を export するか:

```bash
set -a; source .env; set +a; \
.claude/skills/world-asset-renderer/scripts/render_references.py productions/...
```

### Step 4: 結果確認

スクリプトはサマリを出力する：

```
=== サマリ ===
  生成: 5 - ['shoma/phase_01_isolated', 'shoma/phase_02_awakening', ...]
  skip: 0 - []
  失敗: 0 - []
  累積コスト: $0.21
```

manifest.json を確認：
```bash
cat productions/<.../>/manifest.json | jq '.stages.references, .characters[0], .locations[0]'
```

### Step 5: 報告

ユーザーに：
- 生成枚数 / skipped / failed の内訳
- 累積コスト
- `10_references/characters/*.png` のパスリスト
- 拒否（content moderation）があった場合は元プロンプトと改訂候補3つを提示

---

## エンジン選択ガイド

| シーン | 推奨エンジン | 理由 |
|--------|------------|------|
| **主人公キャラ（face_refs あり）** | **`nanobanana`（Pro = `gemini-3-pro-image-preview`）必須** | multi-ref 14枚 + identity 保持機構。gpt-image-1 /edits は単一 ref しか送れず face 反映が弱い |
| 副将・端役（face_refs なし） | どちらも可 | 品質はほぼ互角、コストで判断（gpt-image-2 medium $0.042 vs Pro 2K $0.134） |
| ロケ背景・空間 | どちらも可 | プロンプト追従は gpt-image-2、雰囲気は Pro |
| 戦争・歴史物（人物登場） | `nanobanana` Pro | `safetySettings: BLOCK_ONLY_HIGH` で moderation 緩和、人物・暴力描写が通りやすい |
| 戦争・歴史物（背景のみ） | `gpt-image-2` | コスト効率優先、人物トリップなし |

**運用ルール:**
1. 主人公キャラに face_refs を必ず設定（`world.md` の character ブロックに `face_refs:` 配列）
2. **face_refs がある場合、テキストプロンプトに顔・表情・髪・目・瞳・眉・肌の記述を入れない**（Nano Banana Pro はテキストと画像の両方を identity 信号として処理し、両者が conflict すると顔がブレる）
3. 主人公以外で face_refs を使わない場合は、テキストで顔を詳細記述してOK
4. 迷ったら **gpt-image-2 で先に試して、不満なら `--engine nanobanana` で再生成**。manifest が冪等性を保証

詳細仕様: `references/nanobanana.md` / `references/gpt-image-2.md`

---

## エラー対応

| エラー | 対応 |
|--------|------|
| `manifest.json が見つかりません` | 先に `scripts/new_production.sh <slug>` を実行 |
| `00_inputs/world.md が見つかりません` | Skill 2.5 出力を `00_inputs/` に配置 |
| `world.md から ```yaml ブロックが見つかりません` | Skill 2.5 出力スキーマを確認、character: / location: トップキー必須 |
| `api_key_not_provided` | `.env` の該当 API キーを確認、ユーザーから受領 |
| `moderation_blocked` | プロンプト改訂候補を提示し、world.md を更新してから rerun |
| `rate_limit` | 既に内部で 2/8/30秒バックオフ済み。さらに失敗したら手動再実行 |

---

## 冪等性

スクリプトは `manifest` の `characters[*].phases[*].ref_image` と `locations[*].ref_image` を見て **既に生成済みのアセットは skip する**。同じ作品で何度叩いても安全。

未生成だけ作りたい場合: 普通に rerun。
全部作り直したい場合: 該当 PNG を削除してから rerun。
特定アセットだけ作り直したい場合: PNG 削除 + manifest の `ref_image` を `null` に戻してから rerun。

---

## ステージ更新

実行中: `manifest.stages.references.status = "in_progress"`
全アセット完了: `manifest.stages.references.status = "complete"`
何か失敗: `failed`（`generated == 0` の場合）または `in_progress` のまま（部分成功）

---

## 設計判断の根拠（参考）

なぜ Skill 2.5 を拡張せず別Skillにしたか:
1. 実行モデルが違う（ルールMD vs Pythonスクリプト）
2. ライフサイクルが違う（プロンプト安定 vs API頻繁変更）
3. 失敗コストが違う（無料リトライ vs 課金）
4. オペ動線が違う（設計確認 → 課金実行を分けたい）

詳細: `docs/automation-plan.md` 第2節、`skill-designs/skill-6-world-asset-renderer.md`
