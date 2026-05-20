# AIショートドラマ量産工場 — Skill設計マップ

> **オーナー:** しょうま
> **作成日:** 2026-04-08（v1.0）
> **更新日:** 2026-04-30（v2.3：Skill 7 完了 + Visual Signature SSoT 確立 + Skill 8 scaffold 完了）
> **ステータス:** v2.3 — Skill 1〜7 実装済み、Skill 8 scaffold 完了（API キー受領 → smoke test 待ち）、Skill 9 設計完了 / 実装待ち、Skill 10 設計予定
> **スコープ:** Skill 1〜10（生成 + 実行レンダリング + 編集の全11skill）

---

## 0. この文書の役割

この文書は **SKILL.mdを書くための仕様書** である。

| この文書（設計書） | SKILL.md（実装） |
|---|---|
| 「何をやるか」の定義 | 「Claudeにどう実行させるか」の指示 |
| 人間が読む | Claudeが読んで実行する |
| 入力・出力・判断ポイント | Step 1→2→3の命令文 |

---

## 1. Skill一覧と依存関係

### 1.1 設計Skill群（プロンプト/構造を生成、ルールMD only）

| # | Skill名 | 機能 | ステータス | ペアの実行Skill |
|---|---------|------|-----------|----------------|
| 1 | `story-idea-generator` | 企画ネタ生成 | 実装済み | — |
| 2 | `abstract-script-writer` | 抽象脚本生成 | 実装済み | — |
| 2.5 | `world-designer` | キャラクター＋空間設計（プロンプト出力まで） | 実装済み | → Skill 6 |
| 3 | `full-script-writer` | 完全脚本生成（カット表・セリフ） | 実装済み | → Skill 9（音声派生） |
| 4 | `image-prompt-generator` | カット画像プロンプト YAML 生成 | 実装済み | → Skill 7 |
| 5 | `video-prompt-generator` | カット映像プロンプト Markdown 生成 | 実装済み | → Skill 8 |

### 1.2 実行Skill群（API実行・アセット生成、Pythonスクリプト中核）

| # | Skill名 | 機能 | ステータス | エンジン |
|---|---------|------|-----------|---------|
| 6 | `world-asset-renderer` | キャラ三面図・ロケ参照PNG生成 | **完了 (2026-04-29)** ✅ | Nanobanana Pro / gpt-image-2 |
| 7 | `cut-image-renderer` | カット start_frame / main_frame PNG 生成（**Identity Stack** で顔保持） | **完了 (2026-04-30)** ✅ | Nanobanana Pro（顔保持の主力） / gpt-image-2 |
| 8 | `cut-video-renderer` | カット MP4 生成（Multi-shot対応） | **scaffold 完了 (2026-04-30)、API キー受領 → smoke test 待ち** | Kling Omni / Seedance |
| 9 | `audio-renderer` | セリフ・SFX・BGM 生成（**Skill 3 完成時点で並列起動可能**） | **設計完了 (2026-04-30)、実装待ち** | ElevenLabs（Speech/SFX/Music） |
| 10 | `drama-editor` | 完パケMP4編集（Remotion） | 設計予定 | Remotion + FFmpeg |

#### Identity Stack（Skill 7 採用、v2.1で確立）

主人公キャラ（しょうま投影キャラ）の顔一貫性を保つため、Skill 7 は各カット生成時に **3層 multi-ref** を Pro に注入する：
1. **source_faces 3〜6枚**（本人顔の生信号）
2. **Skill 6 の Phase 1 三面図 1枚**（衣装・体格 anchor）
3. **Skill 6 の location ref 1枚**（背景 anchor）

LoRA/DreamBooth ファインチューン と同じ哲学を multi-ref API で実現。詳細: `skill-designs/skill-7-cut-image-renderer.md` §4。

#### Visual Signature（v2.2で確立、2026-04-30）

Hollywood Cinematic + しょうま独自モチーフを **`docs/visual-signature.md` に Single Source of Truth** として集約。Skill 4/6/7/8/10 がここを参照し、各 prompt 末尾に短縮トークンブロック（`cinematic anamorphic photography ...`）を必ず注入する。

これにより:
- 1ファイル直すだけで全自動の量産工場の Look が統一・更新される
- Skill 7/8 の orchestrator は safety net として `cinematic anamorphic photography` アンカー不在時のみ自動 append（二重防止）
- 「単一光源で隔離」「埃の粒子」「手と目への執着」などしょうま独自モチーフが視覚的指紋として機能

詳細: `docs/visual-signature.md` 全6節、および `docs/automation-plan.md` Phase 2.5。

#### image-to-video frame anchoring（Skill 8 採用、v2.2で確立）

