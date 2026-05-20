# AIショートドラマ量産工場 — 下流自動化プロジェクト 実装計画

## Context

### このプロジェクトの目的（思い出すべきこと）

「**トム・クルーズ化計画　AIショートドラマ量産工場**」は、しょうまの顔・思想・身体性・象徴・言葉・喪失を視聴者の無意識に刷り込むための量産機構である。コンテンツ事業ではなく**人格の工業化**。すべての判断は「この選択はしょうまを人の夢に一歩近づけるか？」に帰着する。`ai-short-drama-factory-brain.md`第0節参照。

### 現状（prompt-only）

`.claude/skills/`配下に6つのClaude Skillが既に存在し、ネタ→プロット→キャラ/空間→完全脚本→画像プロンプトYAML→映像プロンプトMarkdownまで生成できる。**ただしすべてプロンプト出力に留まる。** 画像/映像/音声生成APIは呼んでおらず、編集も手動。`brain.md`§5.3-5.4にある「完全自律版」の構想だけがあり、コードはゼロ。

### 今回ゴール

しょうまが指定した5段階優先順位で、**Skill 5の出力以降を完パケMP4まで自動化**する：

1. キャラ三面図／場面／空間の**素材画像生成**（Nanobanana Pro + gpt-image-2）
2. 素材を入力に**カットごとの静止画生成**（同エンジン群）
3. 静止画を入力に**カットごとの映像生成**（Kling Omni + Seedance）
4. シーン/カットごとの**音声・SFX・BGM生成**（ElevenLabs全部）
5. **編集→縦型ショート完パケ**（Remotionベース、JA/EN字幕は実行時指定で柔軟）

完パケMP4は既存の global `youtube-uploader` skill に渡してアップロードまで自動化する。

### 設計方針（ユーザー判断済み）

- ビルド順は**しょうま指定の優先順位（1→2→3→4→5）通り**。エージェントが推奨した「価値出る順への逆転」は採用しない。
- 多エンジン対応のステージ（画像・映像）は **`references/<engine>.md` ＋ `scripts/engines/<engine>.py` のペアで分割**。SKILL.mdは engine-agnostic。エンジン入れ替えが容易。
- APIキーは「必要になるタイミングで都度ユーザーが伝える」運用。Phase毎に未取得キーは手動フォールバック設計。
- 字幕は実行時指定（JA only / JA+EN / EN only / SRTサイドカーのみ）に**柔軟対応**。
- **Skill追加・改修時は必ず `skill-designs/skill-N-*.md`（人間用ブループリント）と `.claude/skills/*/SKILL.md`（実装）の両方を同期更新**する。設計書なし実装なしを禁止。
- **Skill命名は `-generator`(設計/プロンプト出力) ↔ `-renderer`(API実行/アセット生成) の親子ペア**で統一する。設計と実行を分離する理由：実行モデル(ルール vs Pythonスクリプト)・ライフサイクル(プロンプト安定 vs API頻繁変更)・失敗コスト(無料リトライ vs 課金)が根本的に違うため。
- **計画書の決定版は本ファイルに加え、プロジェクト内 `docs/automation-plan.md` にも複製**してコンテキスト切れに備える（後述 Phase 0 で実施）。

### 決定版ドキュメントの保存場所（コンテキスト切れ対策）

本計画書は実行中プロセス外（`~/.claude/plans/`）にあり、新セッションでは参照できない。Phase 0 着手時に**プロジェクト内 `docs/automation-plan.md` へ複製**し、以後はそちらを正本として運用する。アーキテクチャ・フォルダ規則・manifestスキーマ・運用手順はすべて本計画書1本に集約する（複数ファイルに分割しない）。

---

## ファイルシステム設計（スケーラブルな作品蓄積構造）

### スケール想定

- **目標規模:** Phase 4以降（`brain.md`§1.3）で**月産100本**。年産1,200本想定。
- **1作品あたり概算ストレージ:** 参照画像 ~30MB / カット静止画 ~180MB / カット映像 ~1.8GB / 音声 ~50MB / 完パケ ~100MB / proxy・Remotion中間 ~200MB → **約2.4GB/作品**。
- **月100本 × 12ヶ月 = 年間 ~3TB**。ローカルディスクには収まらない前提で設計する。

### ディレクトリ構造（年月パーティション）

