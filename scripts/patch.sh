#!/usr/bin/env bash
set -euo pipefail

# Instance DM Sans (variable) to static weights, then patch with Nerd Fonts
# glyphs. Standard flavor only, matching the single-form upstream font-dm-sans.
# Requires Docker.

# Pinned by digest for reproducibility and supply-chain integrity.
PATCHER_IMAGE="nerdfonts/patcher@sha256:5d7ffcb702a7c14eeda9b107f9dadd6d250dedf9d1f0993d966b4fd8337c47a6"
# fontTools runtime: the patcher image does NOT bundle fontTools.
FONTTOOLS_IMAGE="python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf"
SRC_DIR="${SRC_DIR:-$(pwd)/src}"
BUILD_DIR="${BUILD_DIR:-$(pwd)/build/static}"
OUT_DIR="${OUT_DIR:-$(pwd)/out}"

rm -rf "$BUILD_DIR" "$OUT_DIR"
mkdir -p "$BUILD_DIR" "$OUT_DIR"

# 1. Variable -> 18 statics via fontTools in a pinned python image.
#    Mount SRC_DIR/BUILD_DIR at fixed container paths and derive the env from
#    them, so SRC_DIR/BUILD_DIR overrides are honored (not hardcoded).
docker run --rm \
  -v "$SRC_DIR:/in:Z" \
  -v "$BUILD_DIR:/out:Z" \
  -v "$(pwd)/scripts:/scripts:Z" \
  -e SRC_DIR=/in -e BUILD_DIR=/out \
  "$FONTTOOLS_IMAGE" \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 /scripts/instance.py"

# 2. Patch the statics (Standard flavor). --careful keeps existing glyphs.
docker run --rm \
  -v "$BUILD_DIR:/in:Z" \
  -v "$OUT_DIR:/out:Z" \
  "$PATCHER_IMAGE" --complete --careful

count="$(find "$OUT_DIR" -name '*.ttf' | wc -l | tr -d ' ')"
echo "Patched TTFs produced: $count"
