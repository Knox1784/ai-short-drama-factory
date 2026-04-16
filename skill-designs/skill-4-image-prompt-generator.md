# Skill 4: image-prompt-generator — 個別設計書

> **Skill名:** `image-prompt-generator`
> **機能:** 完全脚本のカットごとに、画像生成AI用のYAMLプロンプトを出力（開始フレーム＋メインフレーム＋背景）
> **構築優先度:** 5th（Skill 3の完全脚本がないと動かない）
> **前工程:** Skill 3 `full-script-writer`、Skill 2.5 `world-designer`
> **後工程:** Skill 5 `video-prompt-generator`（映像生成プロンプト）

---

## 1. このSkillが解決する問題

完全脚本のカットごとに、画像生成AIへの入力プロンプトを自動生成する。

最大のポイント：**映像生成AIは「静止画→動画」変換で動く。** つまり各カットに対して最低2枚の静止画（開始フレーム＋メインフレーム）が必要。さらに、背景・環境の参照画像も別途必要。

このSkillは **3種類の画像プロンプト** を各カットに対して出力する：
1. `start_frame` — カットの最初の絵（映像生成AIの入力画像①）
2. `main_frame` — カットの核となる絵（映像生成AIの入力画像②/参照）
3. `environment` — 背景・環境の絵（映像生成AIの環境参照）

### リファレンス画像前提の設計原則

**このSkillは以下の前提で設計されている：**

1. **Skill 2.5で定義したキャラクター・空間からリファレンス画像が事前に生成済みである**
   - キャラクターリファレンスシート（三面図/六面図）：フェーズごとに生成
   - 空間リファレンス画像：ロケーションごとに生成
2. **カットごとの画像生成時に、そのリファレンス画像を参照素材として画像生成AIに同時入力する**
3. **つまり画像生成AIは「キャラがどんな顔か」「部屋がどんな見た目か」を画像で既に知っている**

したがって、プロンプトのテキスト部分でキャラの容姿や空間の見た目を再記述する必要はない。代わりにタグ参照（`<<<character:名前:phase_id>>>` `<<<location:location_id>>>`）で素材を指定し、テキスト部分にはそのカット固有の差分情報のみを記述する。

**テキストに書くもの（カット固有の差分）:**
- ポーズ・動作
- 表情・感情
- 構図（キャラと空間の位置関係、キャラ間の距離感・向き）
- カメラアングル・画角・被写界深度
- 光の差分（リファレンスと異なる場合のみ）
- スタイル・アスペクト比

**テキストに書かないもの（タグが担う）:**
- キャラの顔・体型・髪（リファレンス画像で伝達済み）
- キャラの衣装・所持品（フェーズ別リファレンス画像で伝達済み）
- 背景の基本構造・家具・小道具（ロケーションリファレンス画像で伝達済み）
- 背景の基本的な光・雰囲気（ロケーションリファレンス画像で伝達済み）

**なぜ再記述してはいけないか：**
- テキスト記述とリファレンス画像が微妙にズレると、画像生成AIが混乱して中間的な出力を返す
- プロンプトのトークンをキャラ・背景の描写で消費し、本当に伝えるべき情報（ポーズ・構図・光の変化）に割ける余地が減る

---

## 2. 入力

| 項目 | 必須/任意 | 形式 | ソース |
|------|----------|------|--------|
| 完全脚本 | 必須 | テキスト | Skill 3の出力（カット表、各カットのphase_id含む） |
| キャラリファレンス画像一覧 | 必須 | 画像パス | Skill 2.5から生成済みのキャラ画像（フェーズ別リファレンスシート） |
| 空間リファレンス画像一覧 | 必須 | 画像パス | Skill 2.5から生成済みのロケーション画像 |
| キャラのappearance_phases | 必須 | テキスト | Skill 2.5 Part A（タグ名とphase_idの紐づけ用） |
| ロケーション定義 | 必須 | YAML | Skill 2.5 Part C（タグ名とlocation_idの紐づけ用） |
| スタイル指定 | 任意 | 選択式 | photorealistic / semi-realistic / anime（デフォルト: photorealistic） |

キャラリファレンス画像・空間リファレンス画像がない場合、「リファレンス画像が未生成です。Skill 2.5からリファレンス画像を先に生成してください」と警告して停止せよ。

