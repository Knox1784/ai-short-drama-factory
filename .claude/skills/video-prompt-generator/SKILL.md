---
name: video-prompt-generator
description: >
  完全脚本と画像プロンプトYAMLを受け取り、映像生成AI（Kling/Sora/Runway等）用の自然言語プロンプトを
  日本語（確認用）＋英語（ツール入力用）の2言語で出力する。ツール別の構文ガイドに従って最適化する。
  Use this skill whenever the user says '映像プロンプトを作って', '動画生成プロンプト',
  'Klingのプロンプト', 'video prompt', '映像生成用のプロンプト', 'Soraのプロンプト',
  '動画プロンプト', '映像指示書', 'Kling用に変換', '映像生成AIへの入力'.
  Also activate when the user has image prompts/generated images and needs video generation
  prompts for tools like Kling, Sora, or Runway.
  Do NOT use for story ideas (use story-idea-generator), script writing (use abstract-script-writer
  / full-script-writer), character design (use world-designer), or image prompts
  (use image-prompt-generator).
---

## Overview

このSkillは映像生成AIのツール別構文に従い、各カットの映像生成プロンプトを自然言語で出力する。YAMLではなく自然言語。日本語版（チーム確認用）と英語版（ツール入力用）の2言語を同時に出力する。

## References

作業開始前に、指定されたツールに対応するガイドを読み込め：

| ツール | 読み込むreference |
|--------|-----------------|
| Kling | `references/kling-prompt-guide.md` |
| Sora | `references/sora-prompt-guide.md`（将来作成） |
| Runway | `references/runway-prompt-guide.md`（将来作成） |
| Vidu | `references/vidu-prompt-guide.md`（将来作成） |

対応するreferenceが存在しないツールを指定された場合、「このツールのガイドは未作成です。汎用構文で出力しますが精度が下がります」と通知せよ。

## Workflow

### Step 1: 入力を確認する

| 項目 | 必須 | ソース |
|------|------|--------|
| 完全脚本 | 必須 | Skill 3の出力（ト書き、動き、感情指示。セリフは JA/EN 両言語で出力済み） |
| 画像プロンプトYAML | 必須 | Skill 4の出力（start_frame/main_frame/environment） |
| 生成済み静止画のファイル参照 | 必須 | 画像生成AI実行後の実ファイルパス一覧 |
| 使用ツール | 必須 | Kling / Sora / Runway / Vidu |
| **言語ターゲット** | 必須 | **JA（日本語版生成）または EN（英語版生成）のどちらかを指定** |

使用ツール・言語ターゲットが未指定の場合は質問せよ。推測で書かない。

**言語ターゲットの重要性:** 完全脚本には JA/EN 両言語のセリフが含まれるが、映像生成時は**指定された1言語のセリフのみ**を Dialogue direction に引用する。映像には音声が焼き込まれるため、2言語版は**同じカットに対して言語ターゲット別に2回生成**する必要がある。

### Step 2: ツール別referenceを読み込む

指定されたツールのreference（例: `references/kling-prompt-guide.md`）を読み込み、そのツールの構文ルールに従え。

**Klingの場合の構文ルール（referenceから抽出すべき核心）:**
- 基本構文: **Subject + Action + Setting + Camera + Style** の5要素
- 1動画 = 1メインアクション（複数アクション禁止）
- 被写体のカット固有情報（表情・心情・ポーズ）は3〜5個まで。容姿はリファレンス画像で伝達済みのため再記述しない
- 数字を使わない
- 光を必ず指定する
- カメラワークを必ず含める
- アセット参照: `<<<image_1>>>` `<<<image_2>>>` で生成済み画像を指定

### Step 3: 各カットのプロンプトを生成する

全カットに対して以下の構造で出力せよ：

