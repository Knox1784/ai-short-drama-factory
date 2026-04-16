# Skill 5: video-prompt-generator — 個別設計書

> **Skill名:** `video-prompt-generator`
> **機能:** 各カットの映像生成AI用プロンプトを、ツール別の構文で自然言語出力（日本語＋英語の2言語）
> **構築優先度:** 6th（Skill 4の画像がないと動かない）
> **前工程:** Skill 3 `full-script-writer`、Skill 4 `image-prompt-generator`
> **後工程:** オペレーターが映像生成AIを実行 → エディターが編集

---

## 1. このSkillが解決する問題

映像生成AIは **ツールごとにプロンプトの「文法」が全く違う。** Klingの構文とSoraの構文は別物。このSkillがツール別のreferencesを読んで、各カットの情報を**そのツールに最適化された自然言語プロンプト**に変換する。

また、チーム内の確認用に **日本語版** が必要であり、ツールへの入力用に **英語版** が必要。2言語同時出力する。

---

## 2. 入力

| 項目 | 必須/任意 | 形式 | ソース |
|------|----------|------|--------|
| 完全脚本 | 必須 | テキスト | Skill 3の出力（ト書き、動き、感情指示） |
| 画像プロンプトYAML | 必須 | YAML | Skill 4の出力（start_frame/main_frame/environment情報） |
| 生成済み静止画のファイル参照 | 必須 | ファイルパス一覧 | 画像生成AI実行後の実ファイル |
| 使用ツール | 必須 | 選択式 | Kling / Sora / Runway / Vidu → どのreferenceを読むか決定 |

---

## 3. references/の構造（ツール別分離）

```
video-prompt-generator/
├── SKILL.md
└── references/
    ├── kling-prompt-guide.md      ← Klingの構文ガイド（現在のメインツール）
    ├── sora-prompt-guide.md       ← 将来追加
    ├── runway-prompt-guide.md     ← 将来追加
    └── vidu-prompt-guide.md       ← 将来追加
```

SKILL.mdには「使用ツールが指定されたら、対応する `references/` のガイドを読んで、その構文に従ってプロンプトを生成せよ」と記載。

### Kling構文ガイドの核心（references/kling-prompt-guide.mdに格納）

**基本構文:** Subject（被写体）+ Action（動作）+ Setting（場所）+ Camera（カメラ）+ Style（雰囲気）

**ルール:**
- 1動画＝1メインアクション
- 被写体のカット固有情報（表情・心情・ポーズ）は3〜5個まで。容姿・衣装はリファレンス画像で伝達済みのため再記述しない
- 数字を使わない
- 光を必ず指定する
- カメラワークを必ず含める
- `<<<image_1>>>` `<<<image_2>>>` `<<<video_1>>>` `<<<voice_1>>>` でアセット参照

### オーディオ制限（厳守）

映像プロンプトに含めてよい音声指示は **セリフ（dialogue/voice）と効果音（SFX）のみ。**

**BGM・楽曲・音楽（music, background music, soundtrack, score, melody, musical instruments）の指示は絶対に禁止。**

**理由:** BGMは編集段階で別トラックとして後付けする。映像レイヤーにBGMを焼き込むと音声分離が不可能になり、BGMの差替え・音量調整・ミキシングができなくなる。

**Negative audio（全カットに必ず付記）:**
`no background music, no soundtrack, no score, no musical instruments`

### セリフ感情タグ指示（厳守）

**なぜこれが重要か:**
視聴者がショートドラマに感情移入するかどうかは、セリフの「言い方」で決まる。テキストだけ渡せばAI音声合成は棒読みを返す。感情タグ・声のトーン・テンポの3点セットが揃って初めて、キャラクターが「生きた人間」として喋る。ここを省略した映像は、どれだけ画が美しくても視聴者の心に届かない。

**ルール:**
- セリフがあるカットには **必ず** セリフ指示ブロック（感情タグ＋声のトーン＋テンポ）を出力せよ。省略不可
- セリフなしカットでは省略してよい
- 感情タグには汎用語（sad, happy, angry等）を使うな。そのシーンの文脈に即した具体語を使え
  - ✗ 悲しい → ✓ 初めて本音が漏れる戸惑い
  - ✗ 嬉しい → ✓ 照れを隠そうとして失敗する微笑み
  - ✗ 怒り → ✓ 相手を試すような冷たさ
- 声のトーンはSkill 2.5で定義したキャラの口癖・話し方と一貫させよ
- テンポはカットの秒数制約と連動させよ（3秒カットに長い間は物理的に不可能）
- 日本語の微妙な感情（切なさ、やるせなさ等）は英語版で括弧書きの補足を加えよ

