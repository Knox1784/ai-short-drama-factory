#!/usr/bin/env bash
# 新規作品スキャフォルダ作成
#
# Usage:
#   scripts/new_production.sh <slug> [title]
#
# 例:
#   scripts/new_production.sh 2026-04-27-daishogun-ep01 "大将軍の初陣 第1話"
#
# 動作:
#   - slug から作成日を抽出して productions/YYYY/MM/<slug>/ を作る
#   - 00_inputs/ 〜 90_final/ サブディレクトリを掘る
#   - manifest.json 雛形を lib/manifest.py 経由で生成

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ $# -lt 1 ]; then
  echo "Usage: $0 <slug> [title]" >&2
  echo "  slug must match: YYYY-MM-DD-kebab-name" >&2
  exit 1
fi

SLUG="$1"
TITLE="${2:-$SLUG}"

if [[ ! "$SLUG" =~ ^([0-9]{4})-([0-9]{2})-[0-9]{2}-[a-z0-9-]+$ ]]; then
  echo "ERROR: slug が YYYY-MM-DD-kebab-name 形式に合いません: $SLUG" >&2
  exit 1
fi
YEAR="${BASH_REMATCH[1]}"
MONTH="${BASH_REMATCH[2]}"

PROD_DIR="$PROJECT_ROOT/productions/$YEAR/$MONTH/$SLUG"

if [ -e "$PROD_DIR" ]; then
  echo "ERROR: 既に存在: $PROD_DIR" >&2
  exit 1
fi

mkdir -p "$PROD_DIR"/{00_inputs,10_references/characters,10_references/locations,20_cut_images,30_cut_videos,40_audio/dialogue,40_audio/sfx,40_audio/bgm,50_edit/proxies,90_final}

# manifest.json 雛形を Python 経由で生成
PYTHONPATH="$PROJECT_ROOT/lib" python3 - <<PY
import sys, json
sys.path.insert(0, "$PROJECT_ROOT/lib")
import manifest
m = manifest.new_manifest_skeleton(
    production_id="$SLUG",
    title="$TITLE",
)
manifest.save_atomic("$PROD_DIR", m)
print("manifest.json schema OK")
PY

echo "✅ 作成: $PROD_DIR"
echo ""
echo "次のステップ:"
echo "  1. Skill 2.5/3/4/5 の出力を $PROD_DIR/00_inputs/ に置く"
echo "     (world.md / full-script.md / image-prompts.yaml / video-prompts.md)"
echo "  2. Phase 1 着手 → world-asset-renderer Skill で参照画像生成"