```
プロジェクトルート/
├── productions/
│   ├── 2026/
│   │   ├── 04/
│   │   │   ├── 2026-04-27-daishogun-ep01/   ← 1作品 = 1ディレクトリ
│   │   │   │   ├── manifest.json            ← 作品の単一の真実 (state machine)
│   │   │   │   ├── 00_inputs/               ← 上流Skill出力のスナップショット
│   │   │   │   │   ├── world.md             Skill 2.5 verbatim
│   │   │   │   │   ├── full-script.md       Skill 3 verbatim
│   │   │   │   │   ├── image-prompts.yaml   Skill 4 verbatim
│   │   │   │   │   └── video-prompts.md     Skill 5 verbatim
│   │   │   │   ├── 10_references/           Stage 1 出力
│   │   │   │   │   ├── characters/{name}__{phase_id}.png       1:1 三面図
│   │   │   │   │   └── locations/{loc_id}.png                  9:16 空間
│   │   │   │   ├── 20_cut_images/{cut_id}/  Stage 2 出力
│   │   │   │   │   ├── start_frame.png
│   │   │   │   │   └── main_frame.png
│   │   │   │   ├── 30_cut_videos/           Stage 3 出力
│   │   │   │   │   ├── {cut_id}.mp4         単独カット
│   │   │   │   │   ├── {group_id}__raw.mp4  Multi-shot 生 (Kling)
│   │   │   │   │   └── {group_id}__shotA/B/C.mp4   splitted 後
│   │   │   │   ├── 40_audio/                Stage 4 出力（並列ステージ）
│   │   │   │   │   ├── dialogue/{cut_id}__{speaker}.wav
│   │   │   │   │   ├── sfx/{cut_id}__{slot}.wav
│   │   │   │   │   └── bgm/scene_{N}.wav
│   │   │   │   ├── 50_edit/                 Stage 5 作業ディレクトリ
│   │   │   │   │   ├── timeline.json        Remotionへ渡すprops
│   │   │   │   │   ├── subtitles.{ja|en}.srt   言語別サイドカー
│   │   │   │   │   └── proxies/             プレビュー用低解像度MP4
│   │   │   │   └── 90_final/{slug}.mp4      1080×1920 H.264 — uploader入力
│   │   │   └── 2026-04-29-other-show-ep01/
│   │   └── 05/
│   └── 2027/
│       └── ...
├── docs/
│   └── automation-plan.md                   ← 本計画書の複製（git管理、決定版）
├── lib/
│   └── manifest.py                          全Skill共有: load/save_atomic/mark/is_done
├── scripts/
│   ├── new_production.sh                    {YYYY/MM/slug} スキャフォルダ作成
│   └── run_pipeline.py                      Phase 6で追加: 全ステージ自動駆動
├── skill-designs/                           ← 既存。新Skillの設計書を追記する
│   ├── skill-design-map.md                  ← 全Skill連携マップ（要更新）
│   ├── skill-1〜5-*.md                      ← 既存
│   ├── skill-6-world-asset-renderer.md ← 新規
│   ├── skill-7-cut-image-renderer.md       ← 新規
│   ├── skill-8-cut-video-renderer.md       ← 新規
│   ├── skill-9-audio-renderer.md           ← 新規
│   └── skill-10-drama-editor.md             ← 新規
└── .env                                     APIキー (要 .gitignore追記)
```

### 命名規則

- **作品 slug:** `{YYYY-MM-DD}-{kebab-case-title}-{epXX|oneshot}` 例: `2026-04-27-daishogun-ep01`。日付プレフィックスで並べ替え可、シリーズ作品は `epXX` で連番。
- **キャラ名:** kebab-case の英数 (`shoma`, `yui`, `takashi`)。日本語キャラ名は manifest 内 display_name として保持。
- **phase_id:** `phase_NN_descriptor` 例: `phase_01_isolated`, `phase_02_awakening`。
- **loc_id:** `loc_NN_descriptor` 例: `loc_01_takashi_room`, `loc_02_hallway`。
- **cut_id:** Skill 3 出力の表記そのまま (`1-S1-C01` = 第1話・シーン1・カット01)。
- **group_id:** `G1`, `G2` ... Skill 3 が宣言したまま。

### 横断検索とインデックス

初期は `find productions -name manifest.json` + jq で十分。作品数が増えて検索が遅くなった段階で `scripts/reindex.py` + `_index.json` を追加する（**Phase 0 では作らない**）。

### Retention / アーカイブポリシー

- **永続保持（再ビルドの種）:** `manifest.json`, `00_inputs/`, `90_final/`
- **削除候補（30日後）:** `30_cut_videos/`, `50_edit/proxies/`（重い中間アセット）
- **アーカイブ（60日後）:** 残った全部を外部ストレージへ移動。`scripts/archive.py` は**Phase 5 で初めて作る**（実需が出てから）。
- **再生成:** `manifest.json` + `00_inputs/` さえあれば全 Stage を再実行可（冪等性前提）。
- **git 管理対象:** `docs/`, `skill-designs/`, `.claude/skills/`, `lib/`, `scripts/`, `manifest.json`, `00_inputs/` のみ。生成物は `.gitignore`。

### `manifest.json` スキーマ（要点）

```json
{
  "production_id": "2026-04-27-daishogun-ep01",
  "title": "...", "format": "vertical-short", "language_target": "JA",
  "subtitle_policy": { "burn": ["ja"], "sidecar": ["ja", "en"] },
  "stages": {
    "references":    { "status": "complete|in_progress|pending|failed", "engine": "nanobanana", "completed_at": "..." },
    "cut_images":    { ... },  "cut_videos":  { ... },
    "audio":         { ... },  "edit":        { ... },  "upload": { ... }
  },
  "characters":  [{"name":"shoma","voice_id":"el_xxx","phases":[{"phase_id":"...","ref_image":"10_references/characters/shoma__phase_01.png","engine":"nanobanana"}]}],
  "locations":   [{"loc_id":"loc_01_room","ref_image":"10_references/locations/loc_01_room.png","engine":"nanobanana"}],
  "cuts":        [{"cut_id":"1-S1-C01","duration_sec":3.0,"phase_id":"...","location_id":"...","group_id":null,"shot_label":null,
                  "on_screen_speakers":["shoma"], "dialogue":{"speaker":"shoma","ja":"...","en":"...","visibility":"ON"},
                  "sfx_slots":["door_close"], "images":{"start_frame":"...","main_frame":"..."}, "video":"...",
                  "audio":{"dialogue":"...","sfx":["..."]}, "history":[{"stage":"...","engine":"...","ts":"...","status":"ok","cost_usd":0.04}] }],
  "groups":      [{"group_id":"G1","shots":["1-S4-C03-A","1-S4-C03-B"],"raw_video":"...","split_videos":{"1-S4-C03-A":"..."}}],
  "total_cost_usd": 0.0
}
```

