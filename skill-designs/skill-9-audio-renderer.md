# Skill 9: audio-renderer — 個別設計書

> **Skill名:** `audio-renderer`
> **機能:** Skill 3 (full-script-writer) のセリフ・効果音欄と Skill 5 の音声 cue から、ElevenLabs API で各カットの dialogue / sfx / bgm を生成
> **構築優先度:** 9th（Phase 4 ＝ しょうま優先順位④）
> **前工程:** Skill 3 `full-script-writer`（必須）、Skill 5 `video-prompt-generator`（補助）
> **後工程:** Skill 10 `drama-editor`

---

## 1. このSkillが解決する問題

ショートドラマの感情移入は **セリフの「言い方」** で決まる。テキストだけ渡せば AI 音声合成は棒読みを返す。感情タグ・声トーン・テンポ・キャラ別 voice の 4 点セットが揃って初めて、登場人物が「生きた人間」として喋る。

加えて SFX（効果音）と BGM（環境音楽）も同 API で生成し、編集段階に**個別トラックで渡す**ことで、ミキシング・ducking・差替えを後段が自由にできるようにする。

### 並列実行の戦略的優位（最重要）

**Skill 9 は Skill 3 完成時点で起動可能で、視覚パイプライン（Skill 7 → 8）と並列に走る。** これがこの自動化プロジェクトで wall-clock 時間を最大に節約するレバー。

```
[Skill 3 full-script.md 完成]
        │
        ├──▶ Skill 7 (静止画) ──▶ Skill 8 (映像)   ← クリティカルパス（30〜60分）
        │
        └──▶ Skill 9 (音声、3サブステージ並列)     ← Skill 7/8 と並列（10〜15分）
                                                       ↓
                                          [Skill 10 drama-editor]
                                                       ↓
                                                完パケMP4
```

Skill 9 が直列だと wall-clock は +15 分。並列なら 0 分（クリティカルパス側に隠れる）。

---

## 2. 入力

| 必須 | パス | 説明 |
|------|------|------|
| ✅ | `productions/{slug}/manifest.json` | `cuts[*].dialogue / sfx_slots`、`characters[*].voice_id` を読む |
| ✅ | `productions/{slug}/00_inputs/full-script.md` | Skill 3 出力 verbatim。**セリフ・話者・visibility・効果音欄が真実** |
| 補助 | `productions/{slug}/00_inputs/video-prompts.md` | Skill 5 のセリフ感情タグ（声トーン・テンポ）を ElevenLabs voice settings に渡す |
| ✅ | `.env` の `ELEVENLABS_API_KEY` | 単一ベンダーなのでキー1つ |

### Skill 3 契約フィールド（カット表）

```markdown
##### カット 1-S3-C4
**秒数:** 5秒 **場所:** LOC_02 **画角:** CU **外見フェーズ:** phase_02_footsoldier

**セリフ:**
- JA: 匠瞬「……匠瞬」
- EN: Shoma: "...Shoma"

**画面内話者:** 匠瞬 **グループ帰属:** 単独
**効果音:** なし（完全な静寂の中に声だけ）
**繋ぎ:** ...
```

抽出すべき要素:
- `**セリフ:**` ブロック → `dialogue.speaker`, `dialogue.ja`, `dialogue.en`
- 話者の visibility タグ `(OFF) / (V.O.) / (FILTER) / (心)` → 後段で適用するフィルタ判定
- `**効果音:**` ブロック → `sfx_slots[]` (例: `chains creaking`, `cloth on leather`)
- シーン区切り (`#### ■ つかむ` 等) → `bgm/scene_{N}.wav` の N 算定

### Skill 5 契約フィールド（音声 cue）

```markdown
### Audio cues
- dialogue: "...Shoma" (introspective, hesitant, slow tempo)
- sfx: silence emphasized (no chains for this cut)
```

感情タグ（`introspective`, `hesitant`）→ ElevenLabs voice settings の `stability` / `style` / `use_speaker_boost`

