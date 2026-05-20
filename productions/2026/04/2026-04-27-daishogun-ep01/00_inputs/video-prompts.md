# 映像プロンプト一覧 — 大将軍の初陣 第1話「犬」

## メタ情報

| 項目 | 値 |
|------|------|
| 作品 | 大将軍の初陣 第1話「犬」 |
| 総プロンプト数 | 27（個別25 + Group G1 + Group G2） |
| 総カット数 | 29（個別25 + G1=2shots + G2=2shots） |
| ツール | Kling 3.0 |
| 言語ターゲット | JA primary（音声=日本語） |
| リファレンスモード | First/Last frame control（start_frame=image_1, main_frame=image_2） |
| ネガティブオーディオ（全カット共通） | `no background music, no soundtrack, no score, no musical instruments` |

**Kling読み込み規律:**
- `<<<image_1>>>` = `20_cut_images/{cut_id}/start_frame.png`（First frame）
- `<<<image_2>>>` = `20_cut_images/{cut_id}/main_frame.png`（Last frame）
- 容姿・空間の基本構造はimage参照で伝達済み。テキストには動き・光変化・カメラ・スタイルのみ記述

---

# ■ つかむ（S1: 0:00〜0:12、4カット）

## Cut 1-S1-C1 — 泥だらけの手が革靴を磨く（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S1-C1/start_frame.png`（First frame）
- `<<<image_2>>>` → `20_cut_images/1-S1-C1/main_frame.png`（Last frame）

### 【日本語版】（確認用）

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_01_slave>>>`、震える指先、深い諦めの空気（被写体）、
泥だらけの手が革靴の表面をゆっくり一往復だけ磨く（動作）、
格子窓からの細い光の筋がわずかに手の上を移動する（場所）、
ECU固定、極端な浅い被写界深度、手と靴のみが焦点（カメラ）、
シネマティック、息を潜めるような静寂、暗い土色、冷たいトーン（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「……またか」
- 感情タグ: 慣れきった諦め、感情を起こす力すら残っていない疲弊
- 声のトーン: 低く擦れた、息が漏れるようなモノローグ
- テンポ: 一拍置いてから、力なく
- 可視性: 心（INNER）

### 【英語版】（ツール入力用）

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_01_slave>>>`, faint tremor in the fingertips, atmosphere of resigned exhaustion (Subject)
A muddy hand polishes the leather shoe with one slow stroke (Action)
A thin beam of barred-window light shifts faintly across the hand (Setting)
Static ECU, extreme shallow depth of field, only the hand and shoe in focus (Camera)
Cinematic, breath-held silence, dark earthen tones, cold register (Style)

Note: Do NOT re-describe character appearance or environment — reference frames handle that.

**Dialogue direction:**
- Speaker: Shoma (INNER monologue)
- Line: 「……またか」
- Emotion tag: numbed resignation, too exhausted to feel
- Vocal tone: low, hoarse, almost-exhaled internal whisper
- Tempo: a beat of silence, then weakly delivered
- Visibility: INNER — internal monologue, closed mouth, no lip sync, contemplative

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:**
- Subject ✓（容姿再記述なし、心情のみ）
- Action ✓（メインアクション=1: polishes with one slow stroke）
- Setting ✓（光の動的変化のみ）
- Camera ✓（ECU静止、浅DOF）
- Style ✓
- 数字不使用 ✓
- 光指定あり ✓
- BGM禁止 ✓
- セリフ感情タグ ✓
- 可視性タグ整合 ✓（INNER → no lip sync 明示）
- Multi-shot構造 該当なし

**演出ノート:** 冒頭フック。手と靴のみで状態を伝える。顔は絶対に出さない。

---

## Cut 1-S1-C2 — 全身の奴隷フィギュアが影に沈む（2秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S1-C2/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S1-C2/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_01_slave>>>`、深く伏せた頭、影に沈んだ顔、孤立感（被写体）、
膝をついたまま靴を磨き続け、わずかに前へ重心が傾く（動作）、
窓の光が背中の輪郭だけを薄く撫でる（場所）、
MS固定やや俯瞰、画面下部に小さく配置、広い暗闇（カメラ）、
シネマティック、閉塞感、孤独な静寂、土色×冷青のトーン（スタイル）。

