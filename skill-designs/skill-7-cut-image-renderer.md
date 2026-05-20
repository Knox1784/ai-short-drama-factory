# Skill 7: cut-image-renderer — 個別設計書

> **Skill名:** `cut-image-renderer`
> **機能:** Skill 4 の `image-prompts.yaml` を消費し、各カットの **start_frame.png** と **main_frame.png** を実生成
> **構築優先度:** 2nd（Skill 6 の参照画像を消費して Skill 8 へ橋渡し）
> **前工程:** Skill 4 `image-prompt-generator`（プロンプトを書く）／Skill 6 `world-asset-renderer`（参照画像を生成）
> **後工程:** Skill 8 `cut-video-renderer`（カット静止画から映像生成）
> **実行モデル:** Pythonスクリプト（API呼び出し）。Skill 6 と同じ実行レイヤー、共通エンジン adapter を再利用

---

## 1. このSkillが解決する問題

Skill 4 はカットごとに「`<<<character:shoma:phase_01_slave>>>` `<<<location:loc_02_camp_night>>>` + 行動・感情・カメラ画角の英語プロンプト」を YAML で書くが、実画像は生成しない。これまでは Midjourney / Flux UI で1枚ずつ手作業で参照画像を貼って生成していた。

その手作業が量産のボトルネック（1作品60枚 × 月100本 = 6,000枚/月）。Skill 7 は **Skill 4 の YAML を読み、タグを実ファイルパスに解決し、API 経由で start_frame / main_frame を一括生成**する。

### Skill 6 との関係（命名ペア再確認）

- **Skill 4 (image-prompt-generator) ↔ Skill 7 (cut-image-renderer)** が `-generator ↔ -renderer` ペア
- Skill 6 は Skill 2.5 のペア。Skill 7 は **Skill 6 の出力を入力素材として使う**（character refs と location refs）

---

## 2. 入力

| 項目 | 必須/任意 | 形式 | 説明 |
|------|----------|------|------|
| `00_inputs/image-prompts.yaml` | 必須 | YAML | Skill 4 の出力 verbatim。各カットの start_frame/main_frame プロンプト + reference_assets タグ |
| `manifest.json` | 必須 | JSON | Skill 6 が更新済みの characters[].phases[].ref_image / locations[].ref_image を解決に使う |
| `00_inputs/world.md` | 必須 | Markdown | character の **face_refs**（しょうま投影キャラの本人顔写真リスト）を読む |
| `10_references/characters/*.png` | 必須 | PNG | Skill 6 出力。Phase 1 三面図 |
| `10_references/locations/*.png` | 必須 | PNG | Skill 6 出力。空間 |
| `10_references/source_faces/*.jpg/png` | 主人公キャラがある場合 必須 | image | しょうま本人の顔素材（face_refs で参照される） |
| `--engine` | 任意 | enum | `nanobanana` / `gpt-image-2`。**主人公出演カットは Pro 推奨** |
| `--review` | 任意 | flag | 1枚生成ごとに operator y/n/r 確認 |
| `--max-cost` | 任意 | float | 累積コスト USD 上限 |
| `--filter` | 任意 | string | 特定 cut_id のみ生成（テスト用、`--filter 1-S1-C1` 等） |

---

## 3. 出力

### ファイルアセット

| 種別 | パス | フォーマット | 用途 |
|------|------|-------------|------|
| カット開始フレーム | `20_cut_images/{cut_id}/start_frame.png` | 9:16, 1024×1536 推奨 | Skill 8 の image-to-video 入力 |
| カット主要フレーム | `20_cut_images/{cut_id}/main_frame.png` | 同上 | Skill 8 の image-to-video 入力 / 編集時のフォールバック |

### manifest 更新

```json
"cuts": [
  {
    "cut_id": "1-S1-C1",
    "phase_id": "phase_01_slave",
    "location_id": "loc_01_slave_quarters",
    "duration_sec": 3.0,
    "on_screen_speakers": ["shoma"],
    "images": {
      "start_frame": "20_cut_images/1-S1-C1/start_frame.png",
      "main_frame": "20_cut_images/1-S1-C1/main_frame.png"
    },
    "history": [
      {"stage": "cut_images", "engine": "nanobanana", "ts": "...", "status": "ok", "cost_usd": 0.268}
    ]
  }
]
```

`stages.cut_images.status` を pending → in_progress → complete に推移。

---

## 4. **Identity Stack methodology（核心）**

主人公（しょうま投影キャラ）出演カットの顔一貫性を保つために、各カット生成時に **3層の identity anchor** を multi-ref で同時注入する：