Skill 7 の Identity Stack は静止画用。Skill 8 は **start_frame.png + main_frame.png を keyframe として image-to-video** に渡すことで identity を維持。Skill 7 で確立した face identity がそのまま動画に流れ込む。Multi-shot は Kling Omni で1本生成 → FFmpeg で shot 別に split。詳細: `skill-designs/skill-8-cut-video-renderer.md` §4。

### 1.3 命名規則（v2.0で確立）

- **`-generator`** = 設計Skill：プロンプト・構造を出力、ルールMDのみで動作、課金なし、無限リトライOK
- **`-renderer`** = 実行Skill：API実行・実アセット生成、Pythonスクリプト中核、課金あり、冪等性必須
- **`-editor`** = 編集Skill：複数アセットを合成して完パケ生成（drama-editor のみ）

設計と実行を分離する根拠 → `docs/automation-plan.md` 第2節「設計方針」

### 1.4 パイプラインフロー図

```
しょうま: キーワード入力（例：「孤独」「再生」）
       │
       ▼
 ┌─────────────────────┐
 │ Skill 1              │
 │ story-idea-generator  │
 └──────────┬──────────┘
            │ ネタ候補（ログライン＋参考作品＋刷り込み度スコア）
            ▼
   [しょうま: ネタ選定]
            │
            ▼
 ┌─────────────────────┐
 │ Skill 2              │
 │ abstract-script-     │
 │ writer               │
 └──────────┬──────────┘
            │ 抽象脚本（3幕構成＋感情アーク＋形式指定）
            ▼
   [しょうま: プロット承認]
            │
            ▼
 ┌─────────────────────┐
 │ Skill 2.5            │
 │ world-designer       │
 └──────────┬──────────┘
            │ キャラ設計（Before/After＋関係図）
            │ ＋空間設計（ロケーション定義＋背景プロンプト）
            ▼
   [しょうま: 世界観承認]
            │
            ▼
 ┌─────────────────────┐
 │ Skill 3              │
 │ full-script-writer   │
 └──────────┬──────────┘
            │ 完全脚本（聖書テンプレート準拠＋カット表）
            ▼
   [しょうま: 脚本最終承認]
            │
       ┌────┴────┐
       ▼         ▼
┌───────────┐ ┌───────────────┐
│ Skill 4   │ │ Skill 5       │
│ image-    │ │ video-prompt- │
│ prompt-   │ │ generator     │
│ generator │ │               │
└─────┬─────┘ └──────┬────────┘
      │               │
      │  YAML          │  自然言語プロンプト
      │  (start_frame  │  (Subject+Action+
      │   main_frame   │   Setting+Camera+
      │   environment) │   Style)
      │               │
      ▼               ▼
 ┌──────────────┐ ┌──────────────┐
 │ Skill 7      │ │ Skill 8      │
 │ cut-image-   │ │ cut-video-   │
 │ renderer     │ │ renderer     │
 │              │ │ (Multi-shot) │
 └──────┬───────┘ └──────┬───────┘
        │ PNG (start/main) │ MP4 (cut+group split)
        │                  │
        └────────┬─────────┘
                 │
       ┌─────────┴─────────┐
       │                   │
       │   並列起点         │
       ▼                   │
┌──────────────┐           │
│ Skill 9      │           │
│ audio-       │           │
│ renderer     │ (Skill 3) │
│ (ElevenLabs) │           │
└──────┬───────┘           │
       │ WAV (dialogue/    │
       │  sfx/bgm)         │
       └────────┬──────────┘
                ▼
        ┌──────────────┐
        │ Skill 10     │
        │ drama-editor │
        │ (Remotion)   │
        └──────┬───────┘
               │ 完パケMP4 1080×1920
               ▼
        [youtube-uploader（既存global skill）]
               │
               ▼
            YouTube Shorts 投稿完了
```

**並列実行ポイント:** Skill 9（audio-renderer）は Skill 3 完成時点で開始可能。Skill 6→7→8 と並列で走らせることで wall-clock を大幅短縮する。

**自動化タイプ別の起動エントリ:**
- 上流 1〜5：Claude会話（プロンプトを書く）
- 下流 6〜10：Pythonスクリプト（`scripts/render_*.py` を CLI 経由で叩く、または Phase 6 で `run_pipeline.py` から自動連鎖）

### 1.5 Skill間のデータ受け渡し

**設計Skill間 (Skill 1〜5):**