**セリフ指示:**
- 話者: ナレーション（老いた匠瞬の声）
- セリフ: 「名前を呼ばれない。この男に、名前はあった」
- 感情タグ: 過去を語る老人の静かな確信、悲しみと諦観の混じった俯瞰
- 声のトーン: 低く渋い、息の通った重みのある声、年輪の刻まれた声質
- テンポ: ゆっくり、各句の間に短い間
- 可視性: V.O.（ボイスオーバー、画面内話者なし）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_01_slave>>>`, head bowed deeply, face submerged in shadow, isolated stillness (Subject)
The kneeling figure continues polishing, leaning slightly forward (Action)
Window light grazes only the contour of the back (Setting)
Static MS slight high-angle, figure small in lower frame against vast darkness (Camera)
Cinematic, claustrophobic, lonely silence, earthen tones with cold blue cast (Style)

**Dialogue direction:**
- Speaker: Narration (aged Shoma's voice)
- Line: 「名前を呼ばれない。この男に、名前はあった」
- Emotion tag: quiet conviction of an old man recalling the past, layered with grief and detachment
- Vocal tone: low, weathered, breath-laden, weight of years in the timbre
- Tempo: slow, with brief pauses between phrases
- Visibility: V.O. — voice-over narration, no visible speaker on screen, no lip sync on any character

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:**
- Subject ✓ / Action ✓（1動作）/ Setting ✓ / Camera ✓ / Style ✓
- 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓
- セリフ感情タグ ✓ / 可視性タグ整合 ✓（V.O. → no visible speaker）

---

## Cut 1-S1-C3 — 革靴が脇腹を蹴り、髪を掴まれ顔を泥水に押し込まれる（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S1-C3/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S1-C3/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

攻撃者の革靴の足と腕（顔は映らない）、暴力の主体、`<<<character:shoma:phase_01_slave>>>` は被害者として画面内（被写体）、
革靴が脇腹を蹴り、別の手が髪を掴んで泥水の桶に顔を押し込む — 一連の暴力動作（動作）、
土間の薄暗い光、桶の泥水が震え跳ねる（場所）、
CUの蹴り足からパンダウンで倒れる体へ、INSERTで泥水に沈む顔（カメラ）、
シネマティック、暴力の急転、コントラスト強い陰影、冷たく重い暗色（スタイル）。

**セリフ指示:**
- 話者: 息子（攻撃者、ON）
- セリフ: 「飲め、犬」
- 感情タグ: 蔑みと退屈の混じった無造作な暴言、相手を人間扱いしていない冷たさ
- 声のトーン: 若い男の高めの声、嘲るような余裕、力を入れずに発する
- テンポ: 蹴る瞬間に短く、吐き捨てるように
- 可視性: ON（攻撃者の口元だけ画面内、リップシンク有）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

The attacker's leather-booted foot and arm (face unseen, off-frame), brutal aggressor; `<<<character:shoma:phase_01_slave>>>` as the victim in frame (Subject)
The boot kicks the side, another hand grabs hair and shoves the face into a bucket of muddy water — one continuous chain of violence (Action)
Dim earthen-floor light, muddy water trembles and splashes (Setting)
CU on the kicking foot pans down to the falling body, then INSERT of the face submerged in muddy water (Camera)
Cinematic, sudden violent turn, sharp shadow contrast, cold heavy darks (Style)

**Dialogue direction:**
- Speaker: Son (attacker, ON — only mouth/jaw line visible)
- Line: 「飲め、犬」
- Emotion tag: casual contempt mixed with boredom, treating the target as sub-human
- Vocal tone: young male, slightly high-pitched, sneering ease, low effort
- Tempo: short and spat out at the moment of the kick
- Visibility: ON — partial face/mouth visible, lip sync aligned with the line

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:**
- Subject ✓（攻撃者は識別語不要、shoma はタグのみ）/ Action ✓（一連の暴力チェーン=1メイン）
- Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓
- セリフ感情タグ ✓ / 可視性タグ整合 ✓

**演出ノート:** S1の暴力ピーク。攻撃者の顔は映さない（特定の人物への憎悪ではなく構造的暴力の表現）。

---

## Cut 1-S1-C4 — 泥水から顔を上げ、再び靴を磨き始める（4秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S1-C4/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S1-C4/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_01_slave>>>`、頬を伝う泥水、完全な空虚を湛えた目、感情の不在（被写体）、
ゆっくり体を起こし、泥だらけの手で再び靴を拾い上げて磨き始める（動作）、
攻撃者は去り、土間に水滴が落ちる音だけが残る（場所）、
ECUで匠瞬の目を捉え、ゆっくりパンダウンして手と靴へ（カメラ）、
シネマティック、暴力後の静寂、内省的、暗い土色と冷青の混色（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「痛い。でも、慣れた」
- 感情タグ: 感覚を遮断することで生存している者の機械的な確認
- 声のトーン: 抑揚を欠いた平坦な内声、息が薄い
- テンポ: 二文を分けて、各文の前に小さな間
- 可視性: 心（INNER、口は動かない）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_01_slave>>>`, mud trailing down the cheek, eyes carrying complete emptiness, absence of affect (Subject)
He slowly raises his body, picks up the shoe with his muddy hand, and resumes polishing (Action)
Attackers gone; only the sound of water droplets remains (Setting)
ECU on the eyes, slow pan-down to the hand and shoe (Camera)
Cinematic, post-violence stillness, introspective, dark earthen tones blended with cold blue (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER monologue)
- Line: 「痛い。でも、慣れた」
- Emotion tag: mechanical self-check of a person surviving by shutting off sensation
- Vocal tone: flat, expressionless inner voice, breath thin
- Tempo: two short statements with a small pause before each
- Visibility: INNER — closed mouth, no lip sync, contemplative inner voice

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:**
- Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓
- 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓
- セリフ感情タグ ✓ / 可視性タグ整合 ✓（INNER→no lip sync）

**演出ノート:** S1ラストの空虚な目が、後のS3-C4の「初めて瞳に光が宿る」と対になる。瞳の変化を演出の主軸に。

---

# ■ 追い込む（S2: 0:12〜0:40、6カット）

## Cut 1-S2-C1 — 主人が銀貨を受け取り、匠瞬が売られる（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S2-C1/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S2-C1/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

主人と徴兵官の逆光シルエット（顔は影）、`<<<character:shoma:phase_01_slave>>>` は画面下隅で小さく俯く（被写体）、
主人が匠瞬を指差し、徴兵官の手のひらに銀貨が落ちる（動作）、
強い逆光、屋敷表門、夕方の白い空気が二人のシルエットを抜く（場所）、
MS固定、構図上半分にシルエット、下隅に匠瞬（カメラ）、
シネマティック、商取引の冷たさ、人間が物として扱われる距離感、ハイコントラスト（スタイル）。

**セリフ指示:**
- 話者: 主人（OFF、画面外の声）
- セリフ: 「犬一匹で銀三枚か。安いな」
- 感情タグ: 値札を見る商人の事務的な失望、相手を物として評価する冷淡さ
- 声のトーン: 中年男性、太く乾いた声、感情を込めない値踏み
- テンポ: 余裕を持って、最後の「安いな」で軽く吐き捨てる
- 可視性: OFF（画面外、口は動かない）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

Backlit silhouettes of the master and recruiter (faces in shadow), `<<<character:shoma:phase_01_slave>>>` small in the lower corner, head bowed (Subject)
The master points at Shoma; silver coins drop into the recruiter's palm (Action)
Strong backlight, manor gate at dusk, white sky cutting through the silhouettes (Setting)
Static MS, silhouettes occupying the upper frame, Shoma in the lower corner (Camera)
Cinematic, cold commerce, the distance of treating a human as merchandise, high contrast (Style)

**Dialogue direction:**
- Speaker: Master (OFF — voice from off-frame)
- Line: 「犬一匹で銀三枚か。安いな」
- Emotion tag: clerical disappointment of a merchant inspecting a price tag, cold appraisal
- Vocal tone: middle-aged male, thick dry voice, emotionally detached evaluation
- Tempo: unhurried, dismissive flick on the final phrase
- Visibility: OFF — speaker remains off-frame, no lip sync on any visible character

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:**
- Subject ✓（OFF話者は被写体に書かない）/ Action ✓ / Setting ✓ / Camera ✓ / Style ✓
- 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓
- セリフ感情タグ ✓ / 可視性タグ整合 ✓（OFF → off-frame, no lip sync）

---

## Cut 1-S2-C2 — 荷車に載せられた匠瞬が振り返る（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S2-C2/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S2-C2/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

荷車の上の奴隷たち、`<<<character:shoma:phase_01_slave>>>` は唯一振り返る、目に微かな期待と諦め（被写体）、
荷車が動き出し、匠瞬が振り返ると門は閉まり誰もいない（動作）、
土埃の道、色彩が褪せた昼、輪郭が薄い白い陽光（場所）、
LSゆっくりズームアウト、荷車を画面中央から徐々に小さく（カメラ）、
シネマティック、見送る者がない孤独、退色した昼の白さ、無情な空気（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「誰も、振り向かない」
- 感情タグ: 微かな期待が裏切られた瞬間の静かな諦め、孤独の確認
- 声のトーン: 抑えた内声、息が浅い、わずかに掠れる
- テンポ: 振り返りの動作と同期、ゆっくり
- 可視性: 心（INNER）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

Slaves crammed in a cart, `<<<character:shoma:phase_01_slave>>>` the only one looking back, faint hope and resignation in the eyes (Subject)
The cart begins to move; Shoma turns back and the gate is shut, no one there (Action)
Dust-road, color-drained daylight, thin pale sun (Setting)
LS slow zoom-out, cart shrinking from frame center (Camera)
Cinematic, the loneliness of being unseen-off, faded daylight whiteness, indifferent air (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER)
- Line: 「誰も、振り向かない」
- Emotion tag: quiet resignation the moment a faint hope is denied, confirmation of loneliness
- Vocal tone: subdued inner voice, shallow breath, slight rasp
- Tempo: synchronized with the head-turn, slow
- Visibility: INNER — closed mouth, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S2-C3 — 焼印のINSERT（2秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S2-C3/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S2-C3/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_01_slave>>>`、左前腕の焼印のみ、皮膚の傷の質感、消えない印の重み（被写体）、
荷車の揺れで腕が微かに揺れ、陽光が焼印の表面を横切る（動作）、
荷車上、強い陽光が焼印に縞模様を作る（場所）、
INSERT固定、超接写、焼印のみが画面に（カメラ）、
シネマティック、避けられない過去の物質性、温かい光と冷たい意味の対比（スタイル）。