**セリフ指示ブロックの出力構造（日本語版）:**
```
**セリフ指示（言語ターゲット: [JA または EN]）:**
- 話者: [キャラ名（ローマ字、例: Takashi）]
- セリフ: 「[指定言語のセリフのみ引用。JAなら日本語、ENなら英語]」
- 感情タグ: [シーン文脈に即した具体的な感情]
- 声のトーン: [声質・話し方の指示]
- テンポ: [速度・間の指示]
```

**言語ターゲット重要事項:**
完全脚本はJA/EN両言語でセリフを持つが、映像生成時は**指定された1言語のみ**を引用する。同じカットに対してJA版とEN版を別々に生成する（Klingで計2回のコール）。

**セリフ指示ブロックの出力構造（英語版）:**
```
**Dialogue direction:**
- Speaker: [character name]
- Line: "[dialogue in original language]"
- Emotion tag: [context-specific emotion in English]
- Vocal tone: [voice quality direction]
- Tempo: [pacing direction]
```

---

## 4. 出力

### 各カットごとに日本語版＋英語版を出力

```markdown
# ========================================
# 映像生成プロンプト一覧
# 作品: 雨の日のWi-Fi
# 使用ツール: Kling
# 総カット数: 16
# ========================================

---

## Cut C01 — タカシがモニターを見つめる（3秒）

**素材スロット:**
- `<<<image_1>>>` → cut01_start_takashi.png（キャラ参照）
- `<<<image_2>>>` → cut01_env_room.png（背景参照）

### 【日本語版】（確認・修正用）

<<<image_1>>>をキャラクター参照として使用。
<<<image_2>>>を背景参照として使用。

<<<character:タカシ:phase_01_isolated>>>、無表情（被写体）が、画面を見つめている。
わずかに瞬きする（動作）。
（場所は参照画像に準拠。差分なし）。
カメラ固定、顔のクロースアップ、浅い被写界深度で
背景がぼける（カメラ）。
シネマティック実写ドラマ、閉塞感、孤独な静寂、
冷たいブルートーン（スタイル）。

※キャラの容姿・衣装はリファレンス画像で伝達済み。再記述しない
※空間の基本構造はリファレンス画像で伝達済み。再記述しない

### 【英語版】（Kling入力用 — これをコピペ）

Use <<<image_1>>> as the character reference.
Use <<<image_2>>> as the environment reference.

<<<character:Takashi:phase_01_isolated>>>, blank expression (Subject)
stares at monitor screen, blinking slightly (Action).
(Setting per reference image. No delta.) (Setting).
Static camera, close-up on face, shallow depth of field
blurring background (Camera).
Cinematic live-action drama, claustrophobic atmosphere,
lonely silence, cold blue tone (Style).

Note: Do NOT re-describe character appearance or environment — reference images handle that.

**構文チェック:**
- Subject ✓（容姿再記述なし: ✓、キャラタグ＋カット固有の心情のみ）
- Action ✓（1メインアクション: 見つめる＋瞬き）
- Setting ✓（リファレンス通り、差分なし）
- Camera ✓（固定、CU、被写界深度）
- Style ✓（感情トーン＋ビジュアルスタイル）
- 数字不使用 ✓
- 光指定あり ✓
- BGM禁止 ✓
- セリフ感情タグ: 該当なし

---

## Cut C05 — ユイが廊下に立つ（4秒）

**素材スロット:**
- `<<<image_1>>>` → cut05_start_yui.png（キャラ参照）
- `<<<image_2>>>` → cut05_env_hallway.png（背景参照）

### 【日本語版】（確認・修正用）

<<<image_1>>>をキャラクター参照として使用。
<<<image_2>>>を背景参照として使用。

<<<character:ユイ:phase_01_arrival>>>、笑顔（被写体）が、
ドアの前に立ち、チャイムを押してから一歩踏み出す（動作）。
（場所は参照画像に準拠。差分なし）。
カメラはミドルショットで固定、踏み出すとわずかに
フォローする（カメラ）。
シネマティック、日常的だが新鮮な空気感、
明暗の対比、暖かみのある自然光（スタイル）。

※キャラの容姿・衣装はリファレンス画像で伝達済み。再記述しない
※空間の基本構造はリファレンス画像で伝達済み。再記述しない

### 【英語版】（Kling入力用 — これをコピペ）

Use <<<image_1>>> as the character reference.
Use <<<image_2>>> as the environment reference.

<<<character:Yui:phase_01_arrival>>>, bright smile (Subject)
stands at apartment door, presses doorbell, then steps forward (Action).
(Setting per reference image. No delta.) (Setting).
Medium shot, static camera with slight follow as she
steps forward (Camera).
Cinematic, everyday yet fresh atmosphere, contrast between
light and dark, warm natural light (Style).

Note: Do NOT re-describe character appearance or environment — reference images handle that.

**構文チェック:**
- Subject ✓（容姿再記述なし: ✓、キャラタグ＋笑顔のみ）
- Action ✓（1メインアクション: 立つ→チャイム→踏み出す）
- Setting ✓（リファレンス通り、差分なし）
- Camera ✓（MS固定＋わずかフォロー）
- Style ✓（明暗対比を明示）
- 数字不使用 ✓
- 光指定あり ✓
- BGM禁止 ✓
- セリフ感情タグ: 該当なし

---

## Cut C10 — ユイ「Wi-Fiがなくても繋がれるんですよ」（転換点・5秒）

**素材スロット:**
- `<<<image_1>>>` → cut10_start_yui_talking.png
- `<<<image_2>>>` → cut10_env_room.png

### 【日本語版】（確認・修正用）

<<<image_1>>>をキャラクター参照として使用。
<<<image_2>>>を背景参照として使用。

<<<character:ユイ:phase_01_arrival>>>、ルーターの横にしゃがみ、穏やかな微笑み
（被写体）が、振り返ってタカシの方を見ながら
自然な表情で話しかける（動作）。
モニター光に加え廊下からの自然光が混ざり、
先ほどより少し明るくなっている（場所 — リファレンスからの光差分）。
カメラはユイの横顔からゆっくりパンしてタカシの
リアクションを捉える（カメラ）。シネマティック、
静かだが温かい空気に変化する瞬間、ブルートーンに
わずかな暖色が混じり始める（スタイル）。

**セリフ指示:**
- 話者: ユイ
- セリフ（言語ターゲット=JA）: 「Wi-Fiがなくても繋がれるんですよ」
- 感情タグ: 何気ない一言に無自覚な真実が宿る瞬間。ユイ自身はそこまで深い意味で言っていない
- 声のトーン: 明るく軽い口調、作業しながらの自然な会話のトーン。説教臭さゼロ
- テンポ: 普通の会話速度。「繋がれるんですよ」の最後だけわずかに柔らかくなる

**同じカットの英語版（言語ターゲット=EN）:**
- Speaker: Yui
- Line (target=EN): "Even without Wi-Fi, people can still connect"
- Emotion tag: an offhand remark where unintended truth slips through — Yui herself isn't aware of the depth
- Vocal tone: bright and light, natural conversational tone while working. Zero preachiness
- Tempo: normal conversation speed; the end "...can still connect" softens slightly

### 【英語版】（Kling入力用 — これをコピペ）

Use <<<image_1>>> as the character reference.
Use <<<image_2>>> as the environment reference.

<<<character:Yui:phase_01_arrival>>>, crouching next to router, gentle smile (Subject)
turns back toward <<<character:Takashi:phase_01_isolated>>> and speaks with a natural
expression (Action).
Monitor light now mixed with natural light leaking from hallway,
slightly brighter than before (Setting — light delta from reference).
Camera slowly pans from Yui's profile to capture Takashi's
reaction (Camera). Cinematic, a quiet moment shifting to warmth,
blue tone beginning to mix with faint warm hues, turning point
atmosphere (Style).

**Dialogue direction:**
- Speaker: Yui
- Line: 「Wi-Fiがなくても繋がれるんですよ」
- Emotion tag: an offhand remark carrying unintentional truth — she doesn't realize how deep it lands
- Vocal tone: bright, casual, talking-while-working naturalness. Zero preachiness
- Tempo: normal conversational pace; only the final phrase softens slightly

**構文チェック:**
- Subject ✓（容姿再記述なし: ✓、キャラタグ＋表情のみ）
- Action ✓（1メインアクション: 振り返って話しかける）
- Setting ✓（光の差分のみ記述 = 感情の変化を視覚化）
- Camera ✓（スローパンでリアクション捕捉）
- Style ✓（色温度の変化 = 転換点の視覚表現）
- 数字不使用 ✓
- 光指定あり ✓（ブルー→暖色の混合）
- BGM禁止 ✓
- セリフ感情タグ ✓（感情タグ・声のトーン・テンポ全て指定済み）

**演出ノート:** ★物語の転換点。ここでブルートーンに暖色が混じり始める色彩変化が重要。セリフは棒読み厳禁 — ユイの「無自覚な真実」のトーンが物語を動かす。
```