| 渡す側 → 受け取る側 | 渡すデータ |
|--------|-----------|
| Skill 1 → Skill 2 | ログライン、参考作品、使用する象徴 |
| Skill 2 → Skill 2.5 | 抽象脚本（プロット、感情アーク、必要キャラ数） |
| Skill 2 → Skill 3 | 抽象脚本（3幕構成、形式指定） |
| Skill 2.5 → Skill 3 | キャラプロフィール、関係図、ロケーション一覧 |
| Skill 2.5 → Skill 4 | キャラのビジュアルキーワード、ロケーションのimage_prompt |
| Skill 3 → Skill 4 | 完全脚本（カット表、各カットのビジュアル指示） |
| Skill 3 → Skill 5 | 完全脚本（ト書き、動き、感情指示） |
| Skill 4 → Skill 5 | 各カットのstart_frame/main_frame/environment情報 |

**設計→実行のブリッジ:** 設計Skill出力は `productions/{slug}/00_inputs/` に snapshot され、実行Skillはこれを **verbatim** に消費する：

| ファイル | 出力元 | 消費先 |
|---------|--------|--------|
| `00_inputs/world.md` | Skill 2.5 | Skill 6（characters/locations の image_prompt 抽出） |
| `00_inputs/full-script.md` | Skill 3 | Skill 9（dialogue/SFX/visibility抽出） |
| `00_inputs/image-prompts.yaml` | Skill 4 | Skill 7（cut別 start/main プロンプト + ref tag解決） |
| `00_inputs/video-prompts.md` | Skill 5 | Skill 8（EN版を engine input として使用） |

**実行Skill間 (Skill 6〜10):** すべて `manifest.json` 経由。直接渡しはしない。

| 産出 | 場所 | 消費 |
|------|------|------|
| キャラ/ロケ参照PNG | `manifest.characters[*].phases[*].ref_image` / `manifest.locations[*].ref_image` | Skill 7 が `<<<character>>>` `<<<location>>>` タグ解決時に参照 |
| カット静止画PNG | `manifest.cuts[*].images.{start_frame, main_frame}` | Skill 8 が `<<<image_1>>>` 等のスロット解決 |
| カット映像MP4 | `manifest.cuts[*].video` / `manifest.groups[*].split_videos` | Skill 10 が timeline.json 構築 |
| 音声WAV | `manifest.cuts[*].audio.*` / `manifest.groups[*].bgm` | Skill 10 がトラック配置 |

---

## 2. フォルダ構造

```
.claude/skills/                    ← プロジェクト直下（v2.0でglobal→localに移管）
├── story-idea-generator/          [Skill 1]
├── abstract-script-writer/        [Skill 2]
├── world-designer/                [Skill 2.5]
├── full-script-writer/            [Skill 3]
├── image-prompt-generator/        [Skill 4]
├── video-prompt-generator/        [Skill 5]
│
├── world-asset-renderer/          [Skill 6 — 新規]
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── render_references.py
│   │   └── engines/
│   │       ├── nanobanana.py
│   │       └── gpt_image_2.py
│   └── references/
│       ├── nanobanana.md
│       └── gpt-image-2.md
│
├── cut-image-renderer/            [Skill 7 — 設計予定]
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── render_cut_images.py
│   │   └── engines/{nanobanana,gpt_image_2}.py
│   └── references/{nanobanana,gpt-image-2}.md
│
├── cut-video-renderer/            [Skill 8 — scaffold 完了 (2026-04-30)]
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── render_videos.py       ← orchestrator
│   │   ├── split_multishot.sh     ← FFmpeg stream-copy で shot 別分割
│   │   └── engines/{kling_omni,seedance}.py
│   └── references/{kling-omni,seedance}.md
│
├── audio-renderer/                [Skill 9 — 設計予定]
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── generate_dialogue.py
│   │   ├── generate_sfx.py
│   │   ├── generate_bgm.py
│   │   └── elevenlabs_client.py
│   └── references/elevenlabs.md
│
└── drama-editor/                  [Skill 10 — 設計予定]
    ├── SKILL.md
    ├── scripts/
    │   ├── build_timeline.py
    │   ├── render.sh
    │   └── burn_subtitles.sh
    ├── remotion-project/          ← Remotion v4 プロジェクト
    └── references/
        ├── remotion-multitrack.md
        └── subtitle-policy.md
```

**プロジェクト共有モジュール:**
- `lib/manifest.py` + `lib/manifest.schema.json` — 全実行Skillが import する manifest IO ライブラリ
- `scripts/new_production.sh` — 作品スキャフォルダ
- `productions/YYYY/MM/{slug}/` — 作品アセット蓄積構造

---

## 3. 構築優先順位

### 3.1 設計Skill群（Skill 1〜5、v1.0で実装済み）

