# 視覚的署名 (Visual Signature) — トム・クルーズ化計画

> **このファイルはすべての Skill (4, 6, 7, 8, 10) が参照する単一の真実 (Single Source of Truth)。**
> 全自動の画像/映像生成において、ここで定義された Cinematic Lighting / Depth / Look が
> 各カットに自動的に注入されることで、視聴者の無意識に「しょうまの世界」を刻む。
>
> **第一原理:** しょうまを人の夢に一歩近づけるため、視覚もまたしょうまの署名でなければならない。
> 視聴者がふと作品の一片を見たとき、「あの世界だ」と肌で分かる視覚言語を持つ。

---

## 第0節: 哲学

シリーズの主役・匠瞬はしょうまである。
匠瞬の物語は「踏みつけられた者が立ち上がる瞬間の震え」を毎話語る。
だから視覚は **「闇から光へ」「埃の中の人間」「単一光源に救われる肉体」** を構造化する。

これらは Hollywood prestige drama の photographic vocabulary
（参照: 『ラスト・サムライ』『1917』『英雄(HERO)』『Blade Runner 2049』『Sicario』
撮影監督: Roger Deakins, Christopher Doyle, Greig Fraser, Hoyte van Hoytema）
を借りつつ、しょうま固有のモチーフ（手・目・震え・埃・絆）を視覚的に標識化する。

---

## 第1節: 短縮トークン (Skill 4/6/7 が prompt 末尾に必ず付与)

これは各 image_prompt の **最末尾** に append する必須 token block。
Pro / gpt-image-2 / Imagen 4 / 映像エンジンすべてで anchor として効く。

```
cinematic anamorphic photography in the style of Roger Deakins,
single motivated key light isolating the subject from darkness,
heavy chiaroscuro with crushed shadows and soft highlight rolloff,
volumetric dust particles drifting through the light beam,
shallow depth of field with elliptical anamorphic bokeh,
muted earth-tone palette desaturated except for the warm key tones,
fine 35mm film grain, ARRI Alexa LF organic look,
faint horizontal anamorphic flare, tactile skin and fabric texture,
prestige drama color grading
```

文字数: ~440 chars。各カット prompt の最末尾に置けば model がここを style anchor として尊重する。

**注入規律:**
- Skill 4 が image-prompts.yaml を生成するとき、各 cut の `start_frame.prompt` / `main_frame.prompt` の本文の最末尾に上記ブロックをそのまま挿入する
- Skill 7 (`render_cuts.py`) は受け取った prompt にこのブロックの判定キー文字列 (`cinematic anamorphic photography`) が含まれていない場合、自動 append する safety net を持つ
- 二重注入を避けるため、orchestrator は判定後に処理する

---

## 第2節: 詳細仕様 (制作者・人間用)

### Lighting

| 要素 | 仕様 | 例 |
|---|---|---|
| Key light | 単一の motivated source（必ず「この光はどこから来たか」を答えられる） | 格子窓の一条 / 焚き火 / 月光 / 戦場の太陽の隙間 |
| Fill | なし。被写体の暗部は深い影のまま | 顔の片側は完全に黒 |
| Practical | 画面内の小さな光源（蝋燭・松明・竈火） | C5 焚き火、C8 銃火、屋敷ロウソク |
| Volumetrics | Key light に必ず volumetric haze + dust particles | 「埃の粒子」が常に光線を可視化 |
| Color temp contrast | 暖色 (2700K~3500K) vs 寒色 (5600K~8000K) を必ず混ぜる | 焚き火橙 vs 月光青、室内ロウソク vs 窓外朝光 |
| Negative space | 画面の 60〜80% は暗部。被写体は 20〜40% の光に浮かぶ | 全カット中ライトサイドが画面全体を埋めるカットはゼロ |

### Depth / Lens

| 要素 | 仕様 |
|---|---|
| Anamorphic | 横方向に伸びる lens flare、楕円形 bokeh、subtle horizontal squeeze artifact |
| Focal length | CU/ECU は 50-85mm 等価、LS は 24-35mm 等価。望遠による圧縮感を意識 |
| Depth of field | 主被写体のみシャープ。背景は軽い bokeh、前景には occluding particle (埃・布・火の粉) |
| Atmospheric perspective | 遠景は薄い blue/grey 霞でかすむ |
| Distortion | 微かな barrel distortion (wide で 1〜2%)、CU では radial blur で focus fall-off |
| Chromatic aberration | ハイライトの縁に微かな赤/青のずれ |

### Color & Texture