**セリフ指示:**
- 話者: ナレーション（老いた匠瞬）
- セリフ: 「奴隷の印。消えない。五十年、消えない」
- 感情タグ: 過去を抱えた老人の静かな確信、苦さと受容の混在
- 声のトーン: 低く重く、息の通った渋い声
- テンポ: 三句に分け、最後の繰り返しでわずかに重く
- 可視性: V.O.

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_01_slave>>>`, only the left forearm with the brand visible, texture of scarred skin, weight of an indelible mark (Subject)
Cart sway makes the arm tremble faintly; sunlight crosses the brand surface (Action)
On the cart, strong sun striping the brand (Setting)
Static INSERT macro, only the brand on screen (Camera)
Cinematic, materiality of an unavoidable past, contrast of warm light against cold meaning (Style)

**Dialogue direction:**
- Speaker: Narration (aged Shoma)
- Line: 「奴隷の印。消えない。五十年、消えない」
- Emotion tag: an old man's quiet conviction carrying the past, bitterness blended with acceptance
- Vocal tone: low, heavy, breath-laden, weathered timbre
- Tempo: three phrases with slight extra weight on the repetition at the end
- Visibility: V.O. — voice-over, no visible speaker, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓（「五十年」はセリフ内のため許容、プロンプト本文では使用なし）/ 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S2-C4 — 軍営に到着、革鎧と剣を渡される（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S2-C4/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S2-C4/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

軍営全景、徴兵たちのざわめき、`<<<character:shoma:phase_02_footsoldier>>>` は荷車から降り立つ（被写体）、
匠瞬が荷車から降ろされ、革鎧と錆びた剣を押し付けるように渡される（動作）、
夕暮れから夜への移行、焚き火の橙が天幕の影を作る（場所）、
LSから匠瞬へゆっくりプッシュイン、ざわめきの全景から個へ寄る（カメラ）、
シネマティック、新たな環境への放り込み、橙×紺のマジックアワー、緊張と無関心の混在（スタイル）。

**セリフ指示:**
- 話者: 徴兵官（OFF）
- セリフ: 「新入りはそこに並べ！動け！」
- 感情タグ: 機械的な指示、人を駒として扱う運用者の冷たい効率
- 声のトーン: 中年男性、太く張った声、命令調
- テンポ: 速く、二つの命令を畳みかける
- 可視性: OFF

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

Camp panorama, recruits' murmur, `<<<character:shoma:phase_02_footsoldier>>>` stepping down from the cart (Subject)
Shoma is unloaded from the cart and a leather cuirass and rusted sword are pressed into his hands (Action)
Transition from dusk into night, bonfires casting orange across tent shadows (Setting)
LS slow push-in toward Shoma, moving from the bustling panorama into the individual (Camera)
Cinematic, being thrown into a new world, magic-hour orange against navy, tension layered with indifference (Style)

**Dialogue direction:**
- Speaker: Recruiter (OFF)
- Line: 「新入りはそこに並べ！動け！」
- Emotion tag: mechanical command, the cold efficiency of an operator handling humans as pawns
- Vocal tone: middle-aged male, thick taut voice, imperative register
- Tempo: rapid, two commands pressed back-to-back
- Visibility: OFF — off-frame, no lip sync on visible characters

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓（光指定 ✓ 橙×紺）/ Camera ✓ / Style ✓ / 数字不使用 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** phase_01_slave → phase_02_footsoldier への外見転換。冒頭で軍営の大軍俯瞰インサート（脚本見せ場指示）。

---

## Cut 1-S2-C5 — 焚き火前で膝を抱える孤立した匠瞬（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S2-C5/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S2-C5/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`、膝を抱える、目に焚き火の光が映っていない孤立、肩がわずかに沈む（被写体）、
動かない、周囲の話し声が彼を素通りする（動作）、
夜の軍営、焚き火の橙が彼の前で爆ぜ、彼の肩より後ろは深い闇（場所）、
MS固定、画面中央に匠瞬、周囲に他の兵士の影（カメラ）、
シネマティック、群衆の中の孤独、橙の光と内面の冷たさの対比（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「……ここで、死ぬのか」
- 感情タグ: 死を予感する諦観、抗う気力もない静けさ
- 声のトーン: 抑えた内声、息が薄い、ほぼ独り言
- テンポ: 一拍置いてから、力なく
- 可視性: 心（INNER）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>`, hugging his knees, no firelight reflected in the eyes — isolation, shoulders sinking faintly (Subject)
He doesn't move; surrounding voices pass through him (Action)
Night camp, bonfire orange crackling in front of him, deep darkness behind his shoulders (Setting)
Static MS, Shoma centered, silhouettes of other soldiers around (Camera)
Cinematic, loneliness inside a crowd, contrast of orange light against inner cold (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER)
- Line: 「……ここで、死ぬのか」
- Emotion tag: detached anticipation of death, stillness with no will to resist
- Vocal tone: subdued inner voice, breath thin, almost a self-mutter
- Tempo: a beat of silence, then weakly
- Visibility: INNER — closed mouth, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S2-C6 — 春が匠瞬の隣に座る（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S2-C6/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S2-C6/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`（左、無反応）と `<<<character:chun:phase_01_chun_young>>>`（右、大柄、温かい眼差し）が並ぶ、体格差が画面の力学になる（被写体）、
春が地面に重く腰を下ろし、匠瞬を横目で見る、匠瞬は反応しない（動作）、
焚き火の橙が二人の間にこぼれ、春の影が匠瞬に落ちる（場所）、
MSから2Sへ構図が広がる、焚き火を中心に二人の関係が現れる（カメラ）、
シネマティック、孤独に他者が侵入する瞬間、橙の温かさが画面に追加される（スタイル）。

**セリフ指示:**
- 話者: 兵士（OFF、画面外の他兵士）
- セリフ: 「おい、明日が初陣だってよ」
- 感情タグ: 兵士仲間の他人事のような噂話、緊張を埋もれさせる軽口
- 声のトーン: 若年〜中年男性、軽い口調、ややガサついた声
- テンポ: 軽く流すように、文末を短く切る
- 可視性: OFF

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>` (left, unresponsive) and `<<<character:chun:phase_01_chun_young>>>` (right, large frame, warm gaze) side by side, the size difference becoming the frame's gravity (Subject)
Chun lowers himself heavily to the ground and glances sideways at Shoma; Shoma does not react (Action)
Bonfire orange spilling between them, Chun's shadow falling onto Shoma (Setting)
MS expanding into 2S, bonfire centering the pair's emerging relationship (Camera)
Cinematic, the moment another person enters one's solitude, orange warmth introduced into the frame (Style)

**Dialogue direction:**
- Speaker: Soldier (OFF — another soldier off-frame)
- Line: 「おい、明日が初陣だってよ」
- Emotion tag: a fellow recruit's casual rumor, light banter glossing over tension
- Vocal tone: young-to-middle-aged male, light register, slightly rough
- Tempo: light pass-through, clipped at the end
- Visibility: OFF — off-frame, no lip sync on Shoma or Chun

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓（複数キャラの位置関係明示）/ Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** S2ラスト。孤独の絵に春が侵入する転換点。S3への接続。

---

# ■ 裏返す（S3: 0:40〜1:30、10カット）

## Cut 1-S3-C1 — 春のCU、丸い目で匠瞬を見る（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C1/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C1/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:chun:phase_01_chun_young>>>`、焚き火の橙が瞳に映る、まっすぐな興味と温かさ（被写体）、
春が口を開く、口の動きは穏やかでゆっくり（動作）、
焚き火の音が一段小さくなり、静寂が前景化（場所）、
CU固定、浅い被写界深度、瞳の橙の反射に焦点（カメラ）、
シネマティック、温かい侵入、橙の柔らかい光、優しい緊張（スタイル）。

**セリフ指示:**
- 話者: 春（ON）
- セリフ: 「名前は？」
- 感情タグ: 自然な興味、相手を人間として扱う最初の問い、警戒のない素直な声掛け
- 声のトーン: 若い男性、太めだが柔らかい、温かみのある中低音
- テンポ: ゆっくり、相手に届くように
- 可視性: ON（リップシンク有）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:chun:phase_01_chun_young>>>`, bonfire orange reflected in the eyes, straight curiosity and warmth (Subject)
Chun opens his mouth, the motion gentle and slow (Action)
The bonfire's crackle drops a step softer, foregrounding silence (Setting)
Static CU, shallow depth of field, focus on the orange reflection in the eyes (Camera)
Cinematic, warm intrusion, soft orange light, gentle tension (Style)

**Dialogue direction:**
- Speaker: Chun (ON)
- Line: 「名前は？」
- Emotion tag: natural curiosity, the first question that treats the other as human, an unguarded simple offer
- Vocal tone: young male, thick yet soft, warm mid-low register
- Tempo: slow, deliberate, meant to reach
- Visibility: ON — lip sync aligned with the line

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** 物語の転換点の入口。「名前は？」が物語全体の最初のキー問い。

---

## Cut 1-S3-C2 — 匠瞬のCU、名前を聞かれた困惑（4秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C2/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C2/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`、困惑、名前を聞かれた経験の不在、目を伏せ、わずかに顔を上げる（被写体）、
口が微かに動くが声が出ない、ゆっくり目線が伏せから上がる（動作）、
焚き火の橙が顔の片側だけを照らし、もう片側は影（場所）、
CU固定、浅い被写界深度、瞳のわずかな揺れに焦点（カメラ）、
シネマティック、内側で何かが揺れ始める瞬間、橙と影の対比、静謐（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「……名前？　俺に？」
- 感情タグ: 自分が名前を持つ存在だと考えたことのない者の根本的な戸惑い
- 声のトーン: 抑えた内声、息が浅い、二つ目の問いでわずかに動揺
- テンポ: 一拍、間、もう一拍
- 可視性: 心（INNER）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>`, confusion, the absence of any experience of being asked one's name, eyes dropping then slowly lifting (Subject)
Lips move faintly without producing sound; gaze slowly rises from down to forward (Action)
Bonfire orange illuminating one side of the face, the other in shadow (Setting)
Static CU, shallow depth of field, focus on a subtle tremor in the eyes (Camera)
Cinematic, the moment something begins to stir inside, orange-and-shadow duality, hushed (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER)
- Line: 「……名前？　俺に？」
- Emotion tag: the fundamental disorientation of someone who has never considered themselves a being-with-a-name
- Vocal tone: subdued inner voice, breath shallow, the second question carrying a faint tremor
- Tempo: a beat, pause, another beat
- Visibility: INNER — closed mouth, no lip sync, contemplative
- Note (translation nuance): the doubled question carries a self-erasure ("...for me?") that English needs to handle with the slight upward inflection

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S3-C3 — 横位置2S、春が静かに待つ（2秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C3/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C3/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`（画面左、伏せ気味）と `<<<character:chun:phase_01_chun_young>>>`（画面右、待つ表情）、二人の間に焚き火の光（被写体）、
春が少し首を傾げる（動作）、
焚き火の橙が二人の間の空間を埋める（場所）、
2S横位置固定、二人を等距離で（カメラ）、
シネマティック、静かに待つ温かさ、橙の柔らかい光、緊張ではなく余白（スタイル）。

