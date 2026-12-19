"""Render frames of purple_lot_3d.blend to PNGs.

  python render_purple_lot_3d.py <blend> <out_dir> <first> <last> [samples] [step]

Frames already on disk are skipped, so a stopped render picks up where it left off.
Frames 469-480 are the hard cut to black and are written as black without rendering.
"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
blend, out, f0, f1 = a[0], a[1], int(a[2]), int(a[3])
samples = int(a[4]) if len(a) > 4 else 24
step = int(a[5]) if len(a) > 5 else 1
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
sc = bpy.context.scene
sc.cycles.samples = samples
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.render.use_persistent_data = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transparent_max_bounces = 4
os.makedirs(out, exist_ok=True)
for f in range(f0, f1 + 1, step):
    p = os.path.join(out, f"f{f:04d}.png")
    if os.path.exists(p):
        continue
    if f >= 469:
        import numpy as np
        img = bpy.data.images.new("blk", 1280, 720)
        img.pixels = [0.0, 0.0, 0.0, 1.0] * (1280 * 720)
        img.filepath_raw = p
        img.file_format = "PNG"
        img.save()
        continue
    sc.frame_set(f)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("frame", f, flush=True)
