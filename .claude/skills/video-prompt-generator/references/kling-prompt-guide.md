# Kling プロンプト構文ガイド

> このガイドはSkill 5（video-prompt-generator）がKling用プロンプトを生成する際の構文仕様書である。

---

## 1. 基本構文（毎回ここから始める）

すべての良いKlingプロンプトは同じ基本構造を持つ。

**基本フォーマット:**

**Subject（被写体）+ Action（動作）+ Setting（場所）+ Camera（カメラ）+ Style（雰囲気）**

悪い例:
「庭にいる猫」

良い例:
「ふわふわしたオレンジ色の猫（被写体）が、石畳の小道をゆっくり歩く（動作）。桜が咲く日差しのある日本庭園の中（場所）。カメラは猫の動きに合わせて右へパン（カメラ）。シネマティックで穏やかな雰囲気（スタイル）。」

違いは明確。後者は「何を・どう・どこで・どう撮って・どんな気分か」をすべて伝えている。

---

## 2. Subject（被写体）— 誰／何が主役か

### Text-to-Video（リファレンス画像なし）の場合

「人」では不十分。イメージが浮かぶ情報を与える。

- 弱い例: 「男」
- 強い例: 「使い古したグレーのコートを着た中年の探偵」

**ルール:**
- 重要な特徴は **3〜5個まで**
- 盛りすぎると逆効果
- 心情・表情も被写体の一部として書く

プロンプト例:
```
A young Japanese woman with short brown hair, navy work uniform
with orange safety vest, holding a tool bag, cheerful expression
```

### Image-to-Video（我々のパイプライン）の場合

リファレンス画像を `<<<image_1>>>` で渡し、被写体はキャラクタータグ `<<<character:名前:phase_id>>>` で指定する。**キャラの容姿（顔・体型・髪・衣装）も識別語（"the young man" 等）もテキストで書かない。**

テキストには以下のみ書く：
- **キャラクタータグ**（例: `<<<character:しょうま:phase_01_isolated>>>`）
- **そのカット固有の心情・表情・ポーズ**（3〜5個まで）

プロンプト例:
```
<<<image_1>>> as the character reference.
<<<character:しょうま:phase_01_isolated>>>, blank expression with slight frown, slouching forward
```

容姿の再記述も識別語による言い換えも禁止。テキスト記述とリファレンス画像が微妙にズレると、AIが混乱して中間的な出力を返す。

---

## 3. Action（動作）— 何が起きているか

ここが一番失敗しやすい。

- 曖昧すぎる ✗ — 「女性が動く」
- 複雑すぎる ✗ — 「ジャンプして3回回って着地してバク転して手を振る」
- ちょうどいい ✓ — 「赤いドレスの女性が一度だけ回転し、ドレスが広がり、カメラに微笑む」

**1動画 = 1メインアクションが基本。**

微細な動き（瞬き、呼吸、髪の揺れ等）は1つまで追加してよい。

プロンプト例:
```
stares blankly at a monitor screen, blinking slightly
```
```
turns back toward a person and speaks with a gentle, natural expression, soft smile
```

---

## 4. Setting（場所）— どこで起きるか

背景は感情と奥行きを決める。

- 基本: 「森」
- 良い: 「朝霧の立つ松林」
- 最良: 「朝霧の中の高い松林、枝の間から差し込む柔らかな金色の光、苔に覆われた地面」

**含めると強い要素:**
- 時間帯（夜明け / 昼 / 夕暮れ / 夜）
- 天候・空気感
- 背景の具体物
- 光の質（柔らかい / 強い / ドラマチック）

プロンプト例:
```
Small studio apartment with drawn curtains, only cold blue
monitor light illuminating his face, plastic bottles and empty
cup noodle containers scattered on desk
```

---

## 5. Camera（カメラ）— どう撮るか

**よく効くカメラ指示:**
- トラッキング: 「被写体に並走」
- パン: 「左から右へパン」
- ズーム: 「ゆっくりズームイン」
- オービット: 「被写体の周囲を回る」
- 固定: 「カメラ固定」
- プルバック: 「引いて全体を見せる」

