# AIショートドラマ量産工場 — Skill設計マップ

> **オーナー:** しょうま
> **作成日:** 2026-04-08
> **ステータス:** v1.0 — 設計完了、SKILL.md実装前
> **スコープ:** Skill 1〜5（Skill 6-8は将来フェーズ）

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

### 1.1 現行スコープ（Skill 1〜5）

| # | Skill名 | 機能 | ステータス |
|---|---------|------|-----------|
| 1 | `story-idea-generator` | 企画ネタ生成 | 設計完了 |
| 2 | `abstract-script-writer` | 抽象脚本生成 | 設計完了 |
| 2.5 | `world-designer` | キャラクター＋空間設計 | 設計完了 |
| 3 | `full-script-writer` | 完全脚本生成 | 設計完了 |
| 4 | `image-prompt-generator` | 画像プロンプト生成 | 設計完了 |
| 5 | `video-prompt-generator` | 映像プロンプト生成 | 設計完了 |

### 1.2 将来フェーズ（Skill 6〜8）

| # | Skill名 | 機能 | 備考 |
|---|---------|------|------|
| 6 | `quality-checker` | 品質監査 | パイプライン複数箇所に挿入 |
| 7 | `edit-instruction-generator` | 編集指示書生成 | エディター向けYAML出力 |
| 8 | 未定 | 音声/BGM指示生成 | 必要に応じて追加 |

### 1.3 パイプラインフロー図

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
  [オペレーター:     [オペレーター:
   画像生成AI実行]    映像生成AI実行]
      │               │
      └───────┬───────┘
              ▼
     [エディター: 編集→完パケ→投稿]
```

### 1.4 Skill間のデータ受け渡し

| 渡す側 | 受け取る側 | 渡すデータ |
|--------|-----------|-----------|
| Skill 1 → Skill 2 | ログライン、参考作品、使用する象徴 |
| Skill 2 → Skill 2.5 | 抽象脚本（プロット、感情アーク、必要キャラ数） |
| Skill 2 → Skill 3 | 抽象脚本（3幕構成、形式指定） |
| Skill 2.5 → Skill 3 | キャラプロフィール、関係図、ロケーション一覧 |
| Skill 2.5 → Skill 4 | キャラのビジュアルキーワード、ロケーションのimage_prompt |
| Skill 3 → Skill 4 | 完全脚本（カット表、各カットのビジュアル指示） |
| Skill 3 → Skill 5 | 完全脚本（ト書き、動き、感情指示） |
| Skill 4 → Skill 5 | 各カットのstart_frame/main_frame/environment情報 |

---

## 2. フォルダ構造

```
~/.claude/skills/
├── story-idea-generator/
│   ├── SKILL.md
│   └── references/
│       ├── shouma-philosophy.md
│       └── imprint-scoring-guide.md
│
├── abstract-script-writer/
│   ├── SKILL.md
│   └── references/
│       ├── shouma-philosophy.md
│       ├── story-structures.md
│       └── emotion-arc-patterns.md
│
├── world-designer/
│   ├── SKILL.md
│   └── references/
│       ├── shouma-philosophy.md
│       ├── character-depth-guide.md
│       └── location-design-guide.md
│
├── full-script-writer/
│   ├── SKILL.md
│   └── references/
│       ├── bible-vertical-short.md    ← 縦型ショートドラマの聖書
│       ├── bible-drama-30min.md       ← 将来追加
│       └── bible-movie.md            ← 将来追加
│
├── image-prompt-generator/
│   ├── SKILL.md
│   └── references/
│       └── image-prompt-best-practices.md
│
└── video-prompt-generator/
    ├── SKILL.md
    └── references/
        ├── kling-prompt-guide.md      ← Klingのプロンプト構文ガイド
        ├── sora-prompt-guide.md       ← 将来追加
        └── runway-prompt-guide.md     ← 将来追加
```

---

## 3. 構築優先順位

| 順番 | Skill | 理由 |
|------|-------|------|
| 1st | Skill 2 `abstract-script-writer` | 脳ファイルPhase Aで最優先。Claude Skillsとの親和性が最も高い |
| 2nd | Skill 2.5 `world-designer` | キャラ＋空間が定義されないとSkill 3以降が動けない |
| 3rd | Skill 3 `full-script-writer` | 聖書テンプレート（PDF既存）をreferencesに格納して稼働 |
| 4th | Skill 1 `story-idea-generator` | 上流だが、初期はしょうまが手動でネタを出しても回る |
| 5th | Skill 4 `image-prompt-generator` | Skill 3の完全脚本がないと動かない |
| 6th | Skill 5 `video-prompt-generator` | Skill 4の画像がないと動かない |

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

### 5.4 自律版で各Skillに追加されるscripts/

| Skill | scripts/に追加されるもの | API接続先 |
|-------|----------------------|----------|
| Skill 1 | なし（出力はテキスト。自動で次へ渡すのみ） | — |
| Skill 2 | なし（同上） | — |
| Skill 2.5 | `generate-reference-images.py` | Nanobananapro API（画像生成） |
| Skill 3 | なし（出力はテキスト） | — |
| Skill 4 | `generate-cut-images.py` | Nanobananapro API（画像生成） |
| Skill 5 | `generate-cut-videos.py` | Kling API（映像生成） |
| 共通 | `call-next-skill.py` | Claude API（次Skill呼び出し） |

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
- `skill-1-story-idea-generator.md`
- `skill-2-abstract-script-writer.md`
- `skill-2.5-world-designer.md`
- `skill-3-full-script-writer.md`
- `skill-4-image-prompt-generator.md`
- `skill-5-video-prompt-generator.md`
