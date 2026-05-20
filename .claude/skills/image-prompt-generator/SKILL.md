---
name: image-prompt-generator
description: >
  完全脚本のカットごとに、画像生成AI用のYAMLプロンプト（start_frame＋main_frame＋environment）を出力する。
  キャラのビジュアルキーワードとロケーションのimage_promptを統合し、一貫性のある画像生成指示を作る。
  Use this skill whenever the user says '画像プロンプトを作って', '絵コンテを生成',
  'image prompt', 'start_frame', 'main_frame', '画像生成用のプロンプト',
  'カットごとの画像指示', 'YAML画像プロンプト', '静止画プロンプト', '画像指示書を作って'.
  Also activate when the user has a full script and needs image generation prompts per cut.
  Do NOT use for story ideas (use story-idea-generator), script writing (use abstract-script-writer
  / full-script-writer), character design (use world-designer), or video prompts
  (use video-prompt-generator).
---

## Overview

このSkillは完全脚本の各カットに対し、画像生成AI用のプロンプトをYAML形式で出力する。各カットに3種類の画像（start_frame / main_frame / environment）のプロンプトを生成する。ツール名は含めない（ツール選択はオペレーターが判断）。

### リファレンス画像前提の設計原則

**このSkillは、Skill 2.5で定義したキャラクター・空間から事前にリファレンス画像が生成済みであることを前提とする。**

カットごとの画像生成時に、キャラリファレンス画像＋空間リファレンス画像を参照素材として画像生成AIに同時入力する。つまり画像生成AIは「キャラがどんな顔か」「部屋がどんな見た目か」を画像で既に知っている。

**リファレンス画像の形式（Skill 2.5が生成）:**
- **キャラクター:** 三面図シート（前・後・横・胸上の4ビュー、白背景、1:1）。base_sheet（不変要素のみ）とphase_sheet（衣装込み）の2層構造。Skill 4が参照するのはphase_sheet
- **ロケーション:** 無人の背景画像（人物を含まない空の空間、9:16）。キャラとの合成はこのSkill 4のプロンプトで行う

したがって、プロンプトのテキスト部分でキャラの容姿や空間の見た目を再記述してはならない。代わりにタグ参照（`<<<character:名前:phase_id>>>` `<<<location:location_id>>>`）で素材を指定し、テキスト部分にはそのカット固有の差分情報（ポーズ・表情・構図・カメラ・光の変化・スタイル）のみを記述する。

### Visual Signature 規律（しょうま視覚的署名の自動注入）

**全カットの `start_frame.prompt` / `main_frame.prompt` の最末尾に、`docs/visual-signature.md` 第1節の短縮トークンブロックを必ずそのまま append すること。**

これは Hollywood Cinematic + しょうま独自モチーフ（単一光源で隔離・埃の粒子・手と目への執着・後ろ姿・暖寒対比）を全自動の量産工場で常に画面に出すための **Single Source of Truth** 戦略。

参照: `docs/visual-signature.md` 第4節 — 各 Skill での適用方法。

**運用ルール:**
- 短縮トークンの中身は `docs/visual-signature.md` を都度読んで取得（ハードコード禁止）。
- 既に prompt 末尾に `cinematic anamorphic photography` アンカーがある場合は二重注入しない。
- Skill 7 (cut-image-renderer) の orchestrator にも safety net があるが、Skill 4 段階で確実に注入することで「作品ごとにブレない」品質を担保する。

## References

作業開始前に以下を読み込め：

1. `references/image-prompt-best-practices.md` — プロンプトの書き方、ネガティブプロンプトのパターン、スタイル語彙集
2. `docs/visual-signature.md` — Visual Signature の Single Source of Truth。第1節の短縮トークンを各カット prompt 末尾に注入する

## Workflow

### Step 1: 入力を確認する

| 項目 | 必須 | ソース |
|------|------|--------|
| 完全脚本 | 必須 | Skill 3の出力（カット表、ト書き、各カットのphase_id） |
| キャラリファレンス画像一覧 | 必須 | Skill 2.5の `character_reference_sheet.phase_sheets` から生成済みの三面図シート（白背景4ビュー、1:1） |
| 空間リファレンス画像一覧 | 必須 | Skill 2.5の `image_prompt` から生成済みの無人背景画像（人物なし、9:16） |
| キャラのappearance_phases | 必須 | Skill 2.5 Part Aの外見フェーズ定義（タグ名とphase_idの紐づけ用） |
| ロケーション定義 | 必須 | Skill 2.5 Part CのYAML（タグ名とlocation_idの紐づけ用） |
| スタイル指定 | 任意 | hyperrealistic-photorealistic / photorealistic / semi-realistic / anime（デフォルト: hyperrealistic-photorealistic） |