**アングル指定:**
- ローアングル — 強さ・威圧感
- ハイアングル — 弱さ・脆さ
- アイレベル — 自然・等身大
- 俯瞰 — 鳥瞰・客観

**シネマティック用語（汎用語より具体用語を使え）:**
- `dolly push`（ドリー前進）
- `whip-pan`（高速パン）
- `shoulder-cam drift`（肩カメラの揺れ）
- `crash zoom`（急速ズーム）
- `snap focus`（ピント急変）

「moves」「goes」のような汎用語はKlingに何も伝えない。具体的な映画用語を使え。

プロンプト例:
```
Static camera, close-up on face, shallow depth of field blurring background
```
```
Camera slowly pans from her profile to capture his reaction
```
```
Low angle, tilting up from feet to face, heroic framing
```

---

## 6. Style（雰囲気）— どんな感情・見た目か

**感情トーン語彙:**
シネマティック / ドラマチック / 静謐 / 緊張感 / 夢幻的 / 郷愁 / 孤独感 / 温かさ

**ビジュアルスタイル語彙:**
フォトリアル / アニメ調 / 絵画風 / ヴィンテージ / ミニマル / 高コントラスト

プロンプト例:
```
Cinematic live-action drama, claustrophobic atmosphere, lonely silence, cold blue tone
```
```
Cinematic, a quiet moment shifting to warmth, blue tone beginning to mix with faint warm hues
```

---

## 7. アセット参照構文

生成済みの画像・動画・音声をプロンプト内で参照する構文:

| 構文 | 用途 |
|------|------|
| `<<<image_1>>>` | 静止画参照（キャラ参照画像など） |
| `<<<image_2>>>` | 静止画参照（背景参照画像など） |
| `<<<video_1>>>` | 動画スタイル参照（動きのスタイルを真似る） |
| `<<<voice_1>>>` | 音声参照 |
| `<<<element_1>>>` | キャラクター要素参照 |

**使い方:**
プロンプト冒頭でアセットの役割を宣言してから本文に入る。

```
Use <<<image_1>>> as the character reference.
Use <<<image_2>>> as the environment reference.

<<<character:しょうま:phase_01_isolated>>>, blank expression with slight frown (Subject)
stares blankly at a monitor, blinking slowly (Action)
<<<location:shouma_apartment>>> Cold blue monitor light only, plastic bottles on desk (Setting)
Static camera, close-up, shallow depth of field (Camera)
Cinematic, claustrophobic atmosphere, cold blue tone (Style)
```

**注意:** キャラは `<<<character:名前:phase_id>>>` タグ、空間は `<<<location:location_id>>>` タグで指定する。Subjectに容姿を書かない、Settingに空間の基本構造を書かない。テキストにはカット固有の差分情報のみ。

複合参照の例:
```
<<<element_1>>> walks slowly through the dark hallway,
following the motion style of <<<video_1>>>.
He stops, looks back in fear, and speaks with <<<voice_1>>>
```

---

## 8. 上級テクニック

### ライティングで感情を作る
- 横からの強い光 = ドラマ・対立
- 朝の柔らかい光 = 温かさ・希望
- ネオン反射 = 都会感・孤独
- 逆光（rim light）= シルエット・神秘
- モニター光のみ = 閉塞感・デジタル孤独

### 動きのスピードで感情操作
- ゆっくり = 静・思索・悲しみ
- 速い = 興奮・焦り
- 意図的に遅い（スローモーション）= 緊張・時間の引き伸ばし

### 具体ディテールの力
- 抽象 → 平凡な映像
- 具体 → 記憶に残る映像

### 色温度の変化で転換点を表現する
物語の転換点では、StyleとSettingの色温度を意図的に変化させる。
例: `cold blue tone` → `blue tone beginning to mix with faint warm hues`

### 強調構文
重要要素に `(++)` を付けて強調できる。
例: `soft golden light (++) illuminating her face`

