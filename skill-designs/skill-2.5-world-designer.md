# Skill 2.5: world-designer — 個別設計書

> **Skill名:** `world-designer`
> **機能:** キャラクター設計＋空間設計（人間関係＋ロケーション定義）
> **構築優先度:** 2nd（キャラ＋空間が定義されないとSkill 3以降が動けない）
> **前工程:** Skill 2 `abstract-script-writer`
> **後工程:** Skill 3 `full-script-writer`、Skill 4 `image-prompt-generator`

---

## 1. このSkillが解決する問題

物語の「世界」は2つの要素で構成される。 **「誰がいるか」（キャラクター）** と **「どこで起きるか」（空間）** 。この2つは切り離せない。

キャラだけ設計しても、そのキャラが「どこにいるか」が決まっていなければ画像も映像も作れない。また、キャラクター間の関係性が曖昧なまま脚本に進むと矛盾が生じる。

さらに、IP化（脳ファイル§1.2サブ収益②）を見据えると、キャラクターと世界観は作品を横断して一貫性を保つ**独立した資産**である。

---

## 2. 入力

| 項目 | 必須/任意 | 形式 | 説明 |
|------|----------|------|------|
| 抽象脚本 | 必須 | テキスト | Skill 2の出力（プロット、感情アーク、3幕構成） |
| 形式 | 必須 | 選択式 | 2分ショート / 30分ドラマ / 映画 → キャラ深度が変わる |
| 必要キャラ数 | 任意 | 数値 | 指定がなければ形式から自動推定 |
| シリーズの有無 | 任意 | Yes/No | シリーズなら「キャラの発展余地」も設計する |

### 形式別のキャラ深度・外見フェーズ数自動推定

| 形式 | 主人公級 | サブキャラ級 | モブ | 外見フェーズ上限 |
|------|---------|------------|------|----------------|
| 2分ショート | 1人（フル） | 0〜1人（ミドル） | 0〜1人（最小） | 1〜2 |
| 30分ドラマ | 1〜2人（フル） | 2〜3人（ミドル） | 1〜3人（最小） | 2〜4 |
| 映画 | 1〜2人（フル） | 3〜5人（ミドル） | 適宜（最小） | 3〜5 |

> **外見フェーズとは:** 物語の大きな転換に連動してキャラクターの外見が変わるパターン。衣装・所持品・武器・負傷状態をセットで定義する。Skill 3がカットごとにどのフェーズを使うか指定し、Skill 4がそのフェーズのビジュアルキーワードで画像プロンプトを生成する。

---

## 3. 出力

### Part A：キャラクター設計

#### 主人公級（フルプロフィール）

```markdown
## キャラクター：タカシ（主人公）

**基本情報:**
- 名前: 佐藤タカシ
- 年齢: 28歳
- 職業: フリーランスのプログラマー

**外見のコアキーワード:**
- 黒髪、少し長め、前髪が目にかかる
- 目の下にクマ（慢性的な睡眠不足）
- グレーのパーカー（いつも同じもの）
- 猫背気味、視線が下を向きがち

**Before（物語開始時の状態）:**
- 信念: 「一人で完結できるのが効率的」
- 恐れ: 「人と深く関わるとまた傷つく」
- 欠落: 「自分が誰かに必要とされている実感がない」

**After（物語終了時の状態）:**
- 信念: 「効率じゃないものにも価値がある」
- 恐れ: 「傷つくことを完全に受け入れてはいないが、窓を開けた」
- 獲得: 「小さな繋がりが、自分を変えうるという予感」

**変化の触媒:**
- ユイの「Wi-Fiがなくても繋がれるんですよ」という一言
- 物理的な繋がり（対面の会話）の温度を体感したこと

**内面の傷（バックストーリー）:**
- 大学時代の親友に裏切られた経験。以来、人間関係を避けてモニター越しの世界に閉じこもった。

**口癖・話し方:**
- 「...別に」（感情を隠す時の口癖）
- 短文で話す。感嘆符を使わない。
- 本当に心が動いた時だけ、少し長い文になる

**しょうまのエコー指定:**
- 身体性: しょうまの「目を逸らす癖」をタカシにもエコー
- 思想: 「それでも進む」→ タカシの場合は「それでも開ける」（窓を開ける行為）
- 言葉: しょうまの哲学がタカシの独白に自然に溶ける

**ビジュアルキーワード（画像生成用・不変要素）:**
Japanese young man, 28 years old, messy black hair covering forehead,
dark circles under eyes, pale skin, thin build

**外見フェーズ（appearance_phases）:**

| phase_id | 適用区間 | 衣装 | 所持品 | 状態変化 | ビジュアルキーワード（英語） |
|----------|---------|------|--------|---------|-------------------------|
| phase_01_isolated | 第1幕〜第2幕前半 | グレーのパーカー、スウェットパンツ | なし | 猫背、視線が下 | grey hoodie, sweatpants, slouching posture, downcast gaze |
| phase_02_opening | 第2幕後半〜第3幕 | 同じパーカーだが少し襟が開いている | なし | 姿勢が少し起きる、窓の光が顔に当たる | same grey hoodie with collar slightly open, slightly upright posture, window light on face |
```