キャラリファレンス画像・空間リファレンス画像がない場合、「リファレンス画像が未生成です。Skill 2.5からリファレンス画像を先に生成してください」と警告して停止せよ。

### Step 2: YAMLヘッダーを出力する

```yaml
# ========================================
# 画像プロンプト一覧
# 作品: [タイトル]
# 総カット数: [数]
# スタイル: [スタイル]
# アスペクト比: [比率]
# ========================================
```

### Step 3: 各カットのプロンプトを生成する

全カットに対して以下のYAML構造で出力せよ。**出力言語は英語。**

```yaml
- cut_number: "[カット番号]"
  scene: "[シーンの要約（英語）]"
  duration_sec: [秒数]
  camera_angle: "[画角]"
  phase_id: "[Skill 3カット表の外見フェーズID]"

  reference_assets:
    characters:
      - tag: "<<<character:[名前]:[phase_id]>>>"
        file: "[リファレンス画像ファイル名]"
    location:
      tag: "<<<location:[location_id]>>>"
      file: "[リファレンス画像ファイル名]"

  start_frame:
    prompt: >
      <<<character:[名前]:[phase_id]>>> <<<location:[location_id]>>>
      [ポーズ・動作の開始状態], [表情・感情],
      [構図（キャラと空間の位置関係）],
      [カメラアングル・被写界深度],
      [光の状態（リファレンスからの差分がある場合のみ）],
      [style], [aspect_ratio]
    negative_prompt: "[排除要素]"
    style: [スタイル]
    aspect_ratio: "[比率]"

  main_frame:
    prompt: >
      <<<character:[名前]:[phase_id]>>> <<<location:[location_id]>>>
      [動作のピーク状態], [感情表現のピーク],
      [構図の変化（キャラの移動・向きの変化）],
      [カメラアングル],
      [光の変化（転換点など）],
      [style], [aspect_ratio]
    negative_prompt: "[排除要素]"
    style: [スタイル]
    aspect_ratio: "[比率]"

  environment:
    source: "[Skill 2.5のlocation_id]"
    reuse_from: "[同一ロケーションの初出カット番号 / null（初出の場合）]"
    light_override: "[このカットで光条件がリファレンスと異なる場合のみ記述 / null]"

  notes: "[演出上の注意点]"
```

### タグ参照のルール

**タグ命名規則:**

| タグ形式 | 参照先 | 例 |
|---------|-------|-----|
| `<<<character:[名前]:[phase_id]>>>` | キャラのphase_sheet三面図（白背景4ビュー、1:1） | `<<<character:takashi:phase_01_isolated>>>` |
| `<<<location:[location_id]>>>` | ロケーションの無人背景画像（人物なし、9:16） | `<<<location:loc_01_takashi_room>>>` |

**start_frame / main_frame のプロンプトに書くもの（カット固有の差分のみ）:**
- ポーズ・動作（何をしているか）
- 表情・感情（どんな顔か）
- 構図（キャラと空間の位置関係 — 画面のどこにキャラがいるか、他キャラとの距離感）
- カメラアングル・画角・被写界深度
- 光の差分（リファレンスと異なる場合のみ。転換点での色温度変化など）
- スタイル・アスペクト比

**start_frame / main_frame のプロンプトに書いてはいけないもの（タグが担う）:**
- キャラの顔・体型・髪の特徴（リファレンス画像で伝達済み）
- キャラの衣装・所持品（外見フェーズのリファレンス画像で伝達済み）
- 背景の基本構造・家具・小道具（ロケーションのリファレンス画像で伝達済み）
- 背景の基本的な光・雰囲気（ロケーションのリファレンス画像で伝達済み）

**environment:**
- リファレンス画像が既にあるため、テキストプロンプトでの再記述は不要
- `source` でlocation_idを指定し、`reuse_from` で初出カットを参照
- 光条件がリファレンスと異なる場合のみ `light_override` で差分を記述