### 要素数カウント
プロンプト提出前に名詞を数える。多すぎると処理オーバーロードになる。1プロンプトあたり名詞は10個以内を目安にする。

---

## 9. Text-to-Video vs Image-to-Video の違い

**Text-to-Video（テキストから動画生成）:**
- 視覚情報がゼロの状態からAIが全てを構築する
- プロンプトに完全なシーン記述が必要
- Subject + Action + Setting + Camera + Style の5要素を全て書く

**Image-to-Video（画像から動画生成）:**
- 既に画像があるのでビジュアル情報は渡っている
- **画像の中身を再記述しない。動きの指示のみ書く**
- 例: 「彼女がゆっくり振り返り、微笑む。カメラはゆっくりズームイン」

**我々のパイプラインでは:**
Skill 4で生成した `start_frame` / `main_frame` 画像を `<<<image_1>>>` で渡すため、Image-to-Video モードになる。ただし、構文チェックの一貫性のため、5要素構文は維持する。画像参照で渡している情報と、テキストで補足する情報を区別せよ。

---

## 10. Kling 3.0 の新機能

- **15秒動画生成** — 従来より長尺の生成に対応
- **マルチショット** — 最大6カメラアングルのシーケンス生成
- **ネイティブ音声・ダイアログ** — プロンプト内で音声指示可能
- **カスタム効果音** — 効果音の指定が可能に
- **キャラクター一貫性の強化** — 同一キャラの複数カット間のブレが軽減
- **First/Last frame control** — 最初と最後のフレームを静止画で指定可能

### マルチショットプロンプト構文

Kling 3.0では複数ショットをシーケンスとして記述できる。各ショットを明確にラベルし、1段落に圧縮せずショットごとに分けて書く。

```
Shot 1: Close-up on a young man's face, blue monitor light, static camera.
He stares at the screen with a blank expression, then frowns slightly.

Shot 2: Insert shot of laptop screen. Wi-Fi icon disconnects, red X appears.
Camera fixed on screen, slight zoom in.

Shot 3: Medium shot, the man picks up his phone. Camera follows the phone
to his ear. Frustrated expression, cold blue tone.
```

各ショットに含めるべき情報: フレーミング（画角）、被写体、動き

### グループカット（継続セリフ）での Multi-shot 使用（必須）

Skill 3 のカット表で「グループ帰属: Group G[N]」と宣言されたカット群は、個別生成せず **必ず Multi-shot で1回の生成にまとめる**。

**理由:**
- 個別生成すると各クリップ間で音声が途切れ、継続セリフが不自然になる
- 話者のリップシンクが個別生成では一致しない
- Kling Multi-shot は1生成内でキャラクター一貫性・音声連続性を保てる

**書き方:**

1. **グループ全体の連続セリフを冒頭に一度だけ明示:**
   `Dialogue spoken across all shots: "[セリフ全体]"`

2. **Shot 1 / Shot 2 / Shot 3 形式で各ショットを分けて記述**

3. **各 Shot でのセリフ配分を指定:**
   - Shot 1: `first portion of dialogue: "[Shot 1での発話部分]"`
   - Shot 2: `continuing dialogue: "[Shot 2での発話部分]"`
   - Shot 3: `concluding dialogue: "[Shot 3での発話部分]"`

4. **可視性が OFF になるショットには以下を明記:**
   - `speaker remains off-frame, no lip sync on [話者名]`
   - Subject に話者を書かない

5. **リップシンクの一貫性:**
   - ON の Shot では `lip sync aligned with dialogue` を明記
   - OFF / V.O. / FILTER / 心 の Shot では `no lip sync on [話者名]` を明記

**完全な例:**