```
## Cut [カット番号] — [シーン概要（日本語）]（[秒数]秒）

**素材スロット:**
- `<<<image_1>>>` → [ファイル名]（キャラ参照）
- `<<<image_2>>>` → [ファイル名]（背景参照）

### 【日本語版】（確認・修正用）

<<<image_1>>>をキャラクター参照として使用。
<<<image_2>>>を背景参照として使用。

<<<character:[名前]:[phase_id]>>>、[心情・表情（被写体）]が、
[動作の描写（動作）]。
[光条件の差分・環境の動的変化のみ（場所）]。
[カメラワークの描写（カメラ）]。
[雰囲気・色調・感情トーンの描写（スタイル）]。

※被写体の容姿・衣装はタグ画像で伝達済みのため再記述しない
※空間の基本構造はタグ画像で伝達済みのため再記述しない

**セリフ指示（セリフありの場合のみ）:**
- 話者: [キャラ名]
- セリフ: 「[セリフ原文]」
- 感情タグ: [感情（例: 静かな諦め / 押し殺した怒り / 不意の優しさ）]
- 声のトーン: [声質指示（例: 低く囁くように / 震えを含んだ声 / 明るく軽い口調）]
- テンポ: [速度指示（例: ゆっくり間を取りながら / 早口で畳みかける / 一拍置いてから）]

### 【英語版】（ツール入力用 — これをコピペ）

Use <<<image_1>>> as the character reference.
Use <<<image_2>>> as the environment reference.

<<<character:[name]:[phase_id]>>>, [emotion/expression only] (Subject)
[Action description] (Action).
[Light condition delta / dynamic environmental changes only] (Setting).
[Camera description] (Camera).
[Style description] (Style).

Note: Do NOT re-describe character appearance or environment — reference images handle that.

**Dialogue direction (if dialogue exists):**
- Speaker: [character name]
- Line: "[dialogue in original language]"
- Emotion tag: [emotion in English (e.g., quiet resignation / suppressed anger / unexpected tenderness)]
- Vocal tone: [voice direction in English (e.g., low whisper / trembling voice / bright casual tone)]
- Tempo: [pacing in English (e.g., slow with pauses / rapid-fire delivery / beat of silence before speaking)]

**構文チェック:**
- Subject [✓/✗]（容姿再記述なし: [✓/✗]、キャラタグ＋カット固有の心情・表情のみ）
- Action [✓/✗]（メインアクション数: [N]）
- Setting [✓/✗]（光指定: [あり/なし]）
- Camera [✓/✗]
- Style [✓/✗]
- 数字不使用 [✓/✗]
- 光指定あり [✓/✗]
- BGM禁止 [✓/✗]（music/soundtrack/scoreの語彙がプロンプト内に存在しないこと）
- セリフ感情タグ [✓/✗/該当なし]（セリフありカットで感情タグ・声のトーン・テンポが全て指定されていること）
- 可視性タグ整合 [✓/✗/該当なし]（OFF/V.O./FILTERの話者が Subject に混入していないこと、(心) で `no lip sync` または `closed mouth` が指定されていること）
- Multi-shot 構造 [✓/✗/該当なし]（グループカットの場合、Shot A/B/C ラベルと連続セリフ配分が正しいこと）
```

各要素のルール：

**Subject:**
- Skill 4で生成した画像を `<<<image_1>>>` で渡しているため、キャラの容姿（顔・体型・髪・衣装）はテキストで再記述しない
- 被写体はキャラクタータグ `<<<character:名前:phase_id>>>` で指定する。識別語（"the young man" 等）も使わない
- タグの後にカット固有の心情・表情・ポーズのみ追加せよ
- 複数キャラ登場カットでは位置関係（例: `facing each other`, `standing behind`）を明記

**Action:**
- 1カット = 1メインアクション厳守
- 複数アクションが必要なカットは分割をしょうまに提案せよ
- 微細な動き（瞬き、呼吸等）は1つまで追加可

**Setting:**
- 背景は `<<<image_2>>>` で渡しているため、空間の基本構造はテキストで再記述しない
- テキストには光条件の差分（リファレンスと異なる場合のみ）と環境の動的変化（風、雨の強弱変化など）のみ記述
- 光の変化がある場合（転換点等）は色温度の変化を明示的に記述

**Camera:**
- 完全脚本の画角指示に従う
- 固定/パン/ティルト/ズーム等を明記
- 被写界深度の指定を含める

**Style:**
- 感情トーン＋ビジュアルスタイルの2要素を含める
- 転換点では色温度の変化を明示（例: cold blue → warm hues）