```
[ source_faces 3〜6枚 ]      ← しょうま本人の生顔（front/3q/profile + 表情）
       ↓ + 
[ Phase 1 三面図 1枚 ]       ← Skill 6 出力。衣装・体格・キャラ化された顔の anchor
       ↓ +
[ location ref 1枚 ]         ← Skill 6 出力。背景の anchor
       ↓
[ start_frame.png + main_frame.png ]
```

**計 5〜8 inline_data / カット**（Pro 上限 14 の半分以下に抑える）。

### なぜ二重 anchor か

- Phase 1 三面図単体だと **drift する**（複数カットで微妙に顔が異なる）
- source_faces を毎カット直接注入することで、cut level で再 anchor。LoRA/DreamBooth と同じ哲学を multi-ref API で実現
- Phase 1 三面図は「**衣装・ポーズの翻訳器**」として機能する（source_faces だけだと衣装情報がない）

### プロンプト規律

`<<<character>>>` `<<<location>>>` タグを除去した残りのテキスト＝行動・感情・カメラ画角・光のみ。**顔・髪・目・表情・年齢・人種は一切記述しない**（Skill 6 と同じ規律）。

### refs 構築アルゴリズム

```python
def build_refs(cut, manifest, world_md):
    refs = []
    
    # Layer 1: source_faces (主人公キャラの face_refs から)
    for char_tag in cut['reference_assets']['characters']:
        char_name = parse(char_tag)['name']
        char_world = find_in_world_md(char_name)
        if char_world.get('face_refs'):
            refs.extend(char_world['face_refs'][:6])  # 上限6枚（Pro余裕）
    
    # Layer 2: Phase 1 character refs
    for char_tag in cut['reference_assets']['characters']:
        ref_img = resolve_tag(char_tag, manifest)  # → 10_references/characters/...png
        refs.append(ref_img)
    
    # Layer 3: location ref
    loc_tag = cut['reference_assets']['location']
    loc_ref = resolve_tag(loc_tag, manifest)
    refs.append(loc_ref)
    
    return refs[:14]  # Pro 公式上限
```

### face_refs 解決の優先順位

1. **phase レベル** — 当該 phase 専用の face_refs（特定の表情・角度を強制したい時）
2. **character レベル** — character 全体共通の face_refs
3. **なし** — 例: chun（副将）は face_refs 未定義なら source_faces を渡さない（normal 生成）

---

## 5. 人間（しょうま）の判断ポイント

| 判断内容 | 判断基準 | --review モードで聞かれる質問 |
|---------|---------|---------|
| **顔の identity 強度** | 「source_faces の本人と認識できるか（カット間で一貫しているか）」 | y/n/r |
| 行動・感情の表現 | 「Skill 4 の prompt 通りに動作・表情が出ているか」 | y/n/r |
| 構図とカメラ画角 | 「ECU/CU/MS/LS の指定通り、被写界深度も適切か」 | y/n/r |
| キャラと空間の合成 | 「キャラが location に自然に立っているか、合成感がないか」 | y/n/r |
| 光と雰囲気 | 「焚き火の橙色・牢獄の暗さ等、感情と一致しているか」 | y/n/r |

`r` = 同じプロンプト + refs で再生成。プロンプト修正したい場合は image-prompts.yaml を更新してから rerun。

### エンジン選択ルール

| 対象カット | 推奨エンジン | 理由 |
|---|---|---|
| **shoma 出演（face_refs あり）** | `nanobanana` Pro 必須 | source_faces を multi-ref で送れる唯一の選択肢 |
| chun のみ出演 | どちらも可 | 副将は識別可能性が緩い |
| location only / インサート（手の超接写など） | どちらも可 | 顔が映らないので |
| 戦場・暴力描写を含む | `nanobanana` Pro | safetySettings BLOCK_ONLY_HIGH で moderation 緩和 |

迷ったら **Pro 統一**。コストは高いが（$0.134/枚 vs $0.063/枚）、量産時の品質ばらつきが致命的損失なので投資。

---

## 6. references/ に格納すべき資料

| ファイル名 | 内容 | 行数目安 |
|-----------|------|---------|
| 既存 `references/nanobanana.md` を共有 | Pro / Flash 仕様（Skill 6 で執筆済み） | — |
| 既存 `references/gpt-image-2.md` を共有 | OpenAI 仕様（Skill 6 で執筆済み） | — |
| `references/cut-image-best-practices.md`（**新規・任意**） | カット画像生成のドメイン知識：start_frame と main_frame の書き分け、reuse_from の活用、identity 維持 Tips | 60-100行 |

エンジン参照は Skill 6 と完全共有。adapter ファイルもそのまま再利用（multi-ref 対応済）。

---

## 7. scripts/ に格納するコード