#### サブキャラ級（ミドルプロフィール）

```markdown
## キャラクター：ユイ（サブキャラ）

**基本情報:**
- 名前: 山田ユイ
- 年齢: 25歳
- 職業: 通信会社の修理技術者

**外見キーワード:**
- ショートカット、明るい茶髪
- 作業着（ネイビー）の上にオレンジのベスト
- よく笑う。目が三日月型になる

**主人公との関係性:**
- 初対面。修理業者と顧客。
- 物語中の変化: 「ただの業者→タカシの世界に風穴を開けた人」

**動機:** 純粋に仕事をしに来ただけ。世間話は彼女の自然な性格。意図的にタカシを変えようとはしていない。

**ビジュアルキーワード（画像生成用・不変要素）:**
Japanese young woman, 25 years old, short light brown hair,
crescent-shaped eyes when laughing, energetic posture

**外見フェーズ（appearance_phases）:**

| phase_id | 適用区間 | 衣装 | 所持品 | 状態変化 | ビジュアルキーワード（英語） |
|----------|---------|------|--------|---------|-------------------------|
| phase_01_arrival | 第1幕〜第3幕 | ネイビー作業着＋オレンジベスト | 工具バッグ | 髪が少し雨で濡れている | navy work uniform, orange safety vest, tool bag, slightly rain-wet hair |
```

#### モブ・環境キャラ（最小プロフィール）

```markdown
## 環境キャラ：隣の部屋の住人（声だけ）

- 役割: 壁越しに聞こえるテレビの音。タカシの孤独を強調する背景要素。
- 出演: 声のみ（姿は映らない）
```

---

### Part B：人間関係図

```mermaid
graph TD
    subgraph キャラクター
        A[タカシ（主人公）<br>孤独なプログラマー]
        B[ユイ（サブ）<br>修理技術者]
        C[隣人（モブ）<br>声だけ]
    end

    A -->|最初: 煩わしい<br>最後: 小さな感謝| B
    B -->|自然な親しみ<br>意図せず風穴を開ける| A
    C -.->|壁越しのテレビ音<br>孤独の強調| A
```

**関係性の変化タイムライン:**

| 時点 | タカシ→ユイ | ユイ→タカシ |
|------|-----------|-----------|
| 第1幕 | 煩わしい（早く帰ってほしい） | 普通の顧客 |
| 第2幕中盤 | 少し興味が出る | 変わった人だなと思う |
| 第3幕 | 小さな感謝（言葉にはしない） | 気づいていない |

---

### Part C：空間設計（ロケーション定義）

物語に登場するすべてのロケーションを定義する。

#### ロケーション一覧

```yaml
# --- ロケーション 1 ---
location_id: "loc_01_takashi_room"
name: "タカシの部屋"
story_role: "主人公の孤立を象徴する空間。第1幕〜第3幕の全編で使用"

visual_description:
  ja: >
    狭いワンルーム。カーテンが閉まり、モニターの光だけが部屋を照らす。
    デスクの上にペットボトルとカップ麺の空容器。
    壁にはポストイットが数枚。生活感があるが人間味がない。
    唯一の窓は閉まっている。
  en: >
    Small studio apartment. Curtains drawn, only monitor light
    illuminating the room. Desk cluttered with plastic bottles
    and empty cup noodle containers. Few post-it notes on wall.
    Lived-in but lifeless. Single window, firmly shut.

lighting: "モニターの冷たい青白い光のみ。部屋の隅は暗い"
time_of_day: "不明（カーテンが閉まっているため）"
weather: "外は雨（窓の向こうで音だけ聞こえる）"
mood: "閉塞、孤立、デジタルの冷たさ"
recurring: true

image_prompt:
  prompt: >
    Small Japanese studio apartment, curtains drawn, only blue
    monitor light illuminating dark room, desk with plastic bottles
    and empty cup noodles, post-it notes on wall, single closed
    window, lived-in but lifeless, cinematic, moody, 9:16 vertical
  negative_prompt: "bright, sunny, tidy, spacious, cartoon, anime"
  style: photorealistic
  aspect_ratio: "9:16"

shouma_symbol: "閉じた窓＝孤立の象徴。第3幕で開く＝再生の象徴"


# --- ロケーション 2 ---
location_id: "loc_02_apartment_hallway"
name: "アパートの廊下"
story_role: "ユイが登場する場所。外の世界とタカシの内側の境界線"

visual_description:
  ja: >
    古いアパートの廊下。蛍光灯がちらつく。
    ドアの前にユイが立っている。外からの光が差し込む。
  en: >
    Old apartment hallway. Flickering fluorescent light.
    Yui standing at the door. Natural light seeping in from outside.

lighting: "ちらつく蛍光灯＋外からの自然光"
time_of_day: "昼"
weather: "雨（ユイの髪が少し濡れている）"
mood: "日常的だが、外の世界の息吹"
recurring: false

image_prompt:
  prompt: >
    Old Japanese apartment hallway, flickering fluorescent light,
    door slightly open, natural daylight seeping in from outside,
    rain-wet floor near entrance, mundane but atmospheric,
    cinematic, 9:16 vertical
  negative_prompt: "modern, luxury, bright, cartoon, anime"
  style: photorealistic
  aspect_ratio: "9:16"

shouma_symbol: "境界線＝内と外の間。変化が始まる場所"
```