---

## 5. 出力末尾のサマリー

```markdown
# ========================================
# サマリー
# ========================================

| カット# | 秒数 | キャラ | ロケーション | 構文チェック | 特記 |
|---------|------|--------|-------------|-------------|------|
| C01 | 3秒 | タカシ | 部屋 | ALL PASS | 冒頭フック |
| C02 | 3秒 | — | 部屋(画面) | ALL PASS | インサート |
| C05 | 4秒 | ユイ | 廊下 | ALL PASS | ユイ初登場 |
| C10 | 5秒 | ユイ+タカシ | 部屋 | ALL PASS | ★転換点 |
| ... | ... | ... | ... | ... | ... |

**生成する映像の総数:** 16本
**推定映像生成コスト:** ツールの料金体系による
```

---

## 6. 人間の判断ポイント

| 判断内容 | 判断基準 | タイミング |
|---------|---------|-----------|
| 日本語版で意図確認 | 「この動きのイメージで合っているか」 | プロンプト確認時 |
| 英語版の精度 | 「日本語の意図が英語で正確に伝わっているか」 | プロンプト確認時 |
| 構文チェック結果 | Subject/Action/Setting/Camera/Styleが全て含まれているか | 自動チェック確認 |
| 生成映像のクオリティ | 「映像として成立しているか」 | 映像生成後 |
| カット間の繋がり | 「前のカットから自然に繋がるか」 | 映像生成後 |
| リテイク指示 | 「もっとゆっくりパン」「表情をもっと柔らかく」 | 映像生成後 |