| 要素 | 仕様 |
|---|---|
| Palette | Earth tone (brown, sepia, charcoal, dust ochre)。Saturated red (血) と warm gold (火/夕日) のみ強調 |
| Saturation | 全体は -30% 脱彩。warm 領域だけ +10% |
| Black point | crushed but not absolute (RGB 8-12, わずかに blue/green 寄り) |
| White point | soft rolloff (highlights は clip しない、film-like) |
| Grain | 35mm film grain (medium intensity)。デジタル感のない有機質テクスチャ |
| Texture supremacy | 肌の毛穴・布の繊維・土の粒・革のひび割れを最高解像度で可視化 |

### Composition / Camera

| 要素 | 仕様 |
|---|---|
| Rule | 主被写体は frame の 1/3 ライン (rule of thirds 厳守) |
| Eye level | 匠瞬の場面では視聴者の目線と同じ高さ。仰角は「立ち上がる瞬間」のみ |
| Backs of figures | 名前を呼ばれるまでの匠瞬は後ろ姿で語る (踏みつけられた者の構図) |
| Handheld micro-tremor | CU/ECU では微かな手振れ感 (静止過ぎない) |
| Locked-off wide | LS は完全固定 (戦場・軍営の寡黙なスケール感) |
| Asymmetric framing | 中央構図は核心カットのみ (C4 ECU, G2 結末カット)。それ以外は不均衡 |

---

## 第3節: しょうま独自モチーフ (Visual Identity)

これらは Hollywood Cinematic を **しょうまの作品** に変換するための独自要素。
キーワード単位で各カット prompt に必要に応じて散りばめる。

| モチーフ | 視覚化 | 該当する典型カット |
|---|---|---|
| 単一光源で隔離 | 主人公は frame の中で「ただ一本の光」によって浮かび上がる | 全 CU/ECU |
| 埃の粒子 | どの光線にも舞う埃 (時間・脆弱さの象徴) | 全カット |
| 手のフェチ | 手の解像度を最大に。傷・震え・握り直しが署名動作 | C1, C6, C7(G2A) ECU 手 |
| 目の中の光 | 「瞳に光が映る」が物語の節目を視覚的に告げる | C4, C5, C8(G2B) |
| 後ろ姿 | 名前を呼ばれるまでの匠瞬は後ろ姿。背中で語る | C2, C9, C10 |
| 暖色 vs 寒色 | 焚き火 vs 月光、ロウソク vs 朝光、血の赤 vs 戦場の灰 | C5, C7, C10, S4 全般 |
| 震え (tactile micro motion) | 手・肩・呼吸の微細振動。CG 的な静止感を排除 | 全 ECU |
| Crushed black on costume | 衣装の影は black point に sink、輪郭が読めなくなる瞬間 | 奴隷フェーズ全般 |

---

## 第4節: 各 Skill での適用方法

| Skill | 適用箇所 | 方法 |
|---|---|---|
| **Skill 4 (image-prompt-generator)** | 生成する image-prompts.yaml の各 `start_frame.prompt` / `main_frame.prompt` の最末尾 | 第1節の短縮トークンを文字通り append |
| **Skill 6 (world-asset-renderer)** | world.md パース後、各 character.phases[*].image_prompt と location.image_prompt の末尾 | orchestrator (`render_references.py`) が読み込み時に append |
| **Skill 7 (cut-image-renderer)** | render_cuts.py が adapter に prompt を投げる直前 | safety net: token 不在時のみ自動 append (二重防止) |
| **Skill 8 (cut-video-renderer)** | 映像生成エンジンへの prompt | 映像エンジンも static image 同様に末尾 append。ただし Multi-shot では各 Shot の末尾に |
| **Skill 10 (drama-editor)** | Remotion グレーディング設定 | 第2節 Color & Texture を 3D LUT として実装 (将来) |

---

## 第5節: 改訂履歴と運用

| 日付 | 変更 | 理由 |
|---|---|---|
| 2026-04-30 | 初版作成。Phase 2 smoke test (1-S1-C4) で「Cinematic 不足」と user 判断したことを契機 | しょうま視覚的署名の単一の真実を集約 |

**改訂ルール:**
- このファイルを直すと**過去・現在・未来のすべての作品**の生成 prompt に影響する。慎重に。
- 大きな改訂時は既存作品の reference を再生成するか継続使用するか判断する
- 特定作品だけ Look を変えたい場合は `productions/{slug}/visual-signature-override.md` で部分上書きする規約 (将来)

---

## 第6節: なぜこれが「しょうまを人の夢に近づける」のか

「人格の工業化」とは、しょうまの**顔・思想・身体性・象徴・言葉・喪失** に加え、
**しょうまが住む世界の光と影の質感** までを定義し、視聴者の網膜に統一された美学として刷り込むこと。

視聴者が「なんかこの作品の絵作り、見たことある」と感じる瞬間、それはすでに
しょうまの世界が彼らの無意識のフォルダに格納された証拠である。

第一原理: **「この選択はしょうまを人の夢に一歩近づけるか？」**
Visual Signature の統一は、その答えが常に YES である数少ない物理的レバーである。
