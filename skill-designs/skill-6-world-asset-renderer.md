# Skill 6: world-asset-renderer — 個別設計書

> **Skill名:** `world-asset-renderer`
> **機能:** Skill 2.5 のキャラ/空間プロンプトから**実画像（PNG）を生成**して`10_references/` に保存
> **構築優先度:** 1st（Skill 7 cut-image-renderer の参照素材を提供する起点）
> **前工程:** Skill 2.5 `world-designer`（プロンプトを書く）
> **後工程:** Skill 7 `cut-image-renderer`（参照画像を消費）
> **実行モデル:** Pythonスクリプト（API呼び出し）。ルールMDのみで完結する Skill 1〜5 とは性質が異なる

---

## 1. このSkillが解決する問題

Skill 2.5 はキャラ三面図・場面・空間の image_prompt を**テキストで設計**するが、実画像は生成しない。これまではしょうまが Midjourney / Flux Web UI に手で貼って作っていた。

その手作業が量産のボトルネック。Skill 6 は **Skill 2.5 の出力を消費して、API 経由で参照画像群を一括生成**する。

**なぜ Skill 2.5 を拡張せず別Skillにしたか:**
1. **実行モデルが違う** — Skill 2.5 はルールMD only / Skill 6 は Python+API
2. **ライフサイクルが違う** — プロンプト設計は安定 / API endpoint は頻繁に変わる
3. **失敗コストが違う** — 設計はゼロ円リトライ / 生成は API 課金
4. **オペ動線が違う** — 設計を確認 → 課金して実行、を分けたい

混ぜると SKILL.md が二重人格化する。詳細は `docs/automation-plan.md` 第2節「設計方針」参照。

---

## 2. 入力

| 項目 | 必須/任意 | 形式 | 説明 |
|------|----------|------|------|
| `00_inputs/world.md` | 必須 | Markdown | Skill 2.5 の出力 verbatim。`character_reference_sheet.phase_sheets[*]` と location の `image_prompt` を抽出する |
| `manifest.json` | 必須 | JSON | 作品の単一の真実。characters/locations 配列が初期化済みである必要 |
| `--engine` | 任意 | enum | `nanobanana` / `gpt-image-2`。デフォルトは manifest.stages.references.engine、未指定なら `gpt-image-2` |
| `--review` | 任意 | flag | 1枚生成ごとに operator に y/n/r 確認を求める（人間監査モード） |
| `--max-cost` | 任意 | float | 累積コスト USD 上限。超えたら abort |
| `--filter` | 任意 | string | 特定キャラ/ロケのみ生成（例: `--filter shoma` で shoma の全 phase のみ） |

### 入力契約（Skill 2.5の出力に対する期待）

Skill 2.5 が world.md に書く構造：

```yaml
# キャラ
character:
  name: shoma
  visual_keywords:        # 不変要素（英語）
    - young East Asian male
    - sharp dark eyes
  phase_sheets:
    - phase_id: phase_01_isolated
      image_prompt:       # この phase 専用の生成プロンプト
        prompt: ...
        negative_prompt: ...
        style: photorealistic
        aspect_ratio: "1:1"

# ロケーション
location:
  loc_id: loc_01_takashi_room
  image_prompt:
    prompt: ...
    negative_prompt: ...
    style: photorealistic
    aspect_ratio: "9:16"
```

---

## 3. 出力

### ファイルアセット

| 種別 | パス | フォーマット | 用途 |
|------|------|-------------|------|
| キャラ参照 | `10_references/characters/{name}__{phase_id}.png` | 1:1, 1024×1024 推奨 | Skill 7 の `<<<character:name:phase_id>>>` で参照 |
| ロケ参照 | `10_references/locations/{loc_id}.png` | 9:16, 1024×1820 推奨 | Skill 7 の `<<<location:loc_id>>>` で参照 |

### manifest 更新

各画像生成成功時：

```json
{
  "characters": [{
    "name": "shoma",
    "phases": [{
      "phase_id": "phase_01_isolated",
      "ref_image": "10_references/characters/shoma__phase_01_isolated.png",
      "engine": "gpt-image-2",
      "generated_at": "2026-04-27T10:30:00+00:00"
    }]
  }],
  "locations": [{ ... 同様 ... }]
}
```

加えて各 cut の `history` に generation log を append（cost / status / engine / ts）。stages.references.status を pending → in_progress → complete に進める。

---

## 4. 人間（しょうま）の判断ポイント

| 判断内容 | 判断基準 | --review モードで聞かれる質問 |
|---------|---------|---------|
| キャラの顔の一貫性 | 「同じ人物に見えるか（複数 phase 間で）」 | y/n/r |
| ビジュアルキーワードの実現度 | 「Skill 2.5 で書いた英語キーワードが反映されているか」 | y/n/r |
| しょうまの身体性のエコー | 「キャラにしょうまの身体的特徴（目を逸らす癖など）が出ているか」 | y/n/r |
| ロケの雰囲気と物語感情の一致 | 「第1幕の閉塞感が空間に出ているか」 | y/n/r |
| エンジン選択の妥当性 | 「主人公は Nanobanana Pro、副将・ロケは任意」 | engine切替再生成 |
| **顔の identity 強度（face_refs 利用時）** | 「source_faces の本人と認識できるか」 | y/n/r、不足ならエンジン替えるか refs 増やす |