`lib/manifest.py` が `load() / save_atomic() / mark_cut(cut_id, field, value) / is_done(cut_id, stage)` を提供。**全自動化スクリプトはこの関数経由でのみ manifest を触る** → 並列実行でも壊れない・冪等性が保証される。

---

## 各ステージSkillの設計

各 Stage は **「設計書 + 実装」のペアで作る**。設計書なしの実装、実装なしの設計書は禁止。Skill追加・改修ごとに以下2点を必ず同期する：
- `skill-designs/skill-N-{name}.md`（人間用ブループリント、設計の意図と外部仕様）
- `.claude/skills/{name}/SKILL.md`（Claude実行用、エンジニアリング詳細）

加えて `skill-designs/skill-design-map.md`（既存）に**新Skillをマップに追記し、依存グラフを更新**する。

### Stage 1: `world-asset-renderer`（しょうま優先①）

- **配置:** `.claude/skills/world-asset-renderer/`
- **設計書:** `skill-designs/skill-6-world-asset-renderer.md`（**新規**）
- **Skill 2.5との関係:** Skill 2.5 は引き続きプロンプト/設計書の生成に専念し、本Skillが**その出力を消費して実画像を生成する後段**として位置づける（2.5の自然な拡張）。
- **入力:** `00_inputs/world.md`(Skill 2.5 verbatim)を解析し、各キャラの `character_reference_sheet.phase_sheets[*]` の image_prompt と各 location の image_prompt を抽出。
- **出力:** `10_references/characters/{name}__{phase_id}.png`(1:1) と `10_references/locations/{loc_id}.png`(9:16)。manifest の `characters[*].phases[*].ref_image` と `locations[*].ref_image` を更新。
- **scripts:**
  - `scripts/generate.py` — オーケストレータ：world.md パース → エンジン解決 → アダプタ呼び出し → PNG保存 → manifest 更新
  - `scripts/engines/nanobanana.py` — Gemini Nanobanana Pro adapter
  - `scripts/engines/gpt_image_2.py` — OpenAI gpt-image-2 adapter
  - 共通インターフェース: `generate(prompt, negative, aspect, output_path, refs=None) -> {ok, file, cost_usd, error}`
- **references:**
  - `references/nanobanana.md` — endpoint, auth, request schema, polling, output decode, retry/backoff (3回, 2/8/30秒), content moderation handling, 単価
  - `references/gpt-image-2.md` — 同様の項目をOpenAI仕様で
- **エッジケース:** ref が manifest にあれば skip / 拒否されたら history に記録して operator にプロンプト改訂候補3つを提示 / OFF・V.O.・FILTER 話者は元々 reference 画像を作らない（Skill 2.5 の visibility ルール準拠）

### Stage 2: `cut-image-renderer`（しょうま優先②）

- **配置:** `.claude/skills/cut-image-renderer/`
- **設計書:** `skill-designs/skill-7-cut-image-renderer.md`（**新規**）
- **入力:** `00_inputs/image-prompts.yaml`(Skill 4 verbatim)。各カットの `<<<character:NAME:phase_id>>>` と `<<<location:LOC_ID>>>` タグを manifest で実ファイルパスに解決し、それを参照画像入力として、cut固有の `start_frame.prompt` / `main_frame.prompt` テキストと共にエンジンに送る。
- **出力:** `20_cut_images/{cut_id}/start_frame.png` と `main_frame.png`。`environment.reuse_from` が指定されていたら前カットの絵を symlink/コピー、`light_override` がある時のみ再生成。
- **scripts/references:** Stage 1 と同じファイル名構成だが、**マルチ参照画像入力**に対応した API 呼び出し形式を engine reference に明記する（Nanobanana Pro: 複数画像を array で / gpt-image-2: image edit / variations の使い分け）。
- **エッジケース:** ref画像欠落 → Stage 1 を当該アセットだけ再実行する案内 / インサート/SFXカットで `reference_assets` が空 → キャラ参照スキップ / `cut.history.last.status == ok` で両PNG実在 → 完全 skip

### Stage 3: `cut-video-renderer`（しょうま優先③）