---

## 7. references/に格納すべき資料

| ファイル名 | 内容 | 行数目安 | ステータス |
|-----------|------|---------|-----------|
| `kling-prompt-guide.md` | Klingのプロンプト構文（Subject+Action+Setting+Camera+Style）、良い例/悪い例、上級テクニック、よくある失敗、アセット参照構文 | 150-250行 | ★しょうまが提供済みの情報を格納 |
| `sora-prompt-guide.md` | Soraの構文ガイド | — | 将来作成 |
| `runway-prompt-guide.md` | Runwayの構文ガイド | — | 将来作成 |
| `vidu-prompt-guide.md` | Viduの構文ガイド | — | 将来作成 |

---

## 8. Edge Cases

| ケース | 対応方針 |
|--------|---------|
| 1カットに複数アクションが必要 | Klingルール「1動画＝1メインアクション」に従い、カットを分割提案 |
| 暗いシーンで被写体が見えない | Kling構文のlighting指定で「rim light」や「subtle backlight」を追加 |
| 同じ背景が連続する | 前カットと同じenvironment画像を使い回す旨をnotesに記載 |
| 転換点で色調が変わる | Camera/Styleセクションで色温度の変化を明示的に記述 |
| 使用ツールのreferenceが未作成 | 「このツールのガイドはまだ未作成です。汎用構文で出力しますが精度が下がる可能性があります」と警告 |
| 日本語と英語の意味がズレる | 各カットに構文チェックを入れ、5要素の対応を検証 |
| プロンプトにBGM・音楽系の語彙が混入 | 即座に削除し `no background music, no soundtrack, no score, no musical instruments` をnegative audioとして付記 |
| セリフありカットに感情タグがない | 構文チェックで検出。感情アーク上の位置から適切な感情タグ・声のトーン・テンポを補完せよ |
| セリフの感情タグとシーンの雰囲気が矛盾 | 「シーンは静かな余韻だがセリフは怒りのトーン」等の矛盾を検出して警告 |
| 日本語の感情ニュアンスが英語に翻訳しきれない | 英語版で括弧書きの補足を追加（例: `bittersweet longing (setsunasa)`） |
| 話者の可視性タグ（OFF/V.O./FILTER/心） | Dialogue directionに必須記載。OFF/V.O./FILTERではSubjectに話者を書かず、Camera行に `speaker remains off-frame, no lip sync on [話者名]` を追加。(心)では `closed mouth, internal monologue` を追加 |
| グループカット（Group G[N]、継続セリフ） | 個別生成禁止。Kling Multi-shotで1プロンプトにまとめ、Shot A/B/C でセリフを配分。連続セリフは冒頭で1回だけ宣言し、各Shotでは配分部分のみ記述 |
| グループカット内で可視性タグがSkill 3のカット表と不一致 | Skill 3の「画面内話者」を正として修正 |
| (FILTER)話者の音質指示忘れ | Audio directionに `voice processed through [phone filter / intercom distortion / radio static]` を追記 |