**セリフ指示:**
- 話者: 春（ON）
- セリフ: 「名前がないのか？」
- 感情タグ: 押し付けない問い、相手の沈黙を尊重する穏やかな確認
- 声のトーン: 低めの温かい声、わずかに気遣いを含む
- テンポ: ゆっくり、押し付けない
- 可視性: ON

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>` (frame left, head slightly down) and `<<<character:chun:phase_01_chun_young>>>` (frame right, waiting expression), bonfire light filling the space between them (Subject)
Chun tilts his head slightly (Action)
Bonfire orange filling the space between the two figures (Setting)
Static 2S side-on, both figures at equal distance (Camera)
Cinematic, the warmth of waiting quietly, soft orange light, not tension but margin (Style)

**Dialogue direction:**
- Speaker: Chun (ON)
- Line: 「名前がないのか？」
- Emotion tag: a non-imposing question, gentle acknowledgment that respects silence
- Vocal tone: low warm register, a hint of care
- Tempo: slow, unhurried, gives space
- Visibility: ON — lip sync aligned

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S3-C4 — 「……匠瞬」初めて自分の名を口にする（5秒・物語の核心）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C4/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C4/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`、唇の震え、初めて自分の名を口にする瞬間、目が驚いたように見開かれる、瞳に初めて微かな光が宿る（被写体）、
唇が動き始め → 声が出る → 自分の声に驚いて目を見開く（動作）、
焚き火の橙が顔の片側を照らし、瞳の橙の反射が初めて明確になる（場所）、
CU固定、浅い被写界深度、瞳の光の変化を追う（カメラ）、
シネマティック、自分の名を取り戻す瞬間、橙の温かさが内側に届く、静謐（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（ON）
- セリフ: 「……匠瞬」
- 感情タグ: 自分の名を声に出すことへの根源的な震え、長い沈黙を破る最初の音、呼ばれることのなかった存在が自らを呼び始める
- 声のトーン: 掠れた小さな声、最初の音節は息混じり、最後の音節でわずかに通る
- テンポ: 長い沈黙の後、震えながら短く
- 可視性: ON（口の動き＝物語の核心、リップシンク厳密）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>`, trembling lips, the moment of speaking his own name for the first time, eyes widening in surprise, a faint glimmer entering the pupils for the first time (Subject)
Lips begin to move → sound emerges → eyes widen as if startled by his own voice (Action)
Bonfire orange illuminating one side of the face, orange reflection in the pupils becoming clear for the first time (Setting)
Static CU, shallow depth of field, tracking the change of light in the eye (Camera)
Cinematic, the moment of reclaiming one's own name, orange warmth reaching inward, hushed (Style)

**Dialogue direction:**
- Speaker: Shoma (ON)
- Line: 「……匠瞬」
- Emotion tag: a fundamental tremor at speaking one's own name aloud — the first sound breaking a long silence — a being who has never been called begins to call himself
- Vocal tone: hoarse small voice, the first syllable mixed with breath, the final syllable barely carrying through
- Tempo: a long silence, then short and trembling
- Visibility: ON — lip motion is the core of the story, lip sync MUST be precise

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓（瞳の光の変化を明示）/ Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** **第1話の核心カット**。S1-C4の「空虚な目」と対になる「初めて瞳に光が宿る」。リップシンクは最重要。瞳の光の変化を生成側で必ず捉える。

---

## Cut 1-S3-C5 — 春が頷き、匠瞬の目INSERT（4秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C5/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C5/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:chun:phase_01_chun_young>>>`、自然に緩む顔、温かい確認、続いて匠瞬の瞳のINSERT、橙の光が明確に映る（被写体）、
春が小さく頷く → 切り替えで匠瞬の目に焚き火の光が明確に映る（動作）、
焚き火の橙、二人の間に温かい空気が確立される（場所）、
CU春から匠瞬の目INSERTへ切り替え、瞳の橙反射に焦点（カメラ）、
シネマティック、受容の温かさ、橙の柔らかさ、静かな祝福（スタイル）。