- **配置:** `.claude/skills/cut-video-renderer/`
- **設計書:** `skill-designs/skill-8-cut-video-renderer.md`（**新規**）
- **入力:** `00_inputs/video-prompts.md`(Skill 5 verbatim, **EN版のみ**使用 / JAは operator 確認用)。各カットの画像スロット `<<<image_1>>>` / `<<<image_2>>>` を Stage 2 の出力に解決。
- **出力:** 単独カット → `30_cut_videos/{cut_id}.mp4`。**グループカットは Multi-shot で1回生成 → `30_cut_videos/{group_id}__raw.mp4`、その後 FFmpeg で shot 境界で split → `__shotA.mp4` / `__shotB.mp4` / `__shotC.mp4` を作る。** Manifest の `groups[*].raw_video` と `groups[*].split_videos` を更新。
- **scripts:**
  - `scripts/generate.py` — manifest駆動オーケストレータ
  - `scripts/engines/kling_omni.py` — Multi-shot対応エンジン（**グループは必ずこれ**）
  - `scripts/engines/seedance.py` — 単独カット用代替エンジン
  - `scripts/split_multishot.sh` — FFmpeg stream-copy で raw mp4 を境界で分割
- **references:**
  - `references/kling-omni.md` — Multi-shot 構文（"Shot A / Shot B / Shot C"）, image_1..N input encoding, polling, shot-boundary parsing（API レスポンスから境界が取れない場合は Skill 3 が宣言した shot 別 duration_sec を累積した秒数で fallback split）, 単価
  - `references/seedance.md` — 単独クリップ生成パス、グループ未対応の旨を明記し Kling フォールバック
- **エッジケース:** Multi-shot 拒否 → 個別生成にフォールバック（音声連続性は失うが復旧可） / レート制限 → 指数バックオフキュー / `--max-cost` で上限ガード

### Stage 4: `audio-renderer`（しょうま優先④、ElevenLabs全部）

- **配置:** `.claude/skills/audio-renderer/`
- **設計書:** `skill-designs/skill-9-audio-renderer.md`（**新規**）
- **依存性の優位:** Stage 4 は **Skill 3 完成時点で開始可能で、視覚パイプライン(1〜3)と並列実行できる**。これがwall-clock時間最大の節約源。
- **入力:** `00_inputs/full-script.md`(Skill 3 verbatim, セリフ・話者・visibility・効果音欄が真実) ＋ `video-prompts.md` のセリフ感情タグ（声トーン・テンポ）を ElevenLabs voice settings に渡す補助入力。
- **出力（3サブステージ）:**
  - **dialogue:** `40_audio/dialogue/{cut_id}__{speaker}.wav`。キャラ→ElevenLabs voice ID マッピングは manifest の `characters[*].voice_id`（初回 operator が一度設定、永続）。
  - **sfx:** `40_audio/sfx/{cut_id}__{slot_name}.wav`。Skill 3 効果音欄から slot を抽出。
  - **bgm:** `40_audio/bgm/scene_{N}.wav`。Skill 3 のシーン区切りごとに1曲生成。
- **scripts:** `scripts/generate_dialogue.py` / `generate_sfx.py` / `generate_bgm.py`、共通 `scripts/elevenlabs_client.py`。単一ベンダーなので engine reference 分割なし。
- **references:** `references/elevenlabs.md` — Speech / SFX / Music 各エンドポイント, voice cloning 方針（キャラごと一意の声）、感情タグ→voice settings マッピング、レート/クオータ。
- **エッジケース:** OFF/V.O./FILTER 話者は通常通り音声生成（visibility は editing 段階で扱う） / FILTER タグ → FFmpeg phone/radio フィルタを後段で適用 / BGM はシーン尺に対して近似生成、editor 側で loop/trim

### Stage 5: `drama-editor`（しょうま優先⑤）

- **配置:** `.claude/skills/drama-editor/`
- **設計書:** `skill-designs/skill-10-drama-editor.md`（**新規**）
- **`transformer` 拡張ではなく新Skill。** 既存 `transformer` は clip-army パスにハードコード/単一クリップ前提なので、ドラマ編集（Nカット連結＋多トラック音声＋カット別字幕）には合わない。並存させる。
- **入力:** production フォルダ全体。`manifest.json` を読んで `50_edit/timeline.json` を組み立てる。
- **出力:** `90_final/{slug}.mp4`（1080×1920、H.264、CRF 18、30fps）＋ `50_edit/subtitles.{lang}.srt`（言語別サイドカー）。`subtitle_policy` に従い burn / sidecar を切替。
- **scripts:**
  - `scripts/build_timeline.py` — manifest → timeline.json：各カットのフレーム範囲計算、dialogue/sfx 配置、BGM はシーン境界クロスフェード、dialogue がアクティブな間 BGM volume を 0.25 に envelope ducking、字幕エントリは `dialogue.ja`/`dialogue.en` から（policy に従い両方 or 片方）
  - `scripts/render.sh` — `npx remotion render` 内部 Remotion プロジェクト（`.claude/skills/drama-editor/remotion-project/`）を呼ぶ。コンポーネント: `<DramaShort>` / `<CutClip>`(OffthreadVideo) / `<DialogueTrack>` / `<SfxTrack>` / `<BgmTrack>`(volume envelope) / `<SubtitleOverlay>`(burn or null)。`whiteSpace:'pre'` バグガード継承。
  - `scripts/burn_subtitles.sh` — Remotion で重い場合の FFmpeg fallback