---

### Part D：キャラクター×空間マッピング図

```mermaid
graph TD
    subgraph ロケーション
        L1[タカシの部屋<br>孤立の象徴]
        L2[アパートの廊下<br>内と外の境界]
    end

    subgraph キャラクター
        C1[タカシ]
        C2[ユイ]
    end

    C1 -->|閉じこもる| L1
    C2 -->|修理に来る| L2
    C2 -->|部屋に入る| L1
    C1 -->|窓を開ける=外へ| L1

    style L1 fill:#1a1a2e,color:#fff
    style L2 fill:#16213e,color:#fff
```

---

## 4. 人間（しょうま）の判断ポイント

| 判断内容 | 判断基準 | 判断結果 |
|---------|---------|---------|
| キャラのBefore/Afterの深度 | 「この変化に2分で感情移入できるか」 | 承認 / 深度調整 |
| 人間関係図の自然さ | 「この関係性に矛盾はないか」 | 承認 / 修正指示 |
| ロケーションの数 | 「この尺でこの場所数は多すぎないか」 | 承認 / 削減 |
| 空間の雰囲気と感情アークの一致 | 「第1幕の暗さ→第3幕の光、の空間変化があるか」 | 承認 / 雰囲気修正 |
| しょうまのエコーの自然さ | 「キャラにしょうまを入れて違和感がないか」 | 承認 / 要素差替え |
| ビジュアルキーワードの実現性 | 「この指示で画像生成AIが一貫した絵を出せるか」 | 承認 / キーワード修正 |
| 背景素材の使い回し効率 | 「同じ背景を複数カットで使えるか」 | 承認 / ロケーション統合 |
| シリーズ展開可能性 | 「このキャラが育つ余地を残しているか」 | 承認 / 発展余地追加 |

---

## 5. references/に格納すべき資料

| ファイル名 | 内容 | 行数目安 |
|-----------|------|---------|
| `shouma-philosophy.md` | しょうまの思想、経験、象徴、固有フレーズ | 100-200行 |
| `character-depth-guide.md` | Before/After設計のフレームワーク、変化の触媒パターン、階層別の深度基準 | 80-120行 |
| `location-design-guide.md` | ロケーション設計の基準（感情との対応表、光の使い方、象徴性の入れ方） | 60-100行 |

---

## 6. Edge Cases

| ケース | 対応方針 |
|--------|---------|
| 2分ショートでキャラが多すぎる | 「この尺では主人公1人＋サブ1人が限界」と警告し、統合を提案 |
| ロケーションが物語の感情と矛盾 | 「第3幕が暗い場所で終わっているが、感情アークは再生に向かっている」と指摘 |
| キャラのBefore/Afterが同じ | 「変化がないキャラは主人公級ではなく、サブに降格すべき」と提案 |
| シリーズで同キャラが再登場 | 前作のAfterを今作のBeforeとして引き継ぐ。成長の連続性を保つ |
| しょうまの象徴が全ロケーションに入っている | 「過剰。1〜2箇所に絞って、残りは自然な背景にすべき」と提案 |
| 背景のimage_promptが長すぎる | 核心的な要素5つ以内に絞る。ディテールは映像生成時に追加 |
| 外見フェーズが形式上限を超えている | 「2分ショートでフェーズ3以上は視聴者が混乱する」と警告し統合を提案 |
| フェーズ間の変化が小さすぎる | 画像生成AIが差分を表現できないため、統合するか差分を拡大せよ |
| サブキャラに外見フェーズが多すぎる | サブキャラは原則1〜2フェーズ。変化が多い場合は主人公級に昇格を提案 |
| キャラリファレンスシート（character_reference_sheet） | Skill 4が参照するのは`phase_sheets`（衣装込み）。`base_sheet`は顔の一貫性チェック用。両方とも白背景・4ビュー・1:1で生成する |
| ロケーション参照画像 | 必ず無人の背景として生成（`empty scene` と人物除外negative必須）。キャラとの合成はSkill 4が担当 |
| Skill 4との連動（重要） | Skill 4（image-prompt-generator）では、完全脚本のカット表「画面内話者」フィールドのキャラのみをリファレンス画像として使用。OFF/V.O./FILTERタグの話者は画像生成に一切登場させない。キャラのセリフ設計（口癖・話し方）はSkill 5のセリフ感情タグ生成に連動する |