---

## 3. 出力

**出力形式：YAML（全カット分を1ファイルにまとめる）**

ツール名は含めない（ツールの選択はオペレーターが判断）。

### 出力例（タグ参照方式）

```yaml
# ========================================
# 画像プロンプト一覧
# 作品: 雨の日のWi-Fi
# 総カット数: 16
# スタイル: photorealistic
# アスペクト比: 9:16（縦型ショートドラマ）
# ========================================

# --- カット C01 ---
- cut_number: "C01"
  scene: "暗い部屋。タカシがモニターを見つめる"
  duration_sec: 3
  camera_angle: "CU（顔アップ）"
  phase_id: "phase_01_isolated"

  reference_assets:
    characters:
      - tag: "<<<character:takashi:phase_01_isolated>>>"
        file: "ref_takashi_phase01.png"
    location:
      tag: "<<<location:loc_01_takashi_room>>>"
      file: "ref_loc01_takashi_room.png"

  start_frame:
    prompt: >
      <<<character:takashi:phase_01_isolated>>> <<<location:loc_01_takashi_room>>>
      staring at screen with blank expression, slouching forward,
      center frame close-up, shallow depth of field,
      photorealistic, cinematic, 9:16 vertical
    negative_prompt: "bright room, smiling, cartoon, anime, daylight"
    style: photorealistic
    aspect_ratio: "9:16"

  main_frame:
    prompt: >
      <<<character:takashi:phase_01_isolated>>> <<<location:loc_01_takashi_room>>>
      slight frown appears, eyes narrowing in frustration,
      same center frame close-up, monitor light flickers,
      photorealistic, cinematic, 9:16 vertical
    negative_prompt: "bright room, smiling, cartoon, anime, daylight"
    style: photorealistic
    aspect_ratio: "9:16"

  environment:
    source: "loc_01_takashi_room"
    reuse_from: null  # 初出
    light_override: null  # リファレンス通り

  notes: "第1幕冒頭。孤独の視覚的確立。モニター光のみ"


# --- カット C02 ---
- cut_number: "C02"
  scene: "Wi-Fiアイコンが消える（インサートショット）"
  duration_sec: 3
  camera_angle: "INSERT"
  phase_id: null

  reference_assets:
    characters: []
    location:
      tag: null
      file: null

  start_frame:
    prompt: >
      Close-up of laptop screen showing Wi-Fi connection icon,
      signal bars full, dark background, blue monitor glow,
      photorealistic, UI screenshot style, 9:16 vertical
    negative_prompt: "person, hand, bright room, cartoon"
    style: photorealistic
    aspect_ratio: "9:16"

  main_frame:
    prompt: >
      Same laptop screen, Wi-Fi icon disconnected,
      red X mark on signal bars, monitor glow dimming slightly,
      photorealistic, 9:16 vertical
    negative_prompt: "person, hand, bright room, cartoon"
    style: photorealistic
    aspect_ratio: "9:16"

  environment:
    source: null
    reuse_from: null
    light_override: null

  notes: "画面のみのインサート。キャラ不在。タグ参照なし"


# --- カット C05 ---
- cut_number: "C05"
  scene: "ユイが廊下に立っている"
  duration_sec: 4
  camera_angle: "MS（ミドルショット）"
  phase_id: "phase_01_arrival"

  reference_assets:
    characters:
      - tag: "<<<character:yui:phase_01_arrival>>>"
        file: "ref_yui_phase01.png"
    location:
      tag: "<<<location:loc_02_apartment_hallway>>>"
      file: "ref_loc02_hallway.png"

  start_frame:
    prompt: >
      <<<character:yui:phase_01_arrival>>> <<<location:loc_02_apartment_hallway>>>
      standing at apartment door, cheerful expression,
      medium shot, character positioned right of frame,
      door visible at left, photorealistic, cinematic, 9:16 vertical
    negative_prompt: "dark expression, frowning, cartoon, anime"
    style: photorealistic
    aspect_ratio: "9:16"

  main_frame:
    prompt: >
      <<<character:yui:phase_01_arrival>>> <<<location:loc_02_apartment_hallway>>>
      stepping through doorway into dark apartment,
      contrast between bright hallway behind her and dark room ahead,
      cheerful expression meeting darkness, medium shot,
      photorealistic, cinematic, 9:16 vertical
    negative_prompt: "dark expression, cartoon, anime"
    style: photorealistic
    aspect_ratio: "9:16"

  environment:
    source: "loc_02_apartment_hallway"
    reuse_from: null  # 初出
    light_override: null  # リファレンス通り

  notes: "ユイの初登場。明るさ＝外の世界。タカシの暗い部屋との対比"
```