- **references:**
  - `references/remotion-multitrack.md` — Series/Sequence でのカット連結、Audio volume envelope、frame-precise timing
  - `references/subtitle-policy.md` — vertical Shorts safe area（下20%、TikTok UI 上）, 言語切替, 二段組レイアウト, 感情タグ→字幕タイポ反映
- **グループカット処理:** Stage 3 で既に split 済みファイル(`__shotA/B/C.mp4`)が並んでいるので、editor は普通の単独カットと同じく扱える。Group 由来の連続セリフは音声トラックがシーケンス境界を**またいで配置**される（高位 `<AbsoluteFill>` レイヤーで span）。
- **字幕の柔軟性:** `manifest.subtitle_policy = {burn: [...], sidecar: [...]}`。実行時 `--subtitle ja+en --burn ja` 等で上書き可能。
- **エッジケース:** 総尺超過 → 削除候補カットを警告リスト出力 / カット MP4 欠落 → main_frame 静止画 + dialogue audio で fallback / 全 stage 完全冪等（rerun はノーリスク）

---

## 依存グラフ

```
Skill 2.5 ──▶ Stage 1: world-asset-renderer ──┐
                                                     ▼
Skill 4 ─────────────────────▶ Stage 2: cut-image-renderer ──┐
                                                                ▼
Skill 5 ────────────────────────▶ Stage 3: cut-video-renderer ──┐
                                                                   ▼
Skill 3 ─▶ Stage 4: audio-renderer ────────────────────────────▶ Stage 5: drama-editor ──▶ youtube-uploader
              (Skill 3 完成時点で 1〜3 と並列スタート可)              (全アセット要)
```

クリティカルパス: 1→2→3→5。Stage 4 は Skill 3 完成直後に並列スタート可で、wall-clock を大幅短縮。

---

## ビルドフェーズ（しょうま指定順 1→2→3→4→5）

各 Phase の終わりに**マイルストーン**を置く。Phase毎に対応する API キーをユーザーから受領（user 指示「必要になるタイミングで都度伝える」）。

### Phase 0: 基盤（先行、〜3日）

**ドキュメント:**
- 本計画書を `docs/automation-plan.md` へ複製（コンテキスト切れ対策、これが正本）
- `README.md` に `docs/automation-plan.md` への1行リンク追加

**コード基盤（最小):**
- `lib/manifest.py`（atomic save / mark / is_done + JSON Schema validation）
- `scripts/new_production.sh` — `productions/YYYY/MM/{slug}/` を作成 + `manifest.json` 雛形
- `.env.example` + `.gitignore` 更新

**検証:** 既存作品「大将軍の初陣 第1話」のSkill 2.5/3/4/5出力を `productions/2026/04/2026-04-27-daishogun-ep01/00_inputs/` に投入し、`manifest.json` が完全に組み立てられることを確認。実APIコールはまだしない。

### Phase 1: Stage 1 — world-asset-renderer（〜1.5週）

- **設計書を先に書く**: `skill-designs/skill-6-world-asset-renderer.md`（既存 skill-2.5 設計書のフォーマット踏襲）
- `skill-design-map.md` を更新して新Skillをマップに追記
- `.claude/skills/world-asset-renderer/SKILL.md` 実装
- `nanobanana.py` + `gpt-image-2.py` adapter 実装（共通インターフェース確立。後続 Stage 2 で再利用）
- world.md パーサ
- `references/<engine>.md` 完成
- 人間監査モード `--review`（各画像生成後に y/n/r 確認）

**検証:** 既存作品のキャラ三面図＋ロケーション 1作品分（〜15枚）を**両エンジンで生成**して比較。manifest が正しく更新されることを確認。

**マイルストーン:** これだけで「Skill 2.5 出力 → 即リファレンス画像」のオペレーションが Web UI 不要になる。

### Phase 2: Stage 2 — cut-image-renderer（〜2週）

- **設計書を先に書く**: `skill-designs/skill-7-cut-image-renderer.md`
- `skill-design-map.md` 更新
- `.claude/skills/cut-image-renderer/SKILL.md` 実装
- Stage 1 のエンジン adapter を再利用しつつ multi-reference image input に対応
- `<<<character>>>` `<<<location>>>` タグ解決ロジック
- `environment.reuse_from` / `light_override` 対応
- コスト最大ガード `--max-cost`

**検証:** 1作品分のカット静止画（〜60枚）を実生成。同 cut を rerun してスキップされる冪等性確認。content moderation 拒否時の operator UX を確認。

**マイルストーン:** Skill 4 出力 → カット静止画 PNG 集まで自動。

---

### Phase 2.5: Visual Signature 確立（2026-04-30 着手、Phase 2 検証中の Cinematic 不足を契機）

#### Context

Phase 2 smoke test (1-S1-C4) で、顔 identity は保持されたが「Hollywood で Cinematic な Lighting / Depth / Look が不足」とユーザー判断。ロケや構図は良くても model 任せで毎カットの look がブレる。

第一原理で考えると、**視覚的署名（Visual Signature）が単一ファイルに集約されておらず、脚本家・プロンプト作者の頭の中にしかない**のが根本原因。これを **Single Source of Truth** で 1 ファイル化し、すべての Skill から自動参照する仕組みを作る。

これは「人格の工業化」の視覚レイヤー: しょうまの**世界の光と影の質感**まで定義し、視聴者の網膜に統一された美学として刷り込む。