| 順番 | Skill | 理由 |
|------|-------|------|
| 1st | Skill 2 `abstract-script-writer` | 脳ファイルPhase Aで最優先。Claude Skillsとの親和性が最も高い |
| 2nd | Skill 2.5 `world-designer` | キャラ＋空間が定義されないとSkill 3以降が動けない |
| 3rd | Skill 3 `full-script-writer` | 聖書テンプレート（PDF既存）をreferencesに格納して稼働 |
| 4th | Skill 1 `story-idea-generator` | 上流だが、初期はしょうまが手動でネタを出しても回る |
| 5th | Skill 4 `image-prompt-generator` | Skill 3の完全脚本がないと動かない |
| 6th | Skill 5 `video-prompt-generator` | Skill 4の画像がないと動かない |

### 3.2 実行Skill群（Skill 6〜10、v2.0で構築中）

しょうま指定優先順位通りに 1→5 で進める。`docs/automation-plan.md` 第6節「ビルドフェーズ」に対応：

| Phase | Skill | 状態 |
|-------|-------|------|
| Phase 0 | 基盤（lib/manifest.py + scripts/new_production.sh） | ✅ 完了 (2026-04-27) |
| Phase 1 | Skill 6 `world-asset-renderer` | ✅ 完了 (2026-04-29) |
| Phase 1.5 | Nanobanana Pro 移行 + Identity Stack 採用 | ✅ 完了 (2026-04-29) |
| Phase 2 | Skill 7 `cut-image-renderer` | ✅ 完了 (2026-04-30) |
| Phase 2.5 | Visual Signature SSoT 確立 | ✅ 完了 (2026-04-30) |
| Phase 3 | Skill 8 `cut-video-renderer` | scaffold 完了 (2026-04-30)、API キー受領 → smoke test 待ち |
| Phase 4 | Skill 9 `audio-renderer`（Phase 3 と並列実行可） | 設計完了 (2026-04-30)、実装待ち |
| Phase 5 | Skill 10 `drama-editor`（Remotion） | 設計予定 |
| Phase 6 | `scripts/run_pipeline.py` で完全自律駆動 | 未着手 |

各 Phase の詳細は `docs/automation-plan.md` を参照。

---

## 4. 共通設計原則

### 4.1 第一原理チェック

すべてのSkill出力は以下の問いに答えられること：
> **「この出力は、しょうまを人の無意識に一歩近づけるか？」**

### 4.2 出力言語ルール

- Skill 1〜3: **日本語**で出力
- Skill 4: **英語**で出力（画像生成AIは英語が最も精度が高い）
- Skill 5: **日本語版（確認用）＋英語版（ツール入力用）**の2言語同時出力

### 4.3 references/の共通ルール

- `shouma-philosophy.md` は複数Skillで共有（コピー配置）
- 1ファイル300行以下を目安。超えたら分割
- references同士が相互参照しない（One Level Deepルール）

### 4.4 人間の判断ポイント設計

各Skillの出力後に必ず「しょうまの承認ゲート」を設置する。
承認ゲートの判断基準は `references/imprint-checklist.md` に定義。

---

## 5. 2つの運用モードとフォルダ設計

### 5.1 人間監査版 vs 完全自律版

Skillsパイプラインには2つの運用モードがある。

| 項目 | 人間監査版（デフォルト） | 完全自律版 |
|------|----------------------|----------|
| 方針 | 量より質 | 質より量 |
| 動作 | 各Skillが出力後に停止。しょうまが承認してから次へ | API連鎖でSkill 1→5が一気通貫で自動実行 |
| API接続 | なし | Nanobananapro（画像）、Kling API（映像）等 |
| 承認ゲート | 全Skill出力後 | ネタ最終選定＋完パケ最終チェックのみ |
| 対象フェーズ | Phase A〜B | Phase C〜D |

### 5.2 95%は同じ、違いは1点だけ

2つのモードで異なるのは **「出力後にAPIを叩いて次に渡すか、止まるか」の1点だけ。**

| 要素 | 人間監査版 | 完全自律版 | 同じ？ |
|------|----------|----------|--------|
| references/ | 全て同じ | 全て同じ | ✓ 同じ |
| 入力の形式 | 全て同じ | 全て同じ | ✓ 同じ |
| 出力の内容・形式 | 全て同じ | 全て同じ | ✓ 同じ |
| 出力後の動作 | 止まる | APIを叩いて次Skillへ自動で渡す | ✗ **ここだけ違う** |

### 5.3 フォルダを分けない。scripts/で制御する

フォルダを分けると6 Skill × 2モード = 12フォルダになり保守が地獄になる。**フォルダは1つのまま、`scripts/` ディレクトリの追加とSKILL.md内のモードパラメータで切り替える。**