**Dialogue direction（セリフ指示・セリフありカットのみ）:**
- Skill 3のカット表にセリフがあるカットには、必ずセリフ指示ブロックを出力せよ。セリフなしカットでは省略してよい
- **言語ターゲット（JA/EN）に基づき、指定言語のセリフのみを引用せよ**。もう一方の言語のセリフは出力しない（映像に焼き込む音声は1言語のみのため）
- 感情タグはそのカットの感情アーク上の位置から導出せよ。汎用語（sad, happy等）ではなく、シーンの文脈に即した具体語を使え（例: 「初めて本音が漏れる戸惑い」「相手を試すような冷たさ」）
- 声のトーンはキャラの口癖・話し方（Skill 2.5で定義）と一貫させよ。普段短文で話すキャラが突然饒舌になる場合は、その変化自体をトーン指示に反映せよ
- テンポはカットの秒数制約と連動させよ（ただし継続セリフグループでは複数カットにまたがってよい）
- 日本語版と英語版の感情ニュアンスを一致させよ。日本語の微妙な感情（切なさ、やるせなさ等）は英語で補足説明を加えよ

- **Visibility tag（必須）:** Skill 3のセリフ表記から可視性タグを読み取り、以下のいずれかを明示せよ：
  - **ON**（画面内）: 口の動きを合成する。通常のリップシンク
  - **OFF**（画面外）: 被写体の口を動かすな。Camera行に `speaker remains off-frame`, `no lip sync on [話者名]` を追加。Subject に話者を書かない
  - **V.O.**（ボイスオーバー）: 別空間・別時間の声。`voice-over narration, no visible speaker on screen` を追加。Subject に話者を書かない
  - **FILTER**（機械越し）: 音質加工指示を Audio 側に追記 (`voice processed through phone filter / intercom distortion / radio static` 等)。話者が画面内にいなければ口を動かさない
  - **心**（内心）: 画面内だが口を動かすな。`internal monologue, closed mouth, contemplative expression` を追加

### Mode 2: グループカット（Kling Multi-shot）— 継続セリフ対応

Skill 3 の Step 5.6 で宣言された Group G[N] については、構成する Shot A/B/C を**Kling Multi-shot 構文で1つのプロンプトにまとめる**。個別カット生成は禁止（音声が途切れ、リップシンクがズレるため）。

**グループプロンプトの構造:**

```
## Group G[N] — [グループ概要]（総秒数 [N]秒、Multi-shot生成）

**構成カット:** [Shot A番号], [Shot B番号], [Shot C番号]
**話者:** [名前]
**連続セリフ:** 「[グループ全体のセリフ]」
**感情アーク:** Shot A [感情1] → Shot B [感情2] → Shot C [感情3]
**可視性推移:** Shot A = [ON/OFF/V.O./FILTER/心] / Shot B = [...] / Shot C = [...]

**素材スロット:**
- Shot A start_frame → `<<<image_1>>>` = [ファイル名]
- Shot B start_frame → `<<<image_2>>>` = [ファイル名]
- Shot C start_frame → `<<<image_3>>>` = [ファイル名]

### 【日本語版】

Use <<<image_1>>> / <<<image_2>>> / <<<image_3>>> を各Shotの開始フレームとして使用。

Dialogue spoken across all shots: 「[連続セリフ全体]」

Shot A（[可視性タグ]、[秒数]）:
[Subject / Action / Setting / Camera / Style]
Dialogue on Shot A: "[Shot Aでの発話部分]"

Shot B（[可視性タグ]、[秒数]）:
[Subject / Action / Setting / Camera / Style]
Continuing dialogue on Shot B: "[Shot Bでの発話部分]"
[可視性がOFFなら: speaker remains off-frame, no lip sync on [話者名]]

Shot C（[可視性タグ]、[秒数]）:
[Subject / Action / Setting / Camera / Style]
Concluding dialogue on Shot C: "[Shot Cでの発話部分]"

### 【英語版】（ツール入力用）

[Same structure in English, following kling-prompt-guide.md §10 Multi-shot syntax]

Negative audio: no background music, no soundtrack, no score, no musical instruments
```

