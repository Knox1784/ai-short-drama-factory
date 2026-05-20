# 大将軍の初陣 第1話 — World Design (Skill 2.5 出力フォーマット)

> 元ドキュメント: `大将軍の初陣　〜物語制作概要.md`（全10話の概要）
> 抽出: 第1話「犬」で使用するキャラ＋ロケーションのみ
> 形式: 縦型ショートドラマ 9:16

---

## キャラクター: 匠瞬 (Shoma)

主人公。第1話＝16歳の奴隷。貴族の屋敷で「犬」と呼ばれ、主人の借金の肩代わりとして戦場に売られる。

```yaml
character:
  name: shoma
  display_name: "匠瞬"
  # face_refs: しょうま本人の顔写真（実在素材）。匠瞬の顔は完全にしょうまと一致させる。
  # 第一原理「しょうまを人の無意識に刷り込む」ため、主人公の顔そのものをしょうまにする。
  # 注意: face_refs を入れる場合、テキストプロンプトに顔・表情・髪・目・瞳・眉・肌の記述を入れない（モデルが迷うため）。
  #       身体・服・小道具・構図・ライティング・スタイルのみを記述する。
  face_refs:
    - 10_references/source_faces/shoma_front_01.jpeg
    - 10_references/source_faces/shoma_3q_01.jpeg
    - 10_references/source_faces/shoma_profile_01.jpeg
    - 10_references/source_faces/shoma_front_chest_up.jpeg
    - 10_references/source_faces/shoma_3q_upward.jpeg
    - 10_references/source_faces/shoma_profile_smile_chest_up.jpeg
  # visual_keywords は意図的に空（face_refs があるので顔・容姿はテキストで記述しない方針）
  phases:
    - phase_id: phase_01_slave
      # 衣装フェーズ：擦り切れた麻のローブ。顔は face_refs から継承（テキストで顔記述なし）
      image_prompt:
        prompt: |
          Three-view turnaround costume reference sheet (front, three-quarter, side profile),
          full body standing pose, wearing a long worn hemp robe in earth-tone brown
          with travel patches and creases, robe fully covering arms and torso,
          cinched at the waist with hemp rope, knee-length tunic layered over loose
          ankle-length trousers, cloth foot wrappings,
          plain neutral grey studio backdrop, even soft film lighting,
          period-accurate Qin dynasty wardrobe, photorealistic, cinematic film still,
          professional costume photography
        negative_prompt: "anime, cartoon, illustration, painting, multiple people, color background, text, watermark, nudity, modern clothing"
        style: photorealistic
        aspect_ratio: "1:1"

    - phase_id: phase_02_footsoldier
      # 戦士フェーズ：歩兵の装備。顔は face_refs から継承（テキストで顔記述なし）
      image_prompt:
        prompt: |
          Three-view turnaround costume reference sheet (front, three-quarter, side profile),
          full body standing pose as an ancient Chinese foot soldier,
          wearing worn leather infantry armor over an inner hemp tunic, leather wrist wraps,
          straw sandals, holding a rusty straight iron sword in the right hand,
          plain neutral grey studio backdrop, even soft lighting,
          period-accurate Qin dynasty foot soldier wardrobe,
          photorealistic, cinematic, character reference sheet style
        negative_prompt: "anime, cartoon, illustration, painting, multiple people, color background, text, watermark, modern clothing"
        style: photorealistic
        aspect_ratio: "1:1"
```

---

## キャラクター: 春 (Chun)

副将。第1話で匠瞬の隣に座り、初めて名前で呼んだ男。

```yaml
character:
  name: chun
  display_name: "春"
  visual_keywords:
    - large burly East Asian male
    - broad shoulders
    - round gentle eyes
    - thick eyebrows
    - big calloused hands
    - warm weathered face
  phases:
    - phase_id: phase_01_chun_young
      image_prompt:
        prompt: |
          A young burly East Asian male soldier in ancient China, around 18 years old,
          large frame with broad shoulders, round gentle eyes with thick eyebrows,
          worn leather armor transitioning to iron, large battle axe on shoulder,
          warm weathered face, big calloused hands, youthful vigor in stance,
          three-view turnaround sheet (front, 3/4, side profile),
          plain neutral grey studio background, full body, even soft lighting,
          hyperrealistic, photorealistic, cinematic, character reference sheet style
        negative_prompt: "anime, cartoon, illustration, multiple people, color background, text, watermark, modern clothing"
        style: photorealistic
        aspect_ratio: "1:1"
```

---

## ロケーション: LOC_01 貴族の屋敷（奴隷部屋）

匠瞬の原点。人間性を剥奪された場所。第1話冒頭で使用。

```yaml
location:
  loc_id: loc_01_slave_quarters
  image_prompt:
    prompt: |
      Empty scene of ancient Chinese slave quarters in a noble's mansion,
      dark stone walls with iron chains, thin beam of natural light through a small barred window,
      earthen floor scattered with straw, oppressive and suffocating atmosphere,
      no people, no characters,
      hyperrealistic, photorealistic, cinematic lighting, 9:16 vertical
    negative_prompt: "people, characters, figures, human, person, bright colors, modern elements, anime, cartoon"
    style: photorealistic
    aspect_ratio: "9:16"
```

---

## ロケーション: LOC_02 軍営・初陣前夜の焚き火

春と匠瞬が出会い名前を呼ばれる場所。第1話で名前を獲得する象徴的空間。

```yaml
location:
  loc_id: loc_02_camp_night
  image_prompt:
    prompt: |
      Empty scene of ancient Chinese military camp at night,
      single campfire emitting warm orange glow against dark barren plains,
      faint banners and silhouettes of tents in the background,
      atmosphere of unease and quiet warmth,
      no people, no figures,
      hyperrealistic, photorealistic, cinematic lighting, 9:16 vertical
    negative_prompt: "people, characters, figures, human, person, bright daylight, modern tents, anime, cartoon"
    style: photorealistic
    aspect_ratio: "9:16"
```

---

## ロケーション: LOC_03 平原の戦場

初陣の戦場。第1話第2幕〜第3幕で使用。

```yaml
location:
  loc_id: loc_03_battlefield_plains
  image_prompt:
    prompt: |
      Empty scene of vast ancient Chinese battlefield on barren plains,
      military banners scattered in dust clouds, yellow-brown earth with sparse dry grass,
      overcast sky with dim grey light, atmosphere of tension and desolation,
      no people, no figures,
      hyperrealistic, photorealistic, cinematic lighting, 9:16 vertical
    negative_prompt: "people, characters, figures, human, person, green lush grass, modern weapons, anime, cartoon"
    style: photorealistic
    aspect_ratio: "9:16"
```

---

## メモ

- 第1話で必要なキャラ: shoma (phase_01_slave, phase_02_footsoldier), chun (phase_01_chun_young)
- 第1話で必要なロケ: LOC_01, LOC_02, LOC_03
- 計 6枚の参照画像
- 推定コスト: gpt-image-2 medium で ~$0.30