```
story-idea-generator/           ← フォルダは1つ
├── SKILL.md                    ← 1つ。両モード共用
├── references/                 ← 変わらない
│   └── shoma-philosophy.md
└── scripts/                    ← ★自律版で追加
    └── call-next-skill.py      ← API連鎖用スクリプト
```

SKILL.md内のモード制御記述：

```markdown
## モード

しょうまから「自律モード」と指定された場合：
- 出力後、scripts/call-next-skill.py を実行して次Skillに自動で渡せ

指定がない場合（デフォルト）：
- 出力して停止。しょうまの承認を待て
```

### 5.4 v2.0 での設計変更：renderer Skillへの分離

v1.0 では「自律モード時に設計Skillに scripts/ を追加して API 連鎖する」設計だった（下表）。
v2.0 では設計と実行を**完全に別Skill**に分離し、SKILL.md の二重人格化を回避：

| 旧設計（v1.0、不採用） | 新設計（v2.0、現行） |
|-----|-----|
| Skill 2.5 + scripts/generate-reference-images.py | **Skill 6 `world-asset-renderer`（独立Skill）** |
| Skill 4 + scripts/generate-cut-images.py | **Skill 7 `cut-image-renderer`（独立Skill）** |
| Skill 5 + scripts/generate-cut-videos.py | **Skill 8 `cut-video-renderer`（独立Skill）** |
| (なし) | **Skill 9 `audio-renderer`（独立Skill）** |
| (なし) | **Skill 10 `drama-editor`（独立Skill）** |

分離の根拠：(a)実行モデルが違う、(b)ライフサイクルが違う、(c)失敗コストが違う、(d)オペ動線が違う。詳細は `docs/automation-plan.md` 第2節。

### 5.5 人間監査版の設計原則：プロットとキャラの反復創作

実際の人間監査創作では、**プロットとキャラは行き来するもの**である。

- キャラクターを設計したらプロットを修正したくなる
- プロットを書いたらキャラの設定を変えたくなる

**これは欠陥ではなく、創作の本質である。**

したがって人間監査版では、Skill 2（抽象脚本）→ Skill 2.5（世界設計）の順序は固定ではない。しょうまがプロジェクトごとに「プロットから先」「キャラから先」を選べる。また、一度Skill 2.5でキャラを設計した後にSkill 2に戻ってプロットを再構成することも正常なワークフローとして許容する。

承認ゲートがあるからこそ、この行き来が可能になる。各Skill出力後に停止し、しょうまが「前の工程に戻りたい」と判断すれば戻れる。これがパイプラインの線形性と創作の非線形性を両立させる設計である。

### 5.6 完全自律版の設計原則：Skill 2 + 2.5の統合実行

完全自律版では、Skill 2（抽象脚本）とSkill 2.5（世界設計）を **1パスで統合実行** する。

**理由:** AIは1つのコンテキスト内でプロットとキャラクターを同時に生成した方が整合性の高い出力を出す。人間のように「行き来」する必要がなく、全情報を一度に処理できるのがAIの強み。

**実装方法:**
- Skill 2のSKILL.md内に `## モード` セクションを設置
- 自律モード指定時、Skill 2がworld-designerのreferences/も読み込み、抽象脚本＋キャラ設計＋空間設計を一括出力
- 出力後、Skill 2.5をスキップしてSkill 3に直接チェーンする

**統合出力の構造:**
1. プロット骨格＋感情アーク（従来のSkill 2出力）
2. キャラクタープロフィール＋関係図（従来のSkill 2.5 Part A+B）
3. ロケーション一覧＋image_prompt（従来のSkill 2.5 Part C+D）

これにより、人間監査版の非線形な創作プロセスと、完全自律版の線形最適化を同じフォルダ構成で両立する。

---

*各Skillの詳細設計は個別ファイルを参照：*

**設計Skill (v1.0):**
- `skill-1-story-idea-generator.md`
- `skill-2-abstract-script-writer.md`
- `skill-2.5-world-designer.md`
- `skill-3-full-script-writer.md`
- `skill-4-image-prompt-generator.md`
- `skill-5-video-prompt-generator.md`

**実行Skill (v2.0):**
- `skill-6-world-asset-renderer.md` ← 完成
- `skill-7-cut-image-renderer.md` ← 着手前
- `skill-8-cut-video-renderer.md` ← 着手前
- `skill-9-audio-renderer.md` ← 着手前
- `skill-10-drama-editor.md` ← 着手前

**プロジェクト全体計画:**
- `docs/automation-plan.md` — 下流自動化の決定版設計