**グループプロンプトの構文チェック:**
- Multi-shot 構造 [✓/✗]（Shot A/B/C のラベルが明確に分離されているか）
- 連続セリフの配分 [✓/✗]（各Shotでの発話部分の合計がグループ全体のセリフと一致するか）
- 可視性推移が正確 [✓/✗]（Skill 3のカット表の「画面内話者」と一致するか）
- OFFのShotで話者が Subject に入っていない [✓/✗]
- グループ全体のセリフは冒頭で一度だけ提示 [✓/✗]（各Shotで繰り返さない）

**Audio（オーディオ制限・厳守）:**
- 映像プロンプトに含めてよい音声指示は **セリフ（dialogue/voice）と効果音（SFX）のみ**
- **BGM・楽曲・音楽（music, background music, soundtrack, score）の指示は絶対に禁止**
- BGMは編集段階で別トラックとして後付けする。映像レイヤーに焼き込むと分離不可能になる
- Kling 3.0の `Audio & Style` セクションを使う場合も、音楽系の語彙は一切含めるな
- Negative audio指定として以下を必ず付記せよ: `no background music, no soundtrack, no score, no musical instruments`

### Step 4: 演出ノートを付記する

転換点、冒頭フック、ラストカットなど重要カットには `**演出ノート:**` を追加せよ。

### Step 5: サマリーを出力する

```
# ========================================
# サマリー
# ========================================

| カット# | 秒数 | キャラ | ロケーション | 構文チェック | 特記 |
|---------|------|--------|-------------|-------------|------|
| [番号] | [秒] | [名前] | [場所] | [ALL PASS / 要修正] | [注記] |

**生成する映像の総数:** [数]本
**構文チェック結果:** [ALL PASS数] / [総数] パス
```

構文チェックで失敗した項目がある場合、サマリーの後に修正提案を付けよ。

## Output Format

- 出力言語: **日本語版＋英語版の2言語同時出力**
- 形式: Markdown（自然言語プロンプト。YAMLではない）
- 各カットの構文チェックは省略不可
- Claudeのコメンタリーは付けない

## Edge Cases

| 状況 | 対応 |
|------|------|
| 1カットに複数アクション | カット分割をしょうまに提案 |
| 暗いシーンで被写体不可視 | `rim light` `subtle backlight` をSetting/Styleに追加 |
| 同じ背景が連続 | 前カットのenvironment画像使い回しをnotesに記載 |
| 転換点で色調変化 | Style要素で色温度変化を明示記述 |
| 使用ツールのreferenceが未作成 | 通知の上、Klingの5要素構文を汎用テンプレートとして使用 |
| 日本語と英語の意味ズレ | 構文チェックで5要素の対応を検証 |
| 生成済み画像のファイルパスが不明 | `<<<image_1>>>` のスロット名だけ書き、ファイル名は `[要指定]` とする |
| プロンプトにBGM・音楽系の語彙が混入 | 即座に削除し `no background music, no soundtrack, no score, no musical instruments` をnegative audioとして付記 |
| セリフありカットに感情タグがない | 構文チェックで検出し、感情アークの文脈から適切な感情タグ・声のトーン・テンポを補完 |
| セリフの感情とシーンの雰囲気が矛盾 | 「シーンは静かな余韻だがセリフは怒りのトーン」等の矛盾を検出して警告 |
| 日本語の感情ニュアンスが英語に翻訳できない | 英語版で括弧書きの補足説明を追加（例: `bittersweet longing (setsunasa — a Japanese emotion of poignant, wistful sadness)`） |
| (OFF)(V.O.)(FILTER)話者を Subject に含めてしまった | 即座に Subject から除去し、Camera 行に `speaker remains off-frame, no lip sync on [話者名]` を追加 |
| (心)(INNER) で口を動かす指示が混入 | `no lip sync`, `closed mouth, contemplative expression` を追加 |
| (FILTER) で音質指示を忘れた | Audio direction に `voice processed through [electronic filter / phone-line compression / intercom distortion]` を追記 |
| グループカット（Group G[N]）を個別生成しようとしている | 禁止。必ず Kling Multi-shot で1プロンプトにまとめ直せ |
| グループカット内で Shot B/C のセリフ配分が Shot A と重複している | 連続セリフを Shot 数に分割し、各 Shot で発話部分が重複しないように再配分 |
| グループカット内で可視性タグが Skill 3 のカット表と不一致 | Skill 3 の「画面内話者」を正として修正 |