#### 採用方針

`docs/visual-signature.md` を **唯一の真実** として作成し、以下のように全 Skill から参照する:

```
docs/visual-signature.md   ← ユーザーが直す場所はここ 1 箇所
        │
        ├──▶ Skill 4 (image-prompt-generator)  ← 生成 yaml に signature 注入規律
        ├──▶ Skill 6 (world-asset-renderer)    ← 素材段階で signature 注入規律
        ├──▶ Skill 7 (cut-image-renderer)      ← orchestrator が safety net で自動 append
        ├──▶ Skill 8 (cut-video-renderer, 未実装)  ← 将来 SKILL.md 作成時に同規律
        └──▶ Skill 10 (drama-editor, 未実装)        ← color grade LUT として実装
```

#### Visual Signature の構造

`docs/visual-signature.md` は 6 節構成:

1. **第0節 哲学** — なぜ視覚も「しょうまの署名」でなければならないか
2. **第1節 短縮トークン** — 各 prompt 末尾に必ず append する ~440 chars の anchor block (`cinematic anamorphic photography in the style of Roger Deakins, ...`)
3. **第2節 詳細仕様** — Lighting / Depth / Lens / Color & Texture / Composition の人間用ドキュメンテーション
4. **第3節 しょうま独自モチーフ** — 単一光源で隔離・埃の粒子・手と目への執着・後ろ姿・暖寒対比
5. **第4節 各 Skill での適用方法** — どこに何を注入するかのマッピング
6. **第5節 改訂履歴と運用** — 改訂ルールと作品別 override 規約（将来）

Hollywood Cinematic 文法（A〜D の 17項目）に**しょうま独自モチーフ（E の 8項目）**を重ねることで、既視感のない独自署名を成立させる。

#### 変更ファイル

| ファイル | 変更内容 |
|---|---|
| `docs/visual-signature.md` (**新規 ~190 行**) | 視覚的署名の単一の真実。第0〜5節 |
| `.claude/skills/cut-image-renderer/scripts/render_cuts.py` | `load_visual_signature()` + `inject_visual_signature()` 追加。adapter 呼び出し直前に prompt 末尾に signature を append (二重注入防止)、ログに `[+sig]` マーカー出力 |
| `.claude/skills/image-prompt-generator/SKILL.md` | Visual Signature 規律セクション追加: 各カット prompt 末尾への signature 注入を必須化 |
| `.claude/skills/world-asset-renderer/SKILL.md` | Visual Signature 規律セクション追加: world.md image_prompt にも適用 |
| `.claude/skills/cut-image-renderer/SKILL.md` | Visual Signature 自動注入 (orchestrator safety net) のセクション追加 |

#### 検証

1. **smoke test (再生成):** 1-S1-C4 を signature 注入版で再生成し、archive 退避した v1（signature なし）と目視比較
2. **Cinematic 改善確認:** main_frame に「格子窓からの一条の光」「舞う埃の粒子」「鎖のシルエット」が出現、テクスチャが film 質感に到達 → ユーザー OK 判断
3. **safety net 動作確認:** orchestrator ログに `[+sig]` マーカー出力 → signature が adapter に届いたことを保証
4. **冪等性:** 既に signature 入りで生成済みのカットは二重注入されない

#### 後続 Phase への影響

- **Phase 3 (cut-video-renderer):** SKILL.md 作成時に Visual Signature 規律を最初から組み込む。映像エンジン (Kling Omni / Seedance) にも prompt 末尾で signature を渡す
- **Phase 5 (drama-editor):** Remotion 側で第2節 Color & Texture を 3D LUT として実装することで、編集段階でも signature が機能する
- **既存リファレンス画像:** chun と location ref は signature なし（gpt-image-2 で生成済み）。判断: Action 3 完了後、目視で Look がカットと整合するか確認し、必要なら signature 込みで再生成（コスト ~$0.40）

### Phase 3: Stage 3 — cut-video-renderer（〜2週）

#### 進捗（2026-04-30 時点）

| タスク | 状態 |
|---|---|
| 設計書 `skill-designs/skill-8-cut-video-renderer.md`（15 節フル） | ✅ 完了 (2026-04-30) |
| `skill-design-map.md` 更新（v2.3 Phase 3 scaffold 完了反映） | ✅ 完了 (2026-04-30) |
| `.claude/skills/cut-video-renderer/SKILL.md` | ✅ 完了 (2026-04-30) |
| `scripts/render_videos.py`（オーケストレータ、video-prompts.md パーサ + image slot resolve + Visual Signature 自動注入 + 冪等 manifest 更新） | ✅ 完了 (2026-04-30) |
| `scripts/engines/kling_omni.py`（Multi-shot 対応、submit→poll→download、shot_boundaries API 取得 + fallback） | ✅ 完了 (2026-04-30) |
| `scripts/engines/seedance.py`（単独カット専用、multishot=True で error 返却 → orchestrator が Kling Omni にフォールバック） | ✅ 完了 (2026-04-30) |
| `scripts/split_multishot.sh`（FFmpeg stream-copy で shot 境界分割、A/B/C/D/E ラベル） | ✅ 完了 (2026-04-30) |
| `references/kling-omni.md` + `references/seedance.md`（仮仕様、API キー受領後に確定） | ✅ 完了 (2026-04-30) |
| Kling / Seedance API キー受領 | ⏳ user 提供待ち |
| Skill 5 (`video-prompt-generator`) で `00_inputs/video-prompts.md` を生成 | ⏳ Phase 3 検証時に実行 |
| 1 作品分カット映像生成（smoke 1 cut → 1 group → 全 29 shots） | ⏳ API キー受領後 |