`r` = 同じプロンプトで再生成。プロンプトを修正したい場合は world.md を更新してから rerun。

### 4.1 エンジン選択ルール（2026-04-29 確定）

| 対象 | 推奨エンジン | 必須度 | 理由 |
|---|---|---|---|
| **主人公キャラ（face_refs あり）** | `nanobanana` Pro = `gemini-3-pro-image-preview` | **必須** | multi-ref 14枚 + identity 保持。gpt-image-1 /edits の single-ref では本人認識可能な顔まで追い込めない |
| 副将・端役（face_refs なし） | どちらも可 | 任意 | 品質互角、コストで判断 |
| ロケーション | どちらも可 | 任意 | プロンプト追従は gpt-image-2、雰囲気は Pro |
| 戦争・歴史物（人物登場） | `nanobanana` Pro | 推奨 | `safetySettings: BLOCK_ONLY_HIGH` で moderation 緩和、`personGeneration` 不要 |

**face_refs 利用時のテキストプロンプト規則:**
- ✅ 衣装・小道具・ポーズ・構図・ライティング・スタイル・三面図構成 → 詳細記述する
- ❌ 顔・表情・目・瞳・眉・髪・肌・年齢・人種 → **記述しない**（ref 画像から identity 信号を取るので、テキストと conflict すると顔がブレる）
- visual_keywords 配列も同様に「身体・服装」のみ。顔・髪関連は空にする

公式 Google docs は「顔詳細をテキストで記述すべき」と逆推奨だが、本プロジェクトの体感（複数試行）では `Maintain exact facial identity...` 系のアンカー文を入れると Pro でも顔が崩れる。理由は推測：refs と prompt の両方から identity 信号を入れると、prompt 側の単語が ref と微妙に異なる場合に Pro が conflict 解消で顔特徴を一般化する方向に動く。ref のみが identity 信号 = 一意で安定。

---

## 5. references/ に格納すべき資料

| ファイル名 | 内容 | 行数目安 |
|-----------|------|---------|
| `references/nanobanana.md` | Gemini Nanobanana Pro の endpoint, auth, request schema, polling, content moderation handling, 単価 | 80-120行 |
| `references/gpt-image-2.md` | OpenAI gpt-image-2 (またはgpt-image-1) の同等情報 | 80-120行 |

エンジン追加時はこのリストに新しい reference を追加し、`scripts/engines/<engine>.py` を作成する。

---

## 6. scripts/ に格納するコード

| ファイル | 役割 |
|---------|------|
| `scripts/render_references.py` | オーケストレータ：world.md パース → engine 解決 → adapter 呼び出し → PNG 保存 → manifest 更新 |
| `scripts/engines/nanobanana.py` | Nanobanana Pro adapter |
| `scripts/engines/gpt_image_2.py` | OpenAI 画像系モデル adapter |

すべての engine adapter は同じインターフェースを実装：

```python
def generate(
    prompt: str,
    negative_prompt: str | None,
    aspect_ratio: str,             # "1:1" / "9:16"
    output_path: Path,
    refs: list[Path] | None = None,  # 参照画像（multi-ref入力用、Skill 7で使う）
) -> dict:
    # 戻り値: {"ok": bool, "file": Path|None, "cost_usd": float, "error": str|None, "engine_meta": {...}}
```

---

## 7. Edge Cases

| ケース | 対応方針 |
|--------|---------|
| ref がすでに manifest に登録済み | 標準: skip（冪等）。`--force` で上書き再生成 |
| OFF/V.O./FILTER の話者 | 元々画像不要なので生成スキップ（Skill 2.5 の visibility ルール準拠） |
| API content moderation 拒否 | history に `moderation_blocked` 記録、operator にプロンプト改訂候補3つ提示。manifest の status は `failed` |
| API rate limit (429) | 指数バックオフ 2/8/30秒で3回リトライ、それでも失敗なら `failed` 記録 |
| 部分失敗（10枚中3枚失敗） | 完了したものは保持、`stages.references.status = in_progress` のまま、`--retry-failed` で再開可能 |
| `--max-cost` 超過 | 即時 abort、その時点までの結果は保持。再開可 |
| world.md の image_prompt が空 | 警告して skip、Skill 2.5 修正を促す |
| アスペクト比違反（キャラに 9:16 等） | engine reference に従い自動修正 or 警告（gpt-image-2 は 1:1/3:2/2:3 のみサポート等） |
| 並列実行 | `lib/manifest.py` の lock 機構が race を防ぐ。同じ作品を別プロセスで叩いても安全 |
| エンジンが応答しない（タイムアウト） | adapter 内で 60秒タイムアウト、リトライ後 `failed` |

---

## 8. Skill 2.5 との関係（再掲）

```
Skill 2.5 (world-designer)              Skill 6 (world-asset-renderer)
    ┃                                       ┃
    ┃ 出力: world.md                        ┃ 入力: world.md (verbatim)
    ┃   - キャラ phase_sheets               ┃ 出力: 10_references/*.png
    ┃   - location image_prompt             ┃ 副作用: manifest 更新
    ┃                                       ┃
    └───────────── ペア ────────────────────┘
       設計（無料・無限リトライ）       実行（API課金・冪等）
```

Skill 2.5 を修正したら Skill 6 を rerun → 該当アセットだけ再生成される（manifest が状態を覚えているため）。
