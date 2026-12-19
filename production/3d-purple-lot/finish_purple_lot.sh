#!/bin/bash
set -e
cd "$(dirname "$0")"
FF=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null || true)
if [ -z "$FF" ] || [ ! -x "$FF" ]; then FF="$HOME/workspace/tools/ffmpeg-static/ffmpeg"; fi
if [ ! -x "$FF" ]; then FF="$(command -v ffmpeg)"; fi
python3 grade_purple_lot_3d.py render-frames graded-frames
"$FF" -y -framerate 24 -i graded-frames/f%04d.png -i ../2d-parking-lot/clean-rig-cut/deliverables/purple-lot-track.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest purple-lot-3d-r1.mp4
~/workspace/tools/blender-5.0.1-linux-x64/blender -b --python gate_purple_lot_3d.py -- purple_lot_3d.blend purple-lot-3d-r1.mp4 || true
ls -lh purple-lot-3d-r1.mp4