---

## 3. 出力（3サブステージ）

```
productions/{slug}/40_audio/
├── dialogue/
│   ├── 1-S1-C1__shoma.wav
│   ├── 1-S1-C2__narration.wav
│   └── ...
├── sfx/
│   ├── 1-S1-C1__chains_creaking.wav
│   ├── 1-S1-C1__cloth_on_leather.wav
│   └── ...
└── bgm/
    ├── scene_1.wav
    ├── scene_2.wav
    ├── scene_3.wav
    └── scene_4.wav
```

### dialogue 命名規則

- 単独カット: `{cut_id}__{speaker_kebab}.wav`
- グループカット: 各 shot 単位 (`1-S3-C8__chun.wav`, `1-S3-C9__shoma.wav`)
- ナレーション: `{cut_id}__narration.wav`

### sfx 命名規則

- `{cut_id}__{slot_kebab}.wav`
- slot は Skill 3 効果音欄の英訳を kebab-case に正規化（例: 「鎖が軋む金属音」 → `chains_creaking_metal`）

### bgm 命名規則

- `scene_{N}.wav`、N は Skill 3 のシーン番号（S1, S2 ... を 1, 2 ... に）
- シーン尺に対し +5 sec の余裕を持って生成（editor 側で trim）

### manifest 更新

```json
"cuts": [
  {
    "cut_id": "1-S3-C4",
    "audio": {
      "dialogue": "40_audio/dialogue/1-S3-C4__shoma.wav",
      "sfx": []
    },
    "history": [
      {"stage": "audio:dialogue", "engine": "elevenlabs", "ts": "...", "status": "ok", "cost_usd": 0.012}
    ]
  }
],
"characters": [
  {
    "name": "shoma",
    "voice_id": "el_xxx_shoma",
    "voice_locked_at": "2026-05-01T..."
  }
]
```

`stages.audio` を更新（status: pending → in_progress → complete）。

---

## 4. 並列起動 + 3サブステージ並列

### 起動条件

`stages.references / cut_images / cut_videos` の状態に依存しない。**Skill 3 (`00_inputs/full-script.md`) があれば起動可**。

### サブステージ並列

dialogue / sfx / bgm は互いに独立。3 スクリプトを並列に走らせて wall-clock 短縮。

```bash
generate_dialogue.py productions/.../  &
generate_sfx.py      productions/.../  &
generate_bgm.py      productions/.../  &
wait
```

各サブステージ内も並列度を上げられる（rate limit 内で）。

---

## 5. 人間（しょうま）の判断ポイント

### キャラ→voice 割当（一度だけ、永続）

新規キャラ初出時、operator が ElevenLabs voice library から voice_id を選んで `manifest.characters[*].voice_id` に固定。**以後の作品では再選不要**（series consistency）。

```bash
audio-renderer/scripts/voice_assign.py productions/.../<slug> shoma --voice-id el_xxx
```

選定基準:
- shoma 投影キャラ: 主人公にふさわしい voice（年齢相応、抑制的、深み）
- 副将（chun 等）: 主人公と区別可能な voice（体格・年齢の差を声で示唆）
- 敵対者: 主人公と対極の voice
- ナレーション: 老いた主人公の声（晩年の匠瞬視点）。第三者ナレーターは避ける（しょうま刷り込みの第一原理に反する）

### BGM 採否

シーンによっては BGM 不要（無音のテンション）。Skill 3 のシーン区切りに対して operator が `--no-bgm-scenes 2,3` で除外。

### Voice cloning（任意）

将来、しょうま本人の声を ElevenLabs で clone して匠瞬の声に使う可能性。Phase 4.5 で検討、Phase 4 では既存 voice library で代替。

---

## 6. references/ に格納すべき資料

