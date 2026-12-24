#!/usr/bin/env python3
"""Slice a 3-panel drawn in-between sheet -> ib-XXX.png cells.
Magenta key, palette lock cowl (90,30,90), registration to anchor-interp
bbox (uniform scale, single resample), gate json + QC metrics.
Usage: process_ib.py <sheet> <i1> <i2> <i3>   — Muse Cape"""
import json, os, sys
import numpy as np
from PIL import Image
B = os.path.expanduser("~/workspace/cape-jones-rig")
specs = {s["i"]: s for s in json.load(open(f"{B}/assets/inbetween-path/specs.json"))}

def bbox_alpha(im):
    a = np.asarray(im.split()[3])
    ys, xs = np.where(a > 10)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)

def ahash16(im):
    g = im.convert("RGBA")
    bg = Image.new("RGBA", g.size, (0, 0, 0, 255)); bg.alpha_composite(g)
    small = np.asarray(bg.convert("L").resize((16, 16), Image.LANCZOS), dtype=float)
    return (small > small.mean()).flatten()

def process(panel, spec):
    a = np.asarray(panel.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    magenta = (r > 150) & (b > 150) & (r - g > 70) & (b - g > 70)
    alpha = np.where(magenta, 0, 255).astype(np.uint8)
    # despill: magenta-tinted edge pixels -> neutralise pink fringe
    fringe = (~magenta) & (r - g > 60) & (b - g > 60)
    a[fringe] = np.minimum(a[fringe], a[fringe][:, [1, 1, 1]] + 30)
    img = Image.fromarray(np.dstack([a.astype(np.uint8), alpha]), "RGBA")
    bb = bbox_alpha(img)
    fig = img.crop(bb)
    # anchor-interp registration target
    targets = []
    for f in (spec["a_file"], spec["b_file"]):
        targets.append(bbox_alpha(Image.open(os.path.join(B, f)).convert("RGBA")))
    th = sum(t[3] - t[1] for t in targets) / 2
    ttop = sum(t[1] for t in targets) / 2
    tcx = sum((t[0] + t[2]) / 2 for t in targets) / 2
    scale = th / fig.height
    nw, nh = max(1, round(fig.width * scale)), max(1, round(fig.height * scale))
    fig = fig.resize((nw, nh), Image.LANCZOS)  # single resample
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    canvas.alpha_composite(fig, (round(tcx - nw / 2), round(ttop)))
    # palette lock: dominant purple mode -> (90,30,90) by shifting purple px
    arr = np.asarray(canvas).astype(int)
    r, g, b, al = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    purple = (al > 200) & (b > g + 25) & (r > g + 15) & (r < 170) & (b < 190)
    mode_before = None
    if purple.sum() > 500:
        cols = arr[purple][:, :3] // 8 * 8
        vals, counts = np.unique(cols, axis=0, return_counts=True)
        mode = vals[counts.argmax()].astype(int) + 4
        mode_before = mode.tolist()
        delta = np.array([90, 30, 90]) - mode
        if np.abs(delta).max() <= 28:
            arr[purple, :3] = np.clip(arr[purple, :3] + delta, 0, 255)
    canvas = Image.fromarray(arr.astype(np.uint8), "RGBA")
    out = f"{B}/assets/inbetween-path/ib-{spec['i']:03d}.png"
    canvas.save(out)
    # QC
    ha = ahash16(canvas)
    dists = {}
    for k, f in (("a", spec["a_file"]), ("b", spec["b_file"])):
        dists[k] = int((ha != ahash16(Image.open(os.path.join(B, f)))).sum())
    semi = int(((arr[..., 3] > 10) & (arr[..., 3] < 245)).sum())
    gate = {"cowl_target": [90, 30, 90], "source": "drawn-inbetween-sheet",
            "yaw": spec["yaw"], "pitch": spec["pitch"],
            "between": [spec["a_label"], spec["b_label"]]}
    json.dump(gate, open(out + ".gate.json", "w"), indent=1)
    return {"i": spec["i"], "file": out, "ahash_dist_a": dists["a"],
            "ahash_dist_b": dists["b"], "semi_px": semi,
            "cowl_mode_before": mode_before, "scale": round(scale, 4),
            "bbox": bbox_alpha(canvas), "target_h": round(th)}

if __name__ == "__main__":
    sheet = Image.open(sys.argv[1]).convert("RGB")
    idx = [int(x) for x in sys.argv[2:]]
    w = sheet.width // len(idx)
    results = []
    for n, i in enumerate(idx):
        panel = sheet.crop((n * w, 0, (n + 1) * w if n < len(idx) - 1 else sheet.width, sheet.height))
        results.append(process(panel, specs[i]))
    print(json.dumps(results, indent=1))