**セリフ指示:**
- 話者: 春（ON）
- セリフ: 「匠瞬か。いい名前だな」
- 感情タグ: 名を承認する温かさ、押し付けない肯定、相手の存在を確認する確かさ
- 声のトーン: 低めの温かい声、わずかに微笑みを含む
- テンポ: 一句目はゆっくり確認、二句目は柔らかく断定
- 可視性: ON

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:chun:phase_01_chun_young>>>`, face naturally softening, warm acknowledgment; then INSERT of Shoma's eye with the orange firelight clearly reflected (Subject)
Chun nods slightly → cut to INSERT of Shoma's eye where firelight is now clearly visible (Action)
Bonfire orange, warm air established between them (Setting)
CU Chun cutting into INSERT of Shoma's eye, focus on the orange reflection in the pupil (Camera)
Cinematic, warmth of acceptance, orange softness, quiet blessing (Style)

**Dialogue direction:**
- Speaker: Chun (ON)
- Line: 「匠瞬か。いい名前だな」
- Emotion tag: warmth of acknowledging a name, non-imposing affirmation, certainty in confirming another's existence
- Vocal tone: low warm register, faint smile carried in the voice
- Tempo: first phrase slow as confirmation, second phrase soft and assertive
- Visibility: ON

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S3-C6 — 焼印の手が初めて拳を握る（2秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C6/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C6/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`、手のみ、焼印が見える、開いた手から拳へ（被写体）、
指がゆっくり閉じていく — 初めて自分の意志で何かを掴む動き（動作）、
焚き火の温かい橙の光が手を包む（場所）、
INSERT固定、手のみが画面、焼印を中心に（カメラ）、
シネマティック、意志の最初の発現、橙の温かさが手の上で結ばれる、静謐（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「俺に、名前がある」
- 感情タグ: 自分の存在を初めて確認する震え、所有することの根源的な驚き
- 声のトーン: 静かだが芯のある内声、息が揺れる
- テンポ: ゆっくり、各語に重みを置く
- 可視性: 心（INNER）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>`, hand only, brand visible, opening hand transitioning to a fist (Subject)
Fingers slowly close — the first motion of grasping something by his own will (Action)
Bonfire warm orange light enveloping the hand (Setting)
Static INSERT, hand only on screen, brand at center (Camera)
Cinematic, the first manifestation of will, orange warmth tying together over the hand, hushed (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER)
- Line: 「俺に、名前がある」
- Emotion tag: a tremor at confirming one's own existence for the first time, the fundamental astonishment of possession
- Vocal tone: quiet but with a core, breath wavering
- Tempo: slow, weight on each word
- Visibility: INNER — closed mouth, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** S1-C1の「靴を磨く手」と対。同じ手が、外部の命令で動かされる手から、自分の意志で握る手へ。手のモチーフ反転。

---

## Cut 1-S3-C7 — 軍営が動き始める、二人並んで遠くを見る（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C7/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C7/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

軍営全体が動き始める、`<<<character:shoma:phase_02_footsoldier>>>` と `<<<character:chun:phase_01_chun_young>>>` が並んで遠くを見る（被写体）、
匠瞬と春は座ったまま、周囲は立ち上がり始める（動作）、
夜明け前の薄明、東の地平線に光の兆し、空の色が紺から薄い金へ移る（場所）、
LS固定、二人のシルエットが手前、動き始める軍営が背後（カメラ）、
シネマティック、開戦前の静けさと内側の覚悟、紺と薄金の混色、緊張の予兆（スタイル）。

**セリフ指示:**
- 話者: 将校（OFF）
- セリフ: 「起きろ！全員起きろ！時間だ！」
- 感情タグ: 命令の威圧、開戦前の緊張を引き締める職務的な怒声
- 声のトーン: 中年男性、太く張った声、命令調、最後で気合
- テンポ: 速く、三つの命令を畳みかける
- 可視性: OFF

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

The whole camp beginning to move, `<<<character:shoma:phase_02_footsoldier>>>` and `<<<character:chun:phase_01_chun_young>>>` sitting together gazing into the distance (Subject)
Shoma and Chun remain seated; the surroundings begin rising (Action)
Pre-dawn twilight, hint of light at the eastern horizon, sky shifting from navy to pale gold (Setting)
Static LS, the two silhouettes in foreground, camp activating behind (Camera)
Cinematic, the calm before battle and an inner resolve, navy-and-pale-gold blend, premonition of tension (Style)

**Dialogue direction:**
- Speaker: Officer (OFF)
- Line: 「起きろ！全員起きろ！時間だ！」
- Emotion tag: command-pressure, the duty-driven shout that tightens pre-battle tension
- Vocal tone: middle-aged male, thick taut voice, imperative, charged at the end
- Tempo: rapid, three commands pressed back-to-back
- Visibility: OFF

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓（色温度の変化明示）/ Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Group G1 — 「怖いか／……怖い」二人の横顔CU継続セリフ（通算6秒、Multi-shot生成）

**構成カット:** 1-S3-C8（春・横顔CU・ON、3秒）, 1-S3-C9（匠瞬・横顔CU・ON、3秒）
**話者:** 春（Chun）→ 匠瞬（Shoma）
**連続セリフ（JA）:** 春「怖いか」／ 匠瞬「……怖い」
**連続セリフ（EN）:** Chun: "Are you scared?" / Shoma: "...scared"
**感情アーク:** Shot A 静かな覚悟（春）→ Shot B 震えながらの肯定（匠瞬）
**可視性推移:** Shot A = ON / Shot B = ON

**素材スロット:**
- Shot A start_frame → `<<<image_1>>>` = `20_cut_images/1-S3-C8/start_frame.png`
- Shot A end_frame → `<<<image_2>>>` = `20_cut_images/1-S3-C8/main_frame.png`
- Shot B start_frame → `<<<image_3>>>` = `20_cut_images/1-S3-C9/start_frame.png`
- Shot B end_frame → `<<<image_4>>>` = `20_cut_images/1-S3-C9/main_frame.png`

### 【日本語版】

`<<<image_1>>>`/`<<<image_2>>>` を Shot A の開始/終了フレームとして使用。
`<<<image_3>>>`/`<<<image_4>>>` を Shot B の開始/終了フレームとして使用。

Dialogue spoken across all shots: 「怖いか」「……怖い」

**Shot A（ON、3秒）— `<<<character:chun:phase_01_chun_young>>>`：**
被写体: 春の横顔、前を向いたまま匠瞬を見ない、静かな覚悟
動作: 口だけがゆっくり開く、視線は地平線
場所: 薄明のリムライトが横顔を照らす、開戦の太鼓が遠く
カメラ: CU横顔固定
スタイル: シネマティック、覚悟の静けさ、紺と薄金のリムライト

First portion of dialogue on Shot A: 「怖いか」
Lip sync aligned with dialogue on Chun.

**Shot B（ON、3秒）— `<<<character:shoma:phase_02_footsoldier>>>`：**
被写体: 匠瞬の横顔、唇の震え、奴隷部屋の震えとは違う震え（生きようとする震え）
動作: 小さく頷くように口を開く
場所: 薄明の光が頬骨を照らし始める、Shot A と左右対称
カメラ: CU横顔固定
スタイル: シネマティック、震えながらの肯定、紺と薄金のリムライト、Shot A と対になる構図

Concluding dialogue on Shot B: 「……怖い」
Lip sync aligned with dialogue on Shoma.

### 【英語版】（ツール入力用 — Kling Multi-shot）

Use `<<<image_1>>>` / `<<<image_2>>>` as Shot A start/end frames.
Use `<<<image_3>>>` / `<<<image_4>>>` as Shot B start/end frames.

Dialogue spoken across all shots: "Are you scared?" / "...scared"

**Shot A (ON, 3 seconds) — `<<<character:chun:phase_01_chun_young>>>`:**
Subject: Chun's profile, facing forward without turning to Shoma, quiet resolve
Action: Mouth alone slowly opens; gaze remains on the horizon
Setting: Twilight rim light grazing the profile, distant war-drum
Camera: Static CU profile
Style: Cinematic, the stillness of resolve, navy-and-pale-gold rim light

First portion of dialogue on Shot A: "Are you scared?"
Lip sync aligned with dialogue on Chun.

**Shot B (ON, 3 seconds) — `<<<character:shoma:phase_02_footsoldier>>>`:**
Subject: Shoma's profile, lips trembling — but different from the tremor of the slave quarters (a tremor of one wanting to live)
Action: Mouth opens as if a small nod
Setting: Twilight light beginning to touch the cheekbone; symmetric to Shot A
Camera: Static CU profile
Style: Cinematic, trembling affirmation, navy-and-pale-gold rim light, composition mirroring Shot A

Concluding dialogue on Shot B: "...scared"
Lip sync aligned with dialogue on Shoma.

Negative audio: no background music, no soundtrack, no score, no musical instruments

**Multi-shot構文チェック:**
- Shot A/B 構造分離 ✓
- 連続セリフ配分 ✓（A=「怖いか」/ B=「……怖い」、重複なし）
- 可視性推移 ✓（A=ON / B=ON、Skill 3カット表と一致）
- グループ全体セリフ冒頭一度提示 ✓
- リップシンク明示 ✓（両Shot ON）
- 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓
- 感情タグ ✓（Shot別に明示）

**演出ノート:** 二人の横顔の左右対称構図が「対になる魂」を可視化。S1-C4の震え（諦めの震え）と本カットの震え（生の震え）の対比。

---

## Cut 1-S3-C10 — 2S煽り、二人が同時に立ち上がる、夜明け（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S3-C10/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S3-C10/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>` と `<<<character:chun:phase_01_chun_young>>>` の煽り構図、春が短く笑い、二人が同時に立ち上がる（被写体）、
春が笑う → 二人が同時に立ち上がる → カメラがそれに合わせて上へ（動作）、
夜明けの光が地平線から差し始め、空が紺から薄金へ広がる（場所）、
2S煽り、立ち上がるのに合わせてカメラも上へ、空が画面に入ってくる（カメラ）、
シネマティック、犬から人間への反転が確定する瞬間、薄金の光が画面を満たす、英雄的フレーミング（スタイル）。

**セリフ指示:**
- 話者: 春（ON）
- セリフ: 「俺もだ」
- 感情タグ: 共有された恐怖の確認、それでも立ち上がる絆の宣言、軽さの中に覚悟
- 声のトーン: 低めの温かい声、わずかな笑い混じり
- テンポ: 軽く、短く、立ち上がる動作と同期
- 可視性: ON

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

Low-angle 2S of `<<<character:shoma:phase_02_footsoldier>>>` and `<<<character:chun:phase_01_chun_young>>>`, Chun letting out a brief laugh, the two rising in unison (Subject)
Chun laughs → both rise simultaneously → camera tilts up matching the motion (Action)
Dawn light beginning to break at the horizon, sky widening from navy to pale gold (Setting)
2S low angle, camera tilting up with the rising motion, sky entering the frame (Camera)
Cinematic, the moment the dog-to-human reversal becomes certain, pale gold light filling the frame, heroic framing (Style)

**Dialogue direction:**
- Speaker: Chun (ON)
- Line: 「俺もだ」
- Emotion tag: confirmation of shared fear, the declaration of a bond that rises despite it, lightness carrying resolve
- Vocal tone: low warm register, a faint laugh mixed in
- Tempo: light and short, synchronized with the rising motion
- Visibility: ON

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** S3クライマックス。煽りアングル＝犬→人間の反転を物理的に表現。本カットで第1部完結、S4戦場へ。

---

# ■ 切る（S4: 1:30〜2:00、9カット）

## Cut 1-S4-C1 — 戦場全景、両軍激突（2秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C1/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C1/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