### 出力末尾のサマリー

```yaml
# ========================================
# サマリー
# ========================================
summary:
  total_cuts: 16
  images_to_generate:
    start_frames: 16
    main_frames: 16
    environments: 12  # 一部カットはenvironment不要
    total: 44
  characters_used:
    - name: "タカシ"
      ref: "char_takashi_v1.png"
      appears_in: ["C01", "C03", "C04", "C06", "C08", "C09", "C11", "C12", "C14", "C15", "C16"]
    - name: "ユイ"
      ref: "char_yui_v1.png"
      appears_in: ["C05", "C07", "C08", "C09", "C10", "C11", "C12", "C13"]
  locations_used:
    - id: "loc_01_takashi_room"
      name: "タカシの部屋"
      used_in: ["C01", "C02", "C03", "C04", "C06", "C07", "C08", "C09", "C10", "C11", "C12", "C14", "C15", "C16"]
    - id: "loc_02_apartment_hallway"
      name: "アパートの廊下"
      used_in: ["C05", "C13"]
```

---

## 4. 人間の判断ポイント

| 判断内容 | 判断基準 | タイミング |
|---------|---------|-----------|
| プロンプトの具体性 | 「この指示で画像生成AIが意図通りの絵を出すか」 | YAML確認時 |
| キャラ一貫性 | 「同じキャラが別カットでもブレないか」 | 生成後の画像確認時 |
| 世界観の統一 | 「色調、照明、雰囲気がシリーズとして統一されているか」 | 生成後の画像確認時 |
| 背景の使い回し効率 | 「同じロケーションのenvironmentは1回だけ生成すればOKか」 | YAML確認時 |

---

## 5. references/に格納すべき資料

| ファイル名 | 内容 | 行数目安 |
|-----------|------|---------|
| `image-prompt-best-practices.md` | プロンプトの書き方ガイド（具体性のレベル、ネガティブプロンプトのパターン、スタイル指定の語彙集） | 100-150行 |

---

## 6. Edge Cases

| ケース | 対応方針 |
|--------|---------|
| 同じキャラが異なるカットで服装が変わる | `<<<character:名前:新phase_id>>>` に切替。テキストでの衣装再記述は不要 |
| インサートショット（物のアップ） | reference_assetsを空に、environmentのsourceをnullに |
| 暗いシーンで顔が見えない | カット固有部分に「rim light on face edges」「subtle backlight」を追加 |
| 同一ロケーションの背景が何度も出る | `reuse_from` で初出カット番号を参照。light_overrideで差分のみ記述 |
| プロンプトが長すぎる | タグ参照方式ならテキスト部分は短いはず。それでも長い場合はnotesに移動 |
| リファレンス画像が未生成 | 「Skill 2.5からリファレンス画像を先に生成してください」と警告して停止 |
| プロンプト内でキャラの容姿や背景を再記述している | 即座に削除しタグ参照に置換。リファレンス画像との矛盾を防ぐ |
| 複数キャラが同一カットに登場 | reference_assets.charactersに複数タグを列挙。構図（位置関係・距離・向き）をテキストで明示 |
| 話者が画面外（OFF/V.O./FILTER） | `reference_assets.characters` に含めない。プロンプトに書かない。カット表の「画面内話者」のみを採用。詳細はSKILL.md本体の「画面外話者の取り扱い」節を参照 |
| 画面内話者ゼロの完全オフ声カット | reference_assets.charactersを空配列、environmentとinsert対象物のみ描写 |
| グループカット（Group G[N]）のサブカット | 各サブカット（A/B/C）ごとに画像生成。Shotごとに可視性タグが異なる場合、それぞれで話者の画面内/画面外を切り替える |