| ファイル | 役割 |
|---------|------|
| `scripts/render_cuts.py` | オーケストレータ：image-prompts.yaml パース → tag 解決 → Identity Stack 構築 → adapter 呼出 → PNG 保存 → manifest 更新 |
| `scripts/engines/nanobanana.py` | Skill 6 と完全共通（symlink or import path 共有） |
| `scripts/engines/gpt_image_2.py` | 同上 |

`scripts/engines/` は Skill 6 と物理共有 or 再 import する。実装方針は **`.claude/skills/cut-image-renderer/scripts/engines/` を Skill 6 ディレクトリへの symlink** にする（DRY、エンジン仕様変更時に二重メンテ不要）。

---

## 8. 冪等性

`manifest.cuts[*].images.start_frame` / `main_frame` が non-null かつ実 PNG が存在 → skip。
全カット rerun したい場合は該当 PNG を削除 + manifest の `images.*` を null にしてから再実行。
特定カットのみ再生成: `--filter 1-S1-C4` 等で明示。

---

## 9. ステージ更新

| state | 条件 |
|---|---|
| `pending` | 初期状態 |
| `in_progress` | 1枚以上生成済み、未完了 cut あり |
| `complete` | 全 cut で start_frame.png + main_frame.png が揃った |
| `failed` | 全カット失敗（generated == 0） |

---

## 10. エラー対応

| エラー | 対応 |
|---|---|
| `image-prompts.yaml が見つかりません` | Skill 4 を先に走らせる |
| `タグ解決失敗 <<<character:shoma:phase_01_slave>>> → ref_image=null` | Skill 6 を当該アセットだけ rerun (`--filter shoma`) |
| `face_refs に書いた image が source_faces/ に無い` | Drive から DL 漏れ → `gdown` で追加 |
| `moderation_blocked`（戦場の刃物・血など） | プロンプトを softer に書き直す（Skill 4 出力を編集 → rerun） |
| `Pro free tier quota=0` | billing 有効化（Tier 1 必須） |
| `inline_data > 7MB`（face_refs の重い JPEG） | 当該画像を ImageMagick で圧縮 or 別画像に差替 |

---

## 11. Skill 4 出力との契約

Skill 7 は image-prompts.yaml が以下を満たすことを期待する：

1. `cut_number` または `cut_id` フィールドが各 entry に必須
2. `reference_assets.characters[*].tag` が `<<<character:NAME:PHASE_ID>>>` 形式
3. `reference_assets.location.tag` が `<<<location:LOC_ID>>>` 形式
4. `start_frame.prompt` / `main_frame.prompt` が**英語**で書かれている
5. プロンプト本文に `<<<character>>>` `<<<location>>>` タグが冒頭に置かれる（Skill 7 が除去する）
6. `environment.reuse_from` で同一ロケの先行カット参照可（Skill 7 は location ref をスキップして直接 symlink）

これら契約を破る Skill 4 出力は Skill 7 が validate して fail する。

---

## 12. 後続ステージとの契約

Skill 8 (cut-video-renderer) は `manifest.cuts[*].images.start_frame` および `main_frame` を image-to-video の入力に使う。
Skill 7 出力は **9:16 縦型 PNG** で **1024×1536 推奨**（Skill 8 の Kling Omni / Seedance がこの解像度を要求）。

---

## 13. なぜ別 Skill か（Skill 6 拡張ではなく）

Skill 6 と Skill 7 は実行レイヤー（Python+API）は共通だが：
- **入力契約が違う**: Skill 6 は world.md（character/location ブロック）、Skill 7 は image-prompts.yaml（cut 単位の prompt + tag）
- **出力単位が違う**: Skill 6 はキャラ × phase の単発 PNG、Skill 7 はカット × 2 frame
- **参照解決ロジックが違う**: Skill 6 は face_refs を直接読むだけ、Skill 7 は **Identity Stack（source_faces + Phase 1 ref + location ref を組み合わせ）**
- **数量規模が違う**: Skill 6 は 1作品 6〜15枚、Skill 7 は 1作品 60枚（10倍）

混ぜると SKILL.md が「初期素材生成と量産の両方」に分裂する。Skill 6 ⇄ Skill 7 はチェーン位置で分離されるべき。

---

## 14. 実装中の運用ルール

- **3点セット同期**: 本設計書 + `.claude/skills/cut-image-renderer/SKILL.md` + `skill-design-map.md`
- **Skill 6 アダプタを共有**: `scripts/engines/` は symlink で Skill 6 とリンク。エンジン仕様変更時の DRY を確保
- **face_refs 規律遵守**: テキストプロンプトに顔・表情の記述は書かない（Skill 6 同じ）