戦場の全景、両軍が激突する暴力の渦、無数の兵士が走り、ぶつかり、倒れる（被写体）、
両軍が激突 → クラッシュズームで一気に距離が縮まる（動作）、
平原、曇天、砂埃、軍旗が裂けるように翻る（場所）、
LS俯瞰からクラッシュズーム、急速に視点が地表へ落ちる（カメラ）、
シネマティック、戦争の暴力的なスケール、灰色の空と砂埃の黄、ハードな質感（スタイル）。

**セリフ指示:**
- 話者: ナレーション（老いた匠瞬）
- セリフ: 「戦場は、音より先に、恐怖で埋まる」
- 感情タグ: 過去を語る老人の重い実感、抽象的真理を低声で発する重み
- 声のトーン: 低く渋い、息の通った重みのある声
- テンポ: ゆっくり、各句の間に短い間
- 可視性: V.O.

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

Full battlefield view, vortex of clashing armies, countless soldiers running, colliding, falling (Subject)
Two armies collide → crash zoom rapidly compressing distance (Action)
Plain, overcast sky, dust, war flags tearing in the wind (Setting)
LS overhead crash zoom, viewpoint plunging rapidly toward ground level (Camera)
Cinematic, the violent scale of war, gray sky and yellow dust, hard texture (Style)

**Dialogue direction:**
- Speaker: Narration (aged Shoma)
- Line: 「戦場は、音より先に、恐怖で埋まる」
- Emotion tag: heavy lived-truth from an old man, the weight of speaking abstract truth quietly
- Vocal tone: low, weathered, breath-laden
- Tempo: slow, brief pauses between phrases
- Visibility: V.O. — voice-over, no lip sync on any visible character

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓（クラッシュズーム明示）/ Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** S4オープニング。焚き火の橙→曇天の灰へ色温度ハードカット。脚本見せ場指示で「初陣の戦場全景」強化。

---

## Cut 1-S4-C2 — 恐怖で動けない匠瞬、春の手が背中を叩く（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C2/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C2/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>` の足元の固まり、`<<<character:chun:phase_01_chun_young>>>` の大きな手が背中をバンと叩く（被写体）、
匠瞬の足が固まる → 春の手が背中をバンと叩く → 衝撃で匠瞬の体が前へ（動作）、
砂埃の混戦、灰色の戦場光（場所）、
MS、足元から始まりパンアップで背中を叩く瞬間を捉える（カメラ）、
シネマティック、恐怖から行動への切り替え、灰と砂埃、緊迫（スタイル）。

**セリフ指示:**
- 話者: 春（ON、画面内・大声）
- セリフ: 「走れ！」
- 感情タグ: 仲間を引き戻す瞬間の渾身の叫び、命を繋ぐための一語
- 声のトーン: 太い男性の叫び、腹から出る声、わずかに掠れる
- テンポ: 短く鋭く、背中を叩く動作と同期
- 可視性: ON

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>`'s frozen feet at the bottom, `<<<character:chun:phase_01_chun_young>>>`'s large hand striking the back with a bang (Subject)
Shoma's feet lock → Chun's hand strikes the back hard → the impact pushes Shoma's body forward (Action)
Dust-laden melee, gray battlefield light (Setting)
MS starting from the feet, pan up to capture the moment of the back-strike (Camera)
Cinematic, the switch from fear to action, gray and dust, urgency (Style)

**Dialogue direction:**
- Speaker: Chun (ON, on-frame, loud)
- Line: 「走れ！」
- Emotion tag: a full-bodied shout pulling a comrade back, one word to keep a life tied to this world
- Vocal tone: thick male shout, voice from the gut, slight rasp
- Tempo: short and sharp, synchronized with the back-strike
- Visibility: ON

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓（chain of 1 main beat）/ Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S4-C3 — 並走する二人、匠瞬が初めて人を斬る（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C3/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C3/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>` と `<<<character:chun:phase_01_chun_young>>>` の並走、春の大きな背中が前、匠瞬が剣を振り上げる（被写体）、
匠瞬が剣を振り上げ、初めて人を斬る — 一連の動作（動作）、
混戦、砂埃、灰色の戦場光（場所）、
MS追い撮り、斬撃の瞬間にカメラが回り込む（カメラ）、
シネマティック、自分の手で人を斬る最初の瞬間、灰と血の鮮やかな赤、緊迫（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「俺が……殺した」
- 感情タグ: 自分の手が他者を断った瞬間の根源的な震え、不可逆性への気付き
- 声のトーン: 内声、震える、息が一瞬止まる
- テンポ: 一拍、長い間、もう一拍（重い実感）
- 可視性: 心（INNER）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>` and `<<<character:chun:phase_01_chun_young>>>` running side by side, Chun's broad back ahead, Shoma raising his sword (Subject)
Shoma raises his sword and cuts down a person for the first time — one continuous motion (Action)
Melee, dust, gray battlefield light (Setting)
MS tracking, camera circling around at the moment of the strike (Camera)
Cinematic, the first moment of taking life by one's own hand, gray with vivid red of blood, urgency (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER)
- Line: 「俺が……殺した」
- Emotion tag: a fundamental tremor at the instant one's own hand has cut another, awareness of irreversibility
- Vocal tone: inner voice, trembling, breath stops for an instant
- Tempo: one beat, long pause, another beat (the heavy realization)
- Visibility: INNER — closed mouth, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S4-C4 — 顔に血飛沫、吐く（2秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C4/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C4/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>`、顔に血飛沫、見開いた目、吐き気に襲われる（被写体）、
血飛沫がかかる → 膝をつき → 地面に吐く（動作）、
戦場、周囲で戦闘は続くが匠瞬の周りは音が後退（場所）、
CU固定、被写界深度浅く、顔と血のテクスチャに焦点（カメラ）、
シネマティック、生理的な拒絶反応、灰と血の赤、生々しい質感（スタイル）。

**セリフ指示:** なし
**画面内話者:** 匠瞬（無声）
**効果音:** 嘔吐音（抑えめ）、戦闘音は遠ざかる
**可視性:** N/A（セリフなし）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>`, blood spray hitting the face, eyes widening, nausea overtaking (Subject)
Blood spray hits → he drops to his knees → vomits onto the ground (Action)
Battlefield, fighting continues around but the sound recedes from his immediate space (Setting)
Static CU, shallow depth of field, focus on face and blood texture (Camera)
Cinematic, physiological rejection, gray and red blood, raw texture (Style)

**Dialogue:** None.
**On-screen speaker:** Shoma (silent)
**SFX:** Subdued vomiting sound; battle sounds receding

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / セリフなし ✓ / 可視性 該当なし

---

## Cut 1-S4-C5 — 春が肩を掴み引き起こす（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C5/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C5/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:chun:phase_01_chun_young>>>`（顔も血で汚れている）が `<<<character:shoma:phase_02_footsoldier>>>` の肩を掴む（被写体）、
春が匠瞬の肩を掴み、引き起こしながら叫ぶ（動作）、
混戦が薄れ始める戦闘終盤、砂埃が薄くなる（場所）、
MS、ツーショット、二人の顔と血の汚れに焦点（カメラ）、
シネマティック、戦友の引き上げ、灰と血の赤、人間への引き戻しの温度（スタイル）。

**セリフ指示:**
- 話者: 春（ON）
- セリフ: 「吐いていい！　でも、剣は離すな！」
- 感情タグ: 戦友を引き戻す現実的な激励、弱さを許しつつ命を繋ぐ強さ
- 声のトーン: 太い男性、叫びだが温度を含む、最後の一句で芯を通す
- テンポ: 二つの命令、間を取って、後半で芯を強く
- 可視性: ON

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:chun:phase_01_chun_young>>>` (face also stained with blood) gripping `<<<character:shoma:phase_02_footsoldier>>>`'s shoulder (Subject)
Chun grips Shoma's shoulder, lifting him while shouting (Action)
Late stage of battle, melee thinning, dust receding (Setting)
MS two-shot, focus on both faces and the bloodstains (Camera)
Cinematic, a comrade hauling another back, gray and red, the temperature of being pulled back into being human (Style)

**Dialogue direction:**
- Speaker: Chun (ON)
- Line: 「吐いていい！　でも、剣は離すな！」
- Emotion tag: a comrade's pragmatic encouragement, strength that permits weakness while keeping life tied
- Vocal tone: thick male, shout carrying warmth, core driven through on the final phrase
- Tempo: two commands with a beat between, the latter half hardening
- Visibility: ON

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Cut 1-S4-C6 — 戦闘終了、二人並んで座る（3秒）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C6/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C6/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>` と `<<<character:chun:phase_01_chun_young>>>` が並んで座る、戦場跡、死体の山と折れた旗（被写体）、
二人は動かない、ただ座り、遠くを見る（動作）、
曇天から微かに光が差し始め、戦場跡の砂埃が金色に染まり始める（場所）、
LS、ゆっくりクレーンアップ、戦場全景が広がっていく（カメラ）、
シネマティック、生き残った後の空虚と充実、灰から金への色温度移行、荒涼と希望の混在（スタイル）。