#### Phase 3 着手時の即時実行ステップ（API キー受領時）

1. `.env` に `KLING_API_KEY` / `SEEDANCE_API_KEY` を追加
2. `references/kling-omni.md` と `references/seedance.md` を公式仕様で精査・更新（endpoint / payload schema / `_COST_USD` 表 / shot_boundaries 取得経路）
3. Skill 5 を起動して `00_inputs/video-prompts.md` を生成（`<<<image_N>>>` スロット形式厳守、Visual Signature 末尾必須）
4. **Smoke test:** `1-S1-C4`（最も顔が映る ECU）を Seedance 単独で生成 ($0.30〜0.50)。identity が Skill 7 PNG から動画に伝搬しているか目視確認
5. **Multi-shot smoke:** `G1`（chun → shoma 連続）を Kling Omni Multi-shot で生成 + split ($1.20〜2.00)
6. **一括生成:** `--max-cost 30.0` で全 29 shots（25 単独 + G1/G2 = 27 API call、内 2 が group）
7. 検証: face identity 連鎖 / Visual Signature の Look 統一 / shot_boundaries が API/fallback どちらで決まったか

#### 設計判断（実装スキャフォルダで反映済）

- **Visual Signature 自動注入** を orchestrator level の safety net に組み込み（Skill 7 と同じ `inject_visual_signature()` パターン）。Skill 5 が書き忘れても自動補完。`[+sig]` ログマーカー
- **multishot_not_supported error path:** Seedance に group カットが渡された場合、adapter は `multishot_not_supported` を返し、orchestrator は **そのカット/グループを失敗扱いではなく**「自動的に Kling Omni に再投入する」（実装は今後の改善余地。MVP では filter 切り替えで対応）
- **shot_boundaries fallback:** Kling Omni API レスポンスに境界情報が無い場合、Skill 5 が宣言した shot 別 duration を累積した秒数で `split_multishot.sh` を呼ぶ（refs §10）
- **冪等性:** `cuts[i].video` non-null + 実 MP4 存在 → skip。グループは `groups[i].raw_video` + 全 `split_videos` 揃い → skip
- **--max-cost ガード:** 累積コストが上限到達で abort。誤爆時の被害を金額で制限

### Phase 4: Stage 4 — audio-renderer（〜1週、Phase 3 と一部並列可）

- **設計書を先に書く**: `skill-designs/skill-9-audio-renderer.md`
- `skill-design-map.md` 更新
- `.claude/skills/audio-renderer/SKILL.md` 実装
- `elevenlabs_client.py` 共通
- dialogue / sfx / bgm 生成スクリプト
- キャラ voice_map.json + manifest 永続化
- FILTER タグ用 FFmpeg 後処理フィルタ

**検証:** 1作品分の音声トラック全部生成。voice 一貫性、感情タグ伝搬、BGM のシーン尺合致確認。

**マイルストーン:** Skill 3 出力 → 全音声 WAV 集まで自動。Stage 1〜3 と並列実行できる体制完成。

### Phase 5: Stage 5 — drama-editor（〜2週、最重要）

- **設計書を先に書く**: `skill-designs/skill-10-drama-editor.md`
- `skill-design-map.md` 更新（最終版）
- `.claude/skills/drama-editor/SKILL.md` 実装
- Remotion プロジェクト雛形（`.claude/skills/drama-editor/remotion-project/`）
- `<DramaShort>` 等のコンポーネント実装
- `build_timeline.py`：manifest → timeline.json 変換
- 字幕 burn / sidecar 切替
- BGM ducking envelope
- proxies/ 低解像度プレビュー fast-render
- 完成作品が10本超えたら `scripts/archive.py` と `scripts/reindex.py` を必要に応じて追加（実需で判断）

**検証:** 1作品の完パケ MP4 を生成し、視覚 / 音声 / 字幕 / BGM duck / 縦型レイアウトを目視で確認。`youtube-uploader` に渡してアップ成功までを E2E で通す。

**マイルストーン:** **完全自動化 1作品完成**。Skill 1 から Phase 5 までを通して走らせれば「キーワード → YouTube投稿」が成立する。

### Phase 6: 自律駆動（〜1週）

- `scripts/run_pipeline.py`：manifest を上から下へ走査して各 Stage CLI を順次起動。`stages[*].mode = "human_review" | "autonomous"` で切替。`brain.md`§5.4 の段階移行戦略に従い、上流ステージほど human_review を残す既定値。
- 失敗時のサマリレポート + リジューム機能（中断地点から再開）

**検証:** 「キーワード → 完パケ」を完全無人で 1〜複数本回す。コスト/時間/品質を記録。

---

## 検証方法

