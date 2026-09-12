#!/usr/bin/env bash
# Build F4 (STM32F413 / DOS panda) firmware.
#
# Self-sufficient: all F4 hardware infrastructure lives in F4/f4_base/ alongside this
# script. No openpilot_sunny or any other external repo needed on the device.
#
# Strategy:
#   1. f4_base/ is the complete sunnypilot F4 hardware layer (stm32f4 HAL, bxcan, boards,
#      config.h, drivers, crypto, certs, SConscript) — everything except main.c etc.
#   2. Overlay 0.11 panda application files on top (main.c, main_comms.h, health.h,
#      can_comms.h, sys/) so the firmware uses 0.11's safety logic and health packet.
#   3. Patches fix the few incompatibilities between the two layers.
#
# Usage:  bash /data/openpilot/panda/F4/build.sh
#
# On success, copies built binaries to:
#   <panda_root>/board/obj/panda.bin.signed
#   <panda_root>/board/obj/bootstub.panda.bin
# and to the output_dir from config.json.

set -e

F4_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PANDA_SRC="$( dirname "$F4_DIR" )"           # panda submodule root
CONFIG="$F4_DIR/config.json"
PATCHES="$F4_DIR/patches"

# Read config
BUILD_DIR=$(python3 -c "import json; print(json.load(open('$CONFIG'))['build_dir'])")
OUTPUT_DIR=$(python3 -c "import json; print(json.load(open('$CONFIG'))['output_dir'])")

# openpilot root is one level above panda submodule — provides opendbc PYTHONPATH
OPENPILOT_ROOT="$( dirname "$PANDA_SRC" )"

echo "=== NAP F4 panda firmware builder ==="
echo "F4 base:      $F4_DIR/f4_base"
echo "0.11 overlay: $PANDA_SRC (main.c, main_comms.h, health.h, can_comms.h, sys/)"
echo "Build dir:    $BUILD_DIR"
echo "Output dir:   $OUTPUT_DIR"
echo ""

# ── Step 1: f4_base → build dir (sunnypilot F4 hardware layer) ──────────────
echo "[1] Copying F4 base (sunnypilot hardware layer)..."
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR" "$OUTPUT_DIR"
cp -r "$F4_DIR/f4_base/." "$BUILD_DIR/"

# ── Step 2: overlay 0.11 application files on top ───────────────────────────
echo "[2] Overlaying 0.11 application files (main.c, health.h, can_comms.h, sys/)..."
for f in main.c main_comms.h health.h can_comms.h; do
  [ -f "$PANDA_SRC/board/$f" ] && cp "$PANDA_SRC/board/$f" "$BUILD_DIR/board/$f"
done
[ -d "$PANDA_SRC/board/sys" ] && cp -r "$PANDA_SRC/board/sys" "$BUILD_DIR/board/sys"

# ── Step 3: apply compatibility patches ──────────────────────────────────────
echo "[3] Applying patches..."
for patch in patch_can_h patch_can_common patch_main_c patch_main_comms patch_board patch_sign patch_version_hashes patch_ignition_tick; do
    python3 "$PATCHES/${patch}.py" "$BUILD_DIR"
done
# safety.h slim needs PYTHONPATH to find opendbc
PYTHONPATH="$OPENPILOT_ROOT" python3 "$PATCHES/patch_safety.py" "$BUILD_DIR" "$CONFIG"

# ── Step 4: build ─────────────────────────────────────────────────────────────
echo "[4] Building F4 firmware..."
cd "$BUILD_DIR"
PYTHONPATH="$OPENPILOT_ROOT" /usr/local/venv/bin/scons -j4 \
    board/obj/panda.bin.signed board/obj/bootstub.panda.bin

# ── Step 5: copy outputs ──────────────────────────────────────────────────────
echo ""
echo "[5] Copying outputs..."
cp "$BUILD_DIR/board/obj/panda.bin.signed"   "$OUTPUT_DIR/panda.bin.signed"
cp "$BUILD_DIR/board/obj/bootstub.panda.bin" "$OUTPUT_DIR/bootstub.panda.bin"

# Also drop into panda board/obj/ so pandad.py picks them up immediately
mkdir -p "$PANDA_SRC/board/obj"
cp "$OUTPUT_DIR/panda.bin.signed"   "$PANDA_SRC/board/obj/panda.bin.signed"
cp "$OUTPUT_DIR/bootstub.panda.bin" "$PANDA_SRC/board/obj/bootstub.panda.bin"

echo ""
echo "=== Build complete ==="
ls -lh "$OUTPUT_DIR/"
echo ""
SIG=$(python3 -c "
with open('$OUTPUT_DIR/panda.bin.signed','rb') as f:
    f.seek(-128,2); print(f.read(128)[:8].hex())
")
echo "Firmware signature: $SIG"
echo ""
echo "Binaries copied to:"
echo "  $OUTPUT_DIR/"
echo "  $PANDA_SRC/board/obj/"
