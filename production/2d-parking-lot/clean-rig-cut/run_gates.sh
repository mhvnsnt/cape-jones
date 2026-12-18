#!/usr/bin/env bash
# Purple Lot 2D floor gates. Marq approved the v3 rig, hand swap and mouth
# (2026-12-18, "That's way better"), so every later cut must pass all of these.
#   1. check_layer_order.py  - 2D rig layer order (collar behind torso) + swaps
#   2. check_color_key.py    - the purple streetlight keys the whole lot
#   3. blender gate          - Blender/Grease Pencil rig matches the PIL rig
#                              (only when bpy is importable; set BPY=python)
#   4. check_v4_floor.py     - the Dec 18 v4 standalone floor ("make that the
#                              gate"): picture, grade, suit, loudness, true peak,
#                              on the standalone and the TRIPPEDD version
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
$PY check_layer_order.py
$PY check_color_key.py
$PY check_v4_floor.py purple-lot-2d-rig-cut-v5.mp4
$PY check_v4_floor.py deliverables/purple-lot-trippedd.mp4 --lead 60
if ${BPY:-$PY} -c "import bpy" 2>/dev/null; then
  ${BPY:-$PY} blender/bl_cutout_rig.py gate blender/purple_lot_cutout_rig.blend
else
  echo "blender gate: SKIPPED (no bpy here; run with BPY=/path/to/python-with-bpy)"
fi
echo "ALL PURPLE LOT GATES PASS"