毎 Phase 完了時、既存「大将軍の初陣 第1話」のSkill 2.5/3/4/5出力を題材に **(a) manifest が完全に組み立つ、(b) アーティファクトが期待パスに揃う、(c) 失敗が history に記録される、(d) rerun で skip される（冪等性）** の4点を確認。Phase 5 以降は完パケMP4を再生し、しょうま観点（刷り込み深度・シンボル想起・言葉の署名）と `youtube-uploader` 限定公開アップロードまで通す。

---

## 修正される/作成される主要ファイル

**新規作成（Skill実装、プロジェクトローカル）:**
- `.claude/skills/world-asset-renderer/{SKILL.md, scripts/generate.py, scripts/engines/{nanobanana,gpt_image_2}.py, references/{nanobanana,gpt-image-2}.md}`
- `.claude/skills/cut-image-renderer/{SKILL.md, scripts/, references/}` （構造同上）
- `.claude/skills/cut-video-renderer/{SKILL.md, scripts/{generate.py, engines/{kling_omni,seedance}.py, split_multishot.sh}, references/{kling-omni,seedance}.md}`
- `.claude/skills/audio-renderer/{SKILL.md, scripts/{generate_dialogue,generate_sfx,generate_bgm,elevenlabs_client}.py, references/elevenlabs.md}`
- `.claude/skills/drama-editor/{SKILL.md, scripts/{build_timeline.py, render.sh, burn_subtitles.sh}, remotion-project/, references/{remotion-multitrack,subtitle-policy}.md}`

**新規作成（人間用設計書ブループリント）:**
- `skill-designs/skill-6-world-asset-renderer.md`（Skill 2.5 の execution backend）
- `skill-designs/skill-7-cut-image-renderer.md`（Skill 4 の execution backend）
- `skill-designs/skill-8-cut-video-renderer.md`（Skill 5 の execution backend）
- `skill-designs/skill-9-audio-renderer.md`（音声生成、対応する設計Skillなし）
- `skill-designs/skill-10-drama-editor.md`

**新規作成（プロジェクト永続ドキュメント）:**
- `docs/automation-plan.md` — **本計画書の複製、これが正本**（アーキテクチャ・フォルダ規則・schemaすべて1本に集約）

**新規作成（コード基盤、Phase 0 着手分のみ）:**
- `lib/manifest.py`
- `scripts/new_production.sh`
- `.env.example`

**遅延追加（実需で判断）:** `scripts/run_pipeline.py`(Phase 6), `scripts/archive.py`/`scripts/reindex.py`(完成作品10本超で必要なら)

**更新:**
- `skill-designs/skill-design-map.md`（既存。新Skill 6〜10を追記、依存グラフ拡張）
- `README.md`（新ステージのパイプライン全体像 + `docs/automation-plan.md` への1行リンク追記）
- `ai-short-drama-factory-brain.md`§5.1〜5.4（Phase進捗・新スキル名・自律化進捗を反映）
- `.gitignore`（`.env`, `productions/**/[1-9]0_*/`, `productions/**/50_edit/proxies/` 追加）

**参照（既存・変更しない）:** `.claude/skills/{world-designer,full-script-writer,image-prompt-generator,video-prompt-generator}/SKILL.md`、`~/.claude/skills/youtube-uploader/scripts/upload.py`、`~/.claude/skills/transformer/references/remotion-reference.md`(雛形参考)

---

## 実装中の運用ルール

- **API キーは Phase 着手時に都度ユーザーから受領**。Phase 0/5 は API 不要、Phase 1〜4 で必要になる。
- **しょうまの刷り込みチェックゲート**を Phase 5 完了時の品質検証に組み込む（`brain.md`§2.4 — 思想の核、言葉の署名、身体的特徴のエコー、トーン）。
- **Living document 運用**：各 Phase 着手時に該当する SKILL.md と references を先に書き上げ、それから scripts/ を実装する（既存 skill と同じパターン）。
- **Skill の追加・改修は必ず3点セット同期**：(1) `skill-designs/skill-N-*.md`（人間用ブループリント）、(2) `.claude/skills/*/SKILL.md`（実装）、(3) `skill-designs/skill-design-map.md`（連携マップ）。どれか欠けた状態でコミットしない。
- **計画書の正本は `docs/automation-plan.md`**。`~/.claude/plans/` のものはセッション固有のスナップショット扱い。決定や設計変更があれば `docs/automation-plan.md` を更新する。
- **第一原理で迷ったら：「この選択はしょうまを人の夢に一歩近づけるか？」に戻る。**

---

## 計画書承認後すぐ取り組むこと（第一歩）

Phase 0（順序厳守、〜3日）：
1. **本計画書を `docs/automation-plan.md` に複製**（コンテキスト切れ対策、これが正本）
2. `README.md` に1行リンク追加
3. `lib/manifest.py` + JSON Schema
4. `scripts/new_production.sh`（年月パーティション込み）
5. `.env.example` + `.gitignore` 更新
6. 既存「大将軍の初陣 第1話」の Skill 2.5/3/4/5 出力を `productions/2026/04/2026-04-27-daishogun-ep01/00_inputs/` に投入してスキーマ妥当性を検証

これが終わってから Phase 1（Nanobanana / gpt-image-2 API キー受領 → `skill-designs/skill-6-*.md` 設計書を書く → Stage 1 実装）に進む。