```
Use <<<image_1>>> as Shot 1 starting frame.
Use <<<image_2>>> as Shot 2 starting frame.
Use <<<image_3>>> as Shot 3 starting frame.

Dialogue spoken across all shots: "お前は昔から私の言うことを聞かなかった。だから今日、私は決めたの"

Shot 1: Close-up on the mother's face, warm afternoon light through window,
static camera. She speaks with a measured controlled tone.
First portion of dialogue: "お前は昔から"
Lip sync aligned with dialogue.

Shot 2: Close-up on the listener's face showing quiet shock, soft bokeh of the
mother blurred behind. Mother remains off-frame.
Continuing dialogue: "私の言うことを聞かなかった"
Speaker remains off-frame, no lip sync on the listener.

Shot 3: Close-up back on the mother's face, her expression hardening into resolve,
camera slowly pushing in.
Concluding dialogue: "だから今日、私は決めたの"
Lip sync aligned with dialogue.

Negative audio: no background music, no soundtrack, no score, no musical instruments
```

**よくある失敗:**
- グループ全体のセリフを各 Shot で繰り返して書いてしまう → 冒頭で一度だけ宣言し、各 Shot では配分部分のみ書く
- OFF の Shot で話者を Subject に書いてしまう → 書かない。代わりに「聞いている側」または「声の出所」を Subject に
- 可視性タグの推移が Skill 3 のカット表と一致しない → Skill 3 の「画面内話者」を正として修正する

**言語ターゲットの扱い（バイリンガル対応）:**
完全脚本には JA/EN 両言語のセリフが含まれるが、Klingプロンプトは**言語ターゲット（JA または EN）ごとに1回ずつ別プロンプトを出力**する。同じグループカットでも2言語版は同一Klingコールでまとめられない（音声が焼き込まれるため）。

- JAバージョン: `Dialogue spoken across all shots: "[JA連続セリフ]"`、各Shotには JA 配分のみ
- ENバージョン: `Dialogue spoken across all shots: "[EN連続セリフ]"`、各Shotには EN 配分のみ
- 映像（Subject/Camera/Setting）は両言語版で共通
- 結果: 1グループカットにつき、Kling生成は JA 1回 + EN 1回 = 計2回

### Kling 3.0 推奨プロンプト順序

Scene → Characters → Action → Camera → Audio & Style

これは基本構文（Subject + Action + Setting + Camera + Style）の発展形。Kling 3.0ではシーン全体の記述を先に置き、キャラを次に、動きを3番目に書くとより良い結果が得られる。

### Audio制限（厳守）

Kling 3.0の `Audio & Style` セクションは音声指示が可能だが、**我々のパイプラインでは以下を厳守する：**

**許可する音声指示:**
- セリフ（dialogue / voice / speaking）
- 効果音（SFX / sound effect — ドアの音、足音、雨音、剣の衝突音など）

**絶対に禁止する音声指示:**
- BGM / background music / soundtrack / score / melody / musical instruments / orchestral / piano / guitar 等の音楽系語彙すべて

**理由:** BGMは編集段階で別トラックとして後付けする。映像レイヤーにBGMを焼き込むと音声分離が不可能になり、BGMの差替え・音量調整・ミキシングができなくなる。

**Negative audio（全カットに必ず付記せよ）:**
```
no background music, no soundtrack, no score, no musical instruments
```

---

## 11. よくある失敗

1. **曖昧すぎる** — 「人が歩く」→ どんな人が、どこを、どう歩くか書け
2. **動作を詰め込みすぎ** — 1動画1アクション。複数動作はカットを分割せよ
3. **光を指定しない** — 光がないと平坦な映像になる。必ず光源と質を書け
4. **カメラを無視** — カメラワーク指定なし=AIに丸投げ。意図通りにならない
5. **数字を使う** — 「3歩歩く」「2回回る」はNG。AIは数を正確に処理できない
6. **汎用語を使う** — 「moves」「goes」ではなく `dolly push` `whip-pan` 等の具体用語
7. **Image-to-Videoで画像を再記述** — 画像を渡しているのにテキストで同じ見た目を書くと混乱する
8. **BGMをプロンプトに含める** — 映像レイヤーにBGMを焼き込むと後から分離不可能。音声指示はセリフと効果音のみ。必ず `no background music, no soundtrack, no score, no musical instruments` をnegative audioとして付記せよ