**negative_prompt:**
- スタイルの逆を書く（photorealisticなら `cartoon, anime, illustration`）
- シーンの雰囲気の逆を書く（暗い部屋なら `bright, sunny, daylight`）

**複数キャラが同一カットに登場する場合:**
- `reference_assets.characters` に複数タグを列挙
- プロンプト内で構図（キャラ間の位置関係・距離・向き）を明示的に記述せよ

### 画面外話者の取り扱い（重要）

Skill 3 のカット表に可視性タグ (OFF=画面外) (V.O.=ボイスオーバー) (FILTER=機械越し) が付いた話者は、**そのカットの画像生成に一切登場させてはならない**。

**ルール:**
- `reference_assets.characters` に含めない（リファレンス画像を読ませない）
- start_frame / main_frame のプロンプトテキストに書かない
- カット表の「画面内話者」フィールドに列挙されたキャラのみを `reference_assets` に採用せよ
- 代わりに、カット表の Subject に記述された「声の出所」または「聞いている側の反応」のみをプロンプトに反映せよ

**心の声 (心) は例外:** 話者は画面内にいるため、通常通り `reference_assets` に含める。ただし口は動かさない描写にする（表情のみ、瞑目や俯きなど）。

**Multi-shot（グループカット）での扱い:**
Skill 3 の Step 5.6 で宣言されたグループカット（Group G[N]）の各 Shot は、それぞれのサブカットごとに画像を生成する。各 Shot 側の可視性タグに従って、Shot ごとに話者の画面内/画面外を切り替えよ。

**生成後検算:** 各カット生成後、カット表の「画面内話者」と `reference_assets.characters` が一致しているか確認し、不一致なら修正せよ。

### Step 4: 同一ロケーションの重複を最適化する

同じ `location_id` のenvironmentが複数カットで出現する場合：
- 最初のカットで完全なプロンプトを書く
- 2回目以降は `notes` に「Reuse environment from [最初のカット番号]」と記載する
- ただし光条件や時間帯が変わる場合は新規プロンプトにする

### Step 5: サマリーを出力する

```yaml
# ========================================
# サマリー
# ========================================
summary:
  total_cuts: [数]
  images_to_generate:
    start_frames: [数]
    main_frames: [数]
    environments: [数（重複除外）]
    total: [合計]
  characters_used:
    - name: "[キャラ名]"
      ref: "[リファレンスファイル名]"
      appears_in: ["C01", "C03", ...]
  locations_used:
    - id: "[location_id]"
      name: "[ロケーション名]"
      used_in: ["C01", "C02", ...]
```

## Output Format

- 出力言語: **英語**（プロンプト本体）、**日本語**（notes、サマリーのname）
- 形式: YAML
- 全カットを1つのYAMLファイルにまとめる
- Claudeのコメンタリーは付けない。YAMLのみ出力せよ

## Edge Cases

| 状況 | 対応 |
|------|------|
| 同一キャラが服装変更（外見フェーズ切替） | `<<<character:名前:新phase_id>>>` に切替える。プロンプトテキストでの衣装再記述は不要 |
| インサートショット（物のアップ） | reference_assetsを空に、environmentのsourceをnullに |
| 暗いシーンで顔が見えない | プロンプトのカット固有部分に `rim light on face edges` や `subtle backlight` を追加 |
| プロンプトが長すぎる | タグ参照方式ならテキスト部分は短くなるはず。それでも長い場合はnotesに移動 |
| Skill 2.5で未定義のロケーション | 警告を出し停止。リファレンス画像がないまま進めない |
| 転換点で色調が変わる | start_frameとmain_frameの `light_override` 相当の記述で色温度を変化させる |
| リファレンス画像が未生成 | 「Skill 2.5からリファレンス画像を先に生成してください」と警告して停止 |
| プロンプト内でキャラの容姿や背景の見た目を再記述している | 即座に削除しタグ参照に置き換える。二重記述はリファレンス画像との矛盾を生む |
| (OFF)(V.O.)(FILTER)の話者が reference_assets に混入 | 即座に除去。該当キャラは画像に出さない |
| 画面内話者がゼロ（完全オフ声のみのカット） | reference_assets.characters を空配列に、environment と insert対象物のみ描写 |
| グループカット（Group G[N]）のサブカット | 各サブカットごとに画像生成。Shot A/B/Cごとに可視性タグが異なる場合、それぞれで話者の画面内/画面外を切り替える |
