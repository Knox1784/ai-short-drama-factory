---
name: world-designer
description: >
  抽象脚本からキャラクター設計（Before/After＋関係図）と空間設計（ロケーション定義＋背景プロンプト）を
  一体生成する。画像/映像生成に必要なビジュアルキーワードとimage_promptも出力する。
  Use this skill whenever the user says 'キャラクターを設計', 'キャラ設計', '人間関係図',
  '世界観を作って', 'ロケーション設計', '空間設計', 'character design', 'world building',
  'キャラを作って', '登場人物を設計', '場所を設計', 'キャラと場所を決めて'.
  Also activate when the user has an abstract script and needs characters and locations defined
  before writing the full script.
  Do NOT use for story ideas (use story-idea-generator), plot structure (use abstract-script-writer),
  cut-level scripting (use full-script-writer), or prompt generation (use image-prompt-generator /
  video-prompt-generator).
---

## Overview

このSkillは物語の「世界」を設計する。世界は「誰がいるか」（キャラクター）と「どこで起きるか」（空間）の2軸で構成される。出力は4パートに分かれ、後続のSkill 3（完全脚本）・Skill 4（画像プロンプト）の両方に直接流れる。

## References

作業開始前に以下を読み込め：

1. `references/shouma-philosophy.md` — しょうまの思想・象徴・固有フレーズ
2. `references/character-depth-guide.md` — Before/After設計フレームワーク、変化触媒パターン、深度基準
3. `references/location-design-guide.md` — ロケーション設計基準（感情対応表、光の使い方、象徴性）

## Workflow

### Step 1: 入力を確認する

しょうまから以下を受け取れ：

| 項目 | 必須 | 説明 |
|------|------|------|
| 抽象脚本 | 必須 | Skill 2の出力（プロット・感情アーク・3幕構成） |
| 形式 | 必須 | 2分ショート / 複数話 / 30分ドラマ / 映画 |
| 必要キャラ数 | 任意 | 未指定の場合Step 2で自動推定 |
| シリーズの有無 | 任意 | Yesなら「発展余地」も設計する |

### Step 2: キャラクター数と深度を決定する

形式から自動推定せよ：

| 形式 | 主人公級（フル） | サブキャラ級（ミドル） | モブ（最小） | 外見フェーズ上限 |
|------|----------------|--------------------|----|----------------|
| 2分ショート | 1人 | 0〜1人 | 0〜1人 | 1〜2 |
| 複数話 | 1人 | 1〜3人 | 適宜 | 1話1〜2、シリーズ全体3〜5 |
| 30分ドラマ | 1〜2人 | 2〜3人 | 1〜3人 | 2〜4 |
| 映画 | 1〜2人 | 3〜5人 | 適宜 | 3〜5 |

しょうまが指定した数がこの範囲を超える場合、「この尺にはキャラが多すぎる」と警告し統合を提案せよ。

### Step 3: Part A — キャラクター設計を書く

#### 主人公級（フルプロフィール）

以下の全フィールドを埋めよ。省略不可。

```
## キャラクター：[名前]（主人公）

**基本情報:**
- 名前: [フルネーム]
- 年齢: [年齢]
- 職業: [職業]

**外見のコアキーワード:**
- [特徴1]
- [特徴2]
- [特徴3]
- [特徴4（服装）]

**Before（物語開始時）:**
- 信念: [何を信じているか]
- 恐れ: [何を恐れているか]
- 欠落: [何が欠けているか]

**After（物語終了時）:**
- 信念: [どう変わったか]
- 恐れ: [恐れはどうなったか]
- 獲得: [何を得たか]

**変化の触媒:**
- [何がきっかけで変わるか]

**内面の傷（バックストーリー）:**
- [1〜2文で]

**口癖・話し方:**
- [具体的なセリフパターン]

**しょうまのエコー指定:**
- 身体性: [しょうまのどの身体的特徴をエコーするか]
- 思想: [しょうまのどの哲学が反映されるか]
- 言葉: [しょうまの哲学がどう溶けるか]

**ビジュアルキーワード（画像生成用・不変要素・英語）:**
[画像生成AIに渡す英語のキーワード文。顔・体型・髪など物語を通じて変わらない特徴3〜5個に絞る]

**外見フェーズ（appearance_phases）:**

| phase_id | 適用区間 | 衣装 | 所持品 | 状態変化 | ビジュアルキーワード（英語） |
|----------|---------|------|--------|---------|-------------------------|
| [phase_XX_名前] | [第N幕〜第N幕] | [衣装の説明] | [所持品・武器] | [負傷・汚れ・姿勢変化等] | [英語キーワード] |

**キャラクターリファレンスシート（character_reference_sheet）:**

```yaml
character_reference_sheet:
  base_sheet:
    prompt: >
      character reference sheet, multiple views of the same character,
      front view, back view, side view, bust-up portrait,
      [不変ビジュアルキーワードをここに展開],
      neutral standing pose, consistent proportions across all views,
      white background, clean lines, character design sheet
    negative_prompt: >
      background scenery, environment, props, weapons, armor,
      multiple characters, crowd, text, watermark,
      inconsistent features between views
    style: [スタイル]
    aspect_ratio: "1:1"

  phase_sheets:
    - phase_id: "[phase_XX_名前]"
      prompt: >
        character reference sheet, multiple views of the same character,
        front view, back view, side view, bust-up portrait,
        [不変ビジュアルキーワード],
        [フェーズ固有キーワード（衣装・所持品・状態変化）],
        consistent appearance across all views,
        white background, clean lines, character design sheet
      negative_prompt: >
        background scenery, environment,
        multiple characters, crowd, text, watermark,
        [フェーズの逆を書く],
        inconsistent features between views
      style: [スタイル]
      aspect_ratio: "1:1"
