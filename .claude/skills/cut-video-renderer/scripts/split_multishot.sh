#!/usr/bin/env bash
# split_multishot.sh — FFmpeg stream-copy で Multi-shot raw mp4 を shot 境界で分割
#
# Usage:
#   split_multishot.sh <raw_mp4> <output_prefix> <boundary1> [boundary2 ...]
#
# 例:
#   split_multishot.sh G1__raw.mp4 G1 3.0
#     → G1__shotA.mp4 (0〜3.0s)
#       G1__shotB.mp4 (3.0〜end)
#
#   split_multishot.sh G2__raw.mp4 G2 3.0 6.0
#     → G2__shotA.mp4 (0〜3.0s)
#       G2__shotB.mp4 (3.0〜6.0s)
#       G2__shotC.mp4 (6.0〜end)
#
# 再エンコードなし (stream copy) なので劣化ゼロ・1秒未満で完了。

set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <raw_mp4> <output_prefix> <boundary1> [boundary2 ...]" >&2
  exit 1
fi

RAW_MP4="$1"
PREFIX="$2"
shift 2

if [[ ! -f "$RAW_MP4" ]]; then
  echo "ERROR: raw mp4 not found: $RAW_MP4" >&2
  exit 1
fi

# 境界 + (sentinel for last shot end = -1 means until end)
BOUNDARIES=("$@")
N_BOUNDARIES=${#BOUNDARIES[@]}
N_SHOTS=$((N_BOUNDARIES + 1))

# Shot label: A, B, C, ...
LABELS=(A B C D E F G H)
if [[ $N_SHOTS -gt ${#LABELS[@]} ]]; then
  echo "ERROR: too many shots ($N_SHOTS), max ${#LABELS[@]}" >&2
  exit 1
fi

OUT_DIR=$(dirname "$RAW_MP4")

PREV=0
for ((i=0; i<N_SHOTS; i++)); do
  LABEL="${LABELS[$i]}"
  OUT="$OUT_DIR/${PREFIX}__shot${LABEL}.mp4"

  if [[ $i -lt $N_BOUNDARIES ]]; then
    END="${BOUNDARIES[$i]}"
    DUR=$(awk "BEGIN { printf \"%.3f\", $END - $PREV }")
    ffmpeg -nostdin -y -ss "$PREV" -t "$DUR" -i "$RAW_MP4" -c copy -avoid_negative_ts make_zero "$OUT" \
      2>/dev/null
    echo "  split: $OUT  (${PREV}s → ${END}s, ${DUR}s)"
    PREV="$END"
  else
    # 最終 shot は -t 不要 (ffmpeg は EOF まで copy)
    ffmpeg -nostdin -y -ss "$PREV" -i "$RAW_MP4" -c copy -avoid_negative_ts make_zero "$OUT" \
      2>/dev/null
    echo "  split: $OUT  (${PREV}s → end)"
  fi
done

echo "DONE: $N_SHOTS shots written to $OUT_DIR/${PREFIX}__shot{A,B,...}.mp4"