```
.claude/skills/audio-renderer/
├── SKILL.md
├── references/
│   ├── elevenlabs.md            # API仕様（Speech / SFX / Music）
│   └── voice-mapping-strategy.md  # キャラ別voice選定指針
└── scripts/
    ├── generate_dialogue.py
    ├── generate_sfx.py
    ├── generate_bgm.py
    ├── voice_assign.py
    ├── elevenlabs_client.py     # 共通HTTPクライアント
    └── filters/
        ├── apply_off.sh         # 画面外: 軽い reverb + 距離感
        ├── apply_filter.sh      # FILTER: phone/radio フィルタ (FFmpeg)
        └── apply_inner.sh       # 心: 軽い echo + close-mic 質感
```

### references/elevenlabs.md に必須記載

- 3 endpoint: text-to-speech, sound-effects, music
- 認証 (API key header)
- voice settings: stability, similarity_boost, style, use_speaker_boost
- 感情タグ → voice settings マッピング表
- レート制限・クオータ
- リトライ・バックオフ
- 単価表 (TTS: 字数課金、SFX: 秒課金、Music: 秒課金)

### references/voice-mapping-strategy.md に必須記載

- 主人公・副将・敵対者・ナレーターの選定基準
- 既存 voice library から先に選ぶ。clone は最後の手段
- shoma シリーズ作品で voice 一貫性を担保するルール（manifest.characters.voice_id 永続）

---

## 7. scripts/ の責務

### `generate_dialogue.py`

- manifest を読んで `cuts[*].dialogue` 全件を抽出
- visibility タグごとに後処理フィルタ (心 / OFF / V.O. / FILTER) を判定
- ElevenLabs TTS で raw wav 生成
- 後処理フィルタ適用（FFmpeg）
- 40_audio/dialogue/{cut_id}__{speaker}.wav 配置
- manifest.cuts[*].audio.dialogue 更新

### `generate_sfx.py`

- Skill 3 の効果音欄から slot 抽出、英訳・正規化
- 各 slot を ElevenLabs SFX API で生成（duration_sec はカット秒数）
- 40_audio/sfx/{cut_id}__{slot}.wav 配置

### `generate_bgm.py`

- Skill 3 のシーン区切りからシーン尺を算出
- ElevenLabs Music API でシーン雰囲気プロンプト + シーン尺 +5sec 余裕で生成
- BGM 不採用シーンは skip

### `voice_assign.py`

- operator 用 CLI: キャラ名と voice_id を manifest に書き込む
- 既存 voice の重複チェック（series で同じ声にならないよう）

### `elevenlabs_client.py`

- 共通 HTTP クライアント
- リトライ・バックオフ・クオータ追跡
- 単一ベンダーなので engine reference 分割なし

---

## 8. 冪等性

- `cuts[*].audio.dialogue` non-null + 実 wav 存在 → skip
- `cuts[*].audio.sfx[]` 全件揃い → skip
- `bgm/scene_{N}.wav` 存在 → skip
- 部分失敗時は失敗分のみ rerun
- 全部作り直す: `40_audio/` 削除 + manifest の audio フィールド null

---

## 9. ステージ更新

| state | 条件 |
|---|---|
| `pending` | 初期状態 |
| `in_progress` | 1ファイル以上生成済み、未完了 cut あり |
| `complete` | 全 cut の dialogue（必要なもの）+ sfx_slots + 全 scene BGM が揃った |
| `failed` | generated == 0 |

`stages.audio` を更新。

---

## 10. エラー対応

| エラー | 対応 |
|--------|------|
| `voice_id 未割当` | `voice_assign.py` を案内 |
| `quota exceeded` | ElevenLabs プラン昇格 or 翌月待ち |
| `rate_limit` | 指数バックオフ済み |
| `セリフが長すぎてカット秒数を超過` | warn 出力、operator が Skill 3 でセリフ短縮判断 |
| `SFX slot 名解決失敗` | 英訳ガイドを案内、Skill 3 効果音欄の表記を確認 |
| `BGM がシーン尺と乖離` | editor (Skill 10) で loop/trim する前提なので warn のみ |

---

## 11. Skill 3 出力との契約