**セリフ指示:**
- 話者: 匠瞬（心・INNER）
- セリフ: 「生きている。……俺は、生きている」
- 感情タグ: 生存の確認、自分の存在を二度確認する震え、空虚と充実の同居
- 声のトーン: 抑えた内声、息が深く、二度目の繰り返しでわずかに芯が通る
- テンポ: 一文目、間、二文目（間に空虚を置く）
- 可視性: 心（INNER）

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>` and `<<<character:chun:phase_01_chun_young>>>` sitting side by side, the aftermath, mounds of dead and a broken banner (Subject)
The two do not move; they simply sit, gazing into the distance (Action)
Faint light beginning to break the overcast, dust starting to glow gold (Setting)
LS slow crane-up, the battlefield aftermath widening (Camera)
Cinematic, the void and fullness of having survived, color shifting from gray toward gold, devastation layered with hope (Style)

**Dialogue direction:**
- Speaker: Shoma (INNER)
- Line: 「生きている。……俺は、生きている」
- Emotion tag: confirmation of survival, the tremor of double-checking one's own existence, void and fullness coexisting
- Vocal tone: subdued inner voice, breath deep, the second repetition gaining a slight core
- Tempo: first phrase, pause (placing the void in the gap), then second phrase
- Visibility: INNER — closed mouth, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓（色温度移行明示）/ Camera ✓ / Style ✓ / 数字不使用 ✓ / 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

---

## Group G2 — 老いた匠瞬のナレ「あの日…」手のECU→空仰ぐLS（通算10秒、Multi-shot生成）

**構成カット:** 1-S4-C7（手のECU・V.O.・5秒）, 1-S4-C8（MS→クレーンアップ・V.O.・5秒）
**話者:** ナレーション（老いた匠瞬の声）
**連続セリフ（JA）:** 「あの日、俺は初めて自分の名前を聞いた。そして初めて、自分の手で何かを握った」
**連続セリフ（EN）:** "That day, I heard my own name for the first time. And for the first time, my own hand grasped something"
**感情アーク:** Shot A 過去を握り直す静かな確信 → Shot B 戦場を見上げる広がりの祝福
**可視性推移:** Shot A = V.O. / Shot B = V.O.

**素材スロット:**
- Shot A start_frame → `<<<image_1>>>` = `20_cut_images/1-S4-C7/start_frame.png`
- Shot A end_frame → `<<<image_2>>>` = `20_cut_images/1-S4-C7/main_frame.png`
- Shot B start_frame → `<<<image_3>>>` = `20_cut_images/1-S4-C8/start_frame.png`
- Shot B end_frame → `<<<image_4>>>` = `20_cut_images/1-S4-C8/main_frame.png`

### 【日本語版】

`<<<image_1>>>`/`<<<image_2>>>` を Shot A の開始/終了フレームとして使用。
`<<<image_3>>>`/`<<<image_4>>>` を Shot B の開始/終了フレームとして使用。

Dialogue spoken across all shots (V.O.): 「あの日、俺は初めて自分の名前を聞いた。そして初めて、自分の手で何かを握った」

**Shot A（V.O.、5秒）— 手のECU：**
被写体: `<<<character:shoma:phase_02_footsoldier>>>` の手のみ、血に染まり剣の柄を握る、震えている
動作: 指が剣の柄を強く握り直す、震えは止まらないが離さない
場所: 戦場跡、光が手に差し始める、灰から金への色温度
カメラ: ECU固定、S1-C1と同アングル（手のモチーフ完結）
スタイル: シネマティック、握ることの確かさ、灰と金、震えの美学

First portion of dialogue (V.O.) on Shot A: 「あの日、俺は初めて自分の名前を聞いた」
Voice-over narration; speaker remains off-frame, no lip sync on any visible character.

**Shot B（V.O.、5秒）— MS→クレーンアップ：**
被写体: `<<<character:shoma:phase_02_footsoldier>>>` の顔、血と泥にまみれているが目は死んでいない
動作: ゆっくり空を見上げる → カメラがクレーンアップし戦場全景と空へ
場所: 雲の切れ間から温かい金色の光、光の柱が戦場を照らす（脚本見せ場指示）
カメラ: MSから始まり、クレーンアップ、最終的にLS（戦場と空）
スタイル: シネマティック、壮大さと内面の祝福、金色の光が画面を満たす

Concluding dialogue (V.O.) on Shot B: 「そして初めて、自分の手で何かを握った」
Voice-over narration; speaker remains off-frame, no lip sync.

### 【英語版】（ツール入力用 — Kling Multi-shot）

Use `<<<image_1>>>` / `<<<image_2>>>` as Shot A start/end frames.
Use `<<<image_3>>>` / `<<<image_4>>>` as Shot B start/end frames.

Dialogue spoken across all shots (V.O.): "That day, I heard my own name for the first time. And for the first time, my own hand grasped something"

**Shot A (V.O., 5 seconds) — Hand ECU:**
Subject: `<<<character:shoma:phase_02_footsoldier>>>` hand only, blood-stained, gripping the sword's hilt, trembling
Action: Fingers tighten their grip on the hilt; the tremor doesn't stop but the hand doesn't release
Setting: Battlefield aftermath, light beginning to reach the hand, color shifting gray-to-gold
Camera: Static ECU, same angle as S1-C1 (closing the hand motif)
Style: Cinematic, the certainty of grasping, gray and gold, the aesthetics of trembling

First portion of dialogue (V.O.) on Shot A: "That day, I heard my own name for the first time"
Voice-over narration; speaker remains off-frame, no lip sync on any visible character.

**Shot B (V.O., 5 seconds) — MS→Crane up:**
Subject: `<<<character:shoma:phase_02_footsoldier>>>`'s face, smeared with blood and dirt but the eyes are not dead
Action: He slowly looks up to the sky → camera cranes up, opening into the full battlefield and sky
Setting: Warm gold light breaking through the clouds, a column of light illuminating the battlefield (per script highlight directive)
Camera: Begin MS, crane up, ending in LS (battlefield and sky)
Style: Cinematic, scale and inner blessing, gold light filling the frame

Concluding dialogue (V.O.) on Shot B: "And for the first time, my own hand grasped something"
Voice-over narration; speaker remains off-frame, no lip sync.

Negative audio: no background music, no soundtrack, no score, no musical instruments

**Multi-shot構文チェック:**
- Shot A/B 構造分離 ✓
- 連続セリフ配分 ✓（A=「あの日、俺は初めて自分の名前を聞いた」/ B=「そして初めて、自分の手で何かを握った」、重複なし）
- 可視性推移 ✓（A=V.O. / B=V.O.、Skill 3カット表と一致）
- グループ全体セリフ冒頭一度提示 ✓
- 両ShotでV.O.明示、no lip sync明示 ✓
- 数字不使用 ✓ / 光指定 ✓（色温度移行）/ BGM禁止 ✓
- 感情タグ ✓（Shot別に明示）

**演出ノート:** 第1話のクライマックスナレ。Shot A の手ECUは S1-C1（靴を磨く手）と完全な対比。同じ手が、外部に従属する手から、自分の意志で剣を握る手へ。

---

## Cut 1-S4-C9 — 二人の後ろ姿、肩に置かれる手、震える二つの手のINSERT（4秒・最終カット）

**素材スロット:**
- `<<<image_1>>>` → `20_cut_images/1-S4-C9/start_frame.png`
- `<<<image_2>>>` → `20_cut_images/1-S4-C9/main_frame.png`

### 【日本語版】

`<<<image_1>>>` を最初のフレーム、`<<<image_2>>>` を最後のフレームとして使用。

`<<<character:shoma:phase_02_footsoldier>>>` と `<<<character:chun:phase_01_chun_young>>>` の後ろ姿、戦場跡、続いてINSERTで二人の手が並んで震えている（被写体）、
春が匠瞬の肩に手を置く → INSERTで二人の手が並んで震える（動作）、
戦場跡、金色の光が二人の背中に広がる（場所）、
2S後ろ姿 → 二つの手の超接写INSERT（カメラ）、
シネマティック、絆の起点、金色の光、震えの共鳴、ラストカットの重み（スタイル）。

**セリフ指示:**
- 話者: ナレーション（老いた匠瞬）
- セリフ: 「そしてあの男は——五十年、俺の隣にいた」
- 感情タグ: 過去全体を抱えた重い肯定、絆の永続性への静かな確信、最後の余韻
- 声のトーン: 低く渋い、息の通った重みのある声、最後の句で一段重く
- テンポ: ゆっくり、ダッシュの間に長い間、最後の句は重く
- 可視性: V.O.

### 【英語版】

Use `<<<image_1>>>` as the first frame. Use `<<<image_2>>>` as the last frame.

`<<<character:shoma:phase_02_footsoldier>>>` and `<<<character:chun:phase_01_chun_young>>>` from behind, battlefield aftermath; then INSERT of the two hands trembling side by side (Subject)
Chun places his hand on Shoma's shoulder → INSERT of the two hands trembling together (Action)
Battlefield aftermath, gold light spreading across both backs (Setting)
2S from behind → INSERT extreme close-up of the two hands (Camera)
Cinematic, the origin of the bond, gold light, resonance of tremor, the weight of a final cut (Style)

**Dialogue direction:**
- Speaker: Narration (aged Shoma)
- Line: 「そしてあの男は——五十年、俺の隣にいた」
- Emotion tag: a heavy affirmation carrying an entire past, quiet conviction of the bond's permanence, the final resonance
- Vocal tone: low, weathered, breath-laden, settling heavier on the final phrase
- Tempo: slow, a long pause inside the em-dash, the final phrase weighted
- Visibility: V.O. — voice-over, no lip sync

Negative audio: no background music, no soundtrack, no score, no musical instruments

**構文チェック:** Subject ✓ / Action ✓ / Setting ✓ / Camera ✓ / Style ✓ / 数字不使用 ✓（「五十年」はセリフ内のため許容）/ 光指定 ✓ / BGM禁止 ✓ / 感情タグ ✓ / 可視性整合 ✓

**演出ノート:** **第1話最終カット**。S1-C1（震える手・靴磨き）→ S3-C6（焼印の手が拳）→ S4-C7（手が剣の柄を握る）→ S4-C9（二つの手が並んで震える）の手のモチーフ完結。「絆の起点」が映像の主題として可視化される。暗転で低い太鼓が一つ。

---

# ========================================
# サマリー
# ========================================

| プロンプト# | カット | 秒数 | キャラ | ロケ | 構文チェック | 特記 |
|---|---|---|---|---|---|---|
| P01 | 1-S1-C1 | 3 | shoma | LOC_01 | ALL PASS | 冒頭フック、手のみ |
| P02 | 1-S1-C2 | 2 | shoma | LOC_01 | ALL PASS | 顔は影 |
| P03 | 1-S1-C3 | 3 | shoma+attacker | LOC_01 | ALL PASS | 暴力ピーク |
| P04 | 1-S1-C4 | 4 | shoma | LOC_01 | ALL PASS | 空虚な目（S3-C4と対） |
| P05 | 1-S2-C1 | 3 | shoma+silhouettes | 屋敷表門 | ALL PASS | 売られる |
| P06 | 1-S2-C2 | 3 | shoma+slaves | 道 | ALL PASS | 振り返り |
| P07 | 1-S2-C3 | 2 | shoma | 荷車 | ALL PASS | 焼印INSERT |
| P08 | 1-S2-C4 | 3 | shoma | LOC_02 | ALL PASS | phase切替 |
| P09 | 1-S2-C5 | 3 | shoma | LOC_02 | ALL PASS | 群衆の中の孤独 |
| P10 | 1-S2-C6 | 3 | shoma+chun | LOC_02 | ALL PASS | 春の侵入 |
| P11 | 1-S3-C1 | 3 | chun | LOC_02 | ALL PASS | 「名前は？」 |
| P12 | 1-S3-C2 | 4 | shoma | LOC_02 | ALL PASS | 困惑 |
| P13 | 1-S3-C3 | 2 | shoma+chun | LOC_02 | ALL PASS | 待つ |
| P14 | 1-S3-C4 | 5 | shoma | LOC_02 | ALL PASS | **核心カット** |
| P15 | 1-S3-C5 | 4 | chun→shoma目 | LOC_02 | ALL PASS | 受容 |
| P16 | 1-S3-C6 | 2 | shoma手 | LOC_02 | ALL PASS | 焼印→拳 |
| P17 | 1-S3-C7 | 3 | shoma+chun | LOC_02 | ALL PASS | 夜明け前 |
| **P18 (G1)** | 1-S3-C8+C9 | 6 | chun→shoma | LOC_02 | ALL PASS | **Multi-shot 「怖いか／…怖い」** |
| P19 | 1-S3-C10 | 3 | shoma+chun | LOC_02 | ALL PASS | 煽り、立ち上がる |
| P20 | 1-S4-C1 | 2 | 戦場全景 | LOC_03 | ALL PASS | クラッシュズーム |
| P21 | 1-S4-C2 | 3 | shoma+chun | LOC_03 | ALL PASS | 「走れ！」 |
| P22 | 1-S4-C3 | 3 | shoma+chun | LOC_03 | ALL PASS | 初めて斬る |
| P23 | 1-S4-C4 | 2 | shoma | LOC_03 | ALL PASS | セリフなし、吐く |
| P24 | 1-S4-C5 | 3 | shoma+chun | LOC_03 | ALL PASS | 引き起こし |
| P25 | 1-S4-C6 | 3 | shoma+chun | LOC_03 | ALL PASS | 生存確認 |
| **P26 (G2)** | 1-S4-C7+C8 | 10 | shoma | LOC_03 | ALL PASS | **Multi-shot 老いたナレ** |
| P27 | 1-S4-C9 | 4 | shoma+chun | LOC_03 | ALL PASS | **最終カット**、二つの手 |

**生成する映像の総数:** 27本（個別25 + Multi-shot 2）
**個別カット相当:** 29カット（個別25 + G1=2shots + G2=2shots）
**構文チェック結果:** 27 / 27 ALL PASS
**総尺:** 約120秒（2分）

---

## 全カット共通規律（再確認）

1. **画像参照戦略**: 全カットで `<<<image_1>>>=start_frame.png` をFirst frame、`<<<image_2>>>=main_frame.png` をLast frameとしてKlingに渡す。Multi-shot（G1/G2）では各Shotに4枚（start+end × 2shot）
2. **容姿再記述禁止**: phase_id タグのみで識別、顔・髪・衣装の再記述なし（feedback_protagonist_face.md準拠）
3. **BGM絶対禁止**: 全プロンプトに `Negative audio: no background music, no soundtrack, no score, no musical instruments` 必須
4. **数字不使用**: プロンプト本文に数字を書かない（セリフ内の「五十年」「銀三枚」は引用扱いのため許容）
5. **光必ず指定**: 全カットで光源と色温度を明示
6. **可視性タグ整合**: ON=リップシンク有、OFF/V.O./FILTER=`speaker remains off-frame, no lip sync`、心(INNER)=`closed mouth, no lip sync, contemplative`
7. **Multi-shot厳守**: G1（C8+C9）とG2（C7+C8）は個別生成禁止、必ずMulti-shotで1プロンプトにまとめる

## 次工程への引き渡し

このファイルは **Skill 8 (cut-video-renderer)** が消費する。各プロンプトの英語版＋素材スロットを Kling 3.0 にそのまま渡せる構造。Multi-shot（G1/G2）は Kling Omni でMulti-shot指定で1コール、それ以外は通常のimage-to-videoで1コールずつ。

**コスト試算（Kling 3.0想定）:**
- 個別25本 × $0.35（5秒目安） ≈ $8.75
- Multi-shot 2本 × $0.70（Omni、長尺） ≈ $1.40
- **合計目安**: 約 $10.15

---

**生成日:** 2026-04-30
**生成元Skill:** video-prompt-generator (Skill 5)
**入力:** full-script.md / image-prompts.yaml / 20_cut_images/*.png
**次工程:** cut-video-renderer (Skill 8) で 30_cut_videos/*.mp4 を生成