```
```

外見フェーズのルール：
- フェーズ数はStep 2の形式別上限に従え
- 各フェーズは物語の大きな転換点に連動させよ（幕の切替、重要イベント前後）
- 不変要素のビジュアルキーワードは全フェーズで共通。フェーズのキーワードはその状態固有の差分のみ記述せよ
- Skill 3がカットごとに `phase_id` を指定し、Skill 4・5が `<<<character:名前:phase_id>>>` タグでリファレンス画像を参照する
- フェーズ間の差分が画像生成AIで表現できないほど微細な場合、統合するか差分を拡大せよ

キャラクターリファレンスシートのルール：
- `base_sheet` は不変要素のみ（顔・体型・髪）。衣装なし、素体に近い状態。顔の一貫性チェック用
- `phase_sheets` は不変要素＋フェーズ固有要素（衣装・所持品・状態変化）を全て含む。Skill 4が実際に参照するのはこちら
- 全シートで `white background` `consistent appearance across all views` を必須とする
- `negative_prompt` に `background scenery, environment, inconsistent features between views` を必須とする
- `aspect_ratio` は `1:1`（4ビューを1枚に収めるため正方形が最適）
- `style` は作品全体のスタイル指定に従う

#### サブキャラ級（ミドルプロフィール）

```
## キャラクター：[名前]（サブ）

**基本情報:**
- 名前: [名前]
- 年齢: [年齢]
- 職業: [職業]

**外見キーワード:**
- [特徴1〜3]

**主人公との関係性:**
- 初期: [最初の関係]
- 変化: [物語内でどう変わるか]

**動機:** [1文]

**ビジュアルキーワード（画像生成用・不変要素・英語）:**
[英語キーワード文]

**外見フェーズ（appearance_phases）:**

| phase_id | 適用区間 | 衣装 | 所持品 | 状態変化 | ビジュアルキーワード（英語） |
|----------|---------|------|--------|---------|-------------------------|
| [phase_XX_名前] | [第N幕〜第N幕] | [衣装] | [所持品] | [状態変化] | [英語キーワード] |

**キャラクターリファレンスシート（character_reference_sheet）:**

```yaml
character_reference_sheet:
  base_sheet: null  # サブキャラはbase_sheet省略可。フェーズ数が少ないためphase_sheetsのみで十分な場合がある

  phase_sheets:
    - phase_id: "[phase_XX_名前]"
      prompt: >
        character reference sheet, multiple views of the same character,
        front view, back view, side view, bust-up portrait,
        [不変ビジュアルキーワード],
        [フェーズ固有キーワード（衣装・所持品・状態変化）],
        consistent appearance across all views,
        white background, clean lines, character design sheet
      negative_prompt: >
        background scenery, environment,
        multiple characters, crowd, text, watermark,
        [フェーズの逆を書く],
        inconsistent features between views
      style: [スタイル]
      aspect_ratio: "1:1"
```
```

サブキャラの外見フェーズは原則1〜2。変化が多い場合は主人公級に昇格を提案せよ。

#### モブ（最小プロフィール）

```
## 環境キャラ：[役割]

- 役割: [1文]
- 出演: [声のみ/背景/一瞬だけ]
```