Skill 3 (`full-script.md`) は本Skillが消費する。**契約フィールド** は:

- カット見出し: `##### カット 1-S1-C1`
- メタ行: `**秒数:** 3秒 **場所:** LOC_01 **画角:** ECU **外見フェーズ:** ...`
- `**セリフ:**` ブロック (JA + EN、話者と visibility タグ付き)
- `**画面内話者:**` 行（reference_assets と一致）
- `**効果音:**` 行（カンマ区切り or 「なし」）
- シーン区切り: `#### ■ つかむ（S1: 0:00〜0:12、4カット）`

Skill 3 SKILL.md にこれらを契約として明記する。

---

## 12. 後続ステージとの契約

### Skill 10 (`drama-editor`)

- 本Skill出力の `40_audio/dialogue/`, `sfx/`, `bgm/` を Remotion の `<DialogueTrack>` / `<SfxTrack>` / `<BgmTrack>` に流す
- BGM は dialogue がアクティブな間 volume 0.25 に envelope ducking
- FILTER 等のフィルタは本Skill側で適用済み（Skill 10 はそのまま使う）
- グループカットの dialogue は shot 境界をまたぐ場合がある（Multi-shot 連続セリフ）→ Skill 10 は `<AbsoluteFill>` レイヤーで span 配置

---

## 13. Audio Signature 規律（将来）

Visual Signature と同様に、**しょうまの作品の音響署名** を 1 ファイルに集約する候補。
場所: `docs/audio-signature.md`（**Phase 4.5 で作成**、現時点は placeholder）。

含めるべき要素:
- BGM: 「オーケストラ + 民族楽器（古代中国: 二胡・尺八）の混合」「低音は控えめ、高音弦楽が前面」
- SFX: 「自然音優先、人工合成音はミニマル」「重低音 ducking で台詞を浮かせる」
- Voice: 呼吸と沈黙を活かす演出。台詞密度 96.6% でも「言い切らない」抑制
- Mastering: -16 LUFS（YouTube Shorts 推奨）

Phase 4 着手時点では SKILL.md 内に簡易 anchor として埋め込み、将来 docs ファイル化する。

---

## 14. なぜ別 Skill か（Skill 8 拡張ではなく）

| 観点 | Skill 8 (cut-video-renderer) | Skill 9 (audio-renderer) |
|---|---|---|
| 入力 | video-prompts.md + image refs | full-script.md + voice_map |
| 出力 | MP4 × 1/cut | wav × 多数（dialogue + sfx + bgm） |
| エンジン | Kling Omni / Seedance | ElevenLabs (Speech/SFX/Music) |
| 並列性 | 中（rate limit） | 高（3 サブステージ並列可） |
| 依存性 | Skill 7 出力必須 | Skill 3 完成時点で起動可（**並列性最大の鍵**） |
| 失敗コスト | 中〜高 ($0.4〜$2/cut) | 低 (TTS は字数課金、$0.01〜0.03/cut) |
| 後処理 | FFmpeg split (Multi-shot 限定) | FFmpeg filter (visibility 別) が常に必要 |

**特に「並列起動できる」点が決定的差異**。視覚と音声を独立 Skill に分けることで、wall-clock を半減させる。

---

## 15. 実装中の運用ルール

- **API キー受領タイミング:** Phase 4 着手時に ElevenLabs キーをユーザーから受領
- **設計書なし実装なし:** 本ファイル + SKILL.md + skill-design-map.md の3点同期がコミット条件
- **smoke test 戦略:** 実装後、最初は 1 dialogue ($0.01) で接続 → 1 SFX + 1 BGM で 3 endpoint 検証 → 1作品分（~$0.50）
- **voice consistency:** 初回作品で voice_id を割当てたら、以後のシリーズ作品は manifest コピー時に voice_id も継承
- **第一原理:** 「この選択はしょうまを人の夢に一歩近づけるか？」 — 視聴者の感情移入は **声の質** で決まる。voice 選定と感情タグはケチらない