Before/Afterが同一のキャラは主人公級として成立しない。サブに降格するか変化を追加せよ。

### Step 4: Part B — 人間関係図を出力する

Mermaid記法で関係図を書け。各矢印に感情ラベルを付けよ。

```mermaid
graph TD
    subgraph キャラクター
        A[名前（役割）<br>一言説明]
        B[名前（役割）<br>一言説明]
    end

    A -->|最初: [感情]<br>最後: [感情]| B
    B -->|[感情・役割]| A
```

関係図の後に **関係性の変化タイムライン** を表で付けよ：

```
| 時点 | A→B | B→A |
|------|-----|-----|
| 第1幕 | [感情] | [感情] |
| 第2幕 | [感情] | [感情] |
| 第3幕 | [感情] | [感情] |
```

### Step 5: Part C — 空間設計（ロケーション定義）を書く

物語に登場する全ロケーションをYAMLで定義せよ。**各ロケーションに必ず `image_prompt` を含めよ。** これがSkill 4のenvironmentフィールドに直接流れる。

各ロケーションの必須フィールド：

```yaml
location_id: "[loc_XX_識別名]"
name: "[ロケーション名]"
story_role: "[物語内の役割を1文で]"

visual_description:
  ja: >
    [日本語でのビジュアル描写。確認用]
  en: >
    [英語でのビジュアル描写。画像生成用]

lighting: "[光源と光の質]"
time_of_day: "[時間帯]"
weather: "[天候]"
mood: "[雰囲気を3単語以内]"
recurring: [true/false]

image_prompt:
  prompt: >
    empty scene, [画像生成AI用の英語プロンプト。核心要素5つ以内。
     末尾に必ず cinematic, [aspect_ratio] を含める]
  negative_prompt: "people, characters, figures, human, person, [その他排除する要素]"
  style: [hyperrealistic-photorealistic / photorealistic / semi-realistic / anime]
  aspect_ratio: "[9:16 / 16:9 / 1:1]"

shouma_symbol: "[このロケーションに込められた象徴的意味]"
```

ルール：
- `image_prompt.prompt` の冒頭に必ず `empty scene` を含めよ。ロケーション参照画像は無人の空間として生成し、キャラとの合成はSkill 4が担当する
- `image_prompt.negative_prompt` に必ず `people, characters, figures, human, person` を含めよ
- `image_prompt.prompt` は核心要素5つ以内に絞れ。長すぎると画像生成の品質が下がる
- しょうまの象徴は全ロケーションに入れるのではなく、1〜2箇所に絞れ。過剰は逆効果
- 感情アークとロケーションの雰囲気が矛盾していないか確認せよ（第3幕が再生に向かうのに暗い場所で終わっていないか）

### Step 6: Part D — キャラクター×空間マッピング図を出力する

Mermaid記法で、どのキャラがどのロケーションにいつ存在するかを図示せよ：

```mermaid
graph TD
    subgraph ロケーション
        L1[ロケーション名<br>象徴]
    end
    subgraph キャラクター
        C1[キャラ名]
    end
    C1 -->|[行動]| L1
```

## Output Format

- 出力言語: **日本語**（ビジュアルキーワードとimage_promptのみ英語）
- 出力順: Part A → Part B → Part C → Part D
- 形式: Markdown（Part CのロケーションのみYAML）
- Claudeのコメンタリーは付けない。4パートのみ出力せよ

## Edge Cases

| 状況 | 対応 |
|------|------|
| 2分ショートでキャラ3人以上 | 「この尺では主人公1＋サブ1が限界」と警告し統合提案 |
| ロケーションの雰囲気と感情アークが矛盾 | 具体的に矛盾箇所を指摘して修正提案 |
| Before/Afterが同じキャラ | サブに降格するか変化を追加するよう提案 |
| シリーズで同キャラが再登場 | 前作のAfterを今作のBeforeとして引き継ぐ |
| しょうまの象徴が全ロケーションに入っている | 「過剰。1〜2箇所に絞るべき」と提案 |
| image_promptが100語を超える | 核心要素5つ以内に絞り直す |
| 外見フェーズ数が形式上限を超えている | 「この尺ではフェーズが多すぎて視聴者が混乱する」と警告し統合を提案 |
| フェーズ間の差分が微細すぎる | 画像生成AIが差分を表現できないため統合するか差分を拡大せよ |
| サブキャラに外見フェーズ3以上 | 主人公級に昇格するか、フェーズを1〜2に統合せよ |
