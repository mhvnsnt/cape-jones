#!/usr/bin/env python3
"""Unique drawn finish batch2 lane unique-finish-rest: remaining transform
cells pitch +75(1)+30(2)+15(3)0(3)-15(4)-30(3)-45(10)=26.
4 magenta sheets (matrix grids, neighbour panels are anchors, NOT installed).
Install ONLY the 26 target cells that pass visual audit; rejected panels keep
existing transform cell. Magenta-key, register to prior bbox 800x1200, one
LANCZOS resample, archive replaced, update manifest entries for installed
cells only (manifest re-read fresh; cells no longer transform are skipped).
— Muse Cape"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-finish-rest"
# sheet -> (cols yaw list, rows pitch list)
SHEETS = {
 "media-generation-create-one-production-animatio-0-67e764eb-f46a-4abb-a391-593f0715ed69.webp":
   ([213.75, 225.0, 236.25], [15, 0, -15, -45]),
 "media-generation-create-one-production-animatio-0-680c0267-7320-4777-8a21-578a63f7f861.webp":
   ([11.25, 123.75], [-15, -30, -45]),
 "media-generation-create-one-production-animatio-0-5dca0b62-ba23-4763-9619-eda8e0f7ccc9.webp":
   ([180.0, 191.25, 202.5, 236.25, 247.5, 258.75], [-30, -45]),
 "media-generation-create-one-production-animatio-0-e91c81ca-4058-41af-80d8-36e4d72d1624.webp":
   ([292.5, 303.75], [75, 30, 0, -15, -30]),
}
TARGET_PITCHES = {75, 30, 15, 0, -15, -30, -45}
REJECT = {}
for p in (15, 0, -15, -45):
    for y in (213.75, 225.0, 236.25):
        REJECT[(y, p)] = "mirrored back quadrant (arm image-left/cape right; reads yaw ~135 quadrant, not 213-236)"
REJECT[(11.25, -45)] = "feet clipped at sheet bottom edge"
for y in (202.5, 247.5, 258.75):
    REJECT[(y, -45)] = "mirrored back quadrant in bottom row (arm image-left)"
REJECT[(292.5, 30)] = "eye defect: round white dot eye, not slit all-white eye"

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = np.minimum(r, b) - g
    alpha = (np.clip((150 - m) / 90.0, 0, 1) * 255).astype(np.uint8)
    rgb = a.copy(); semi = (alpha > 0) & (alpha < 255)
    for ch in (0, 2):
        rgb[:, :, ch] = np.where(semi, np.minimum(rgb[:, :, ch], g + 60), rgb[:, :, ch])
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha]), "RGBA")

def panels(path, ncols, nrows):
    im = key_magenta(Image.open(path))
    mask = np.asarray(im)[:, :, 3] > 40
    lab, n = ndimage.label(mask); grid = {}
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        if area < 5000: continue
        ys, xs = np.where(lab[sl] == i)
        cx, cy = xs.mean() + sl[1].start, ys.mean() + sl[0].start
        col = min(ncols - 1, int(cx // (im.width / ncols)))
        row = min(nrows - 1, int(cy // (im.height / nrows)))
        crop = np.asarray(im)[sl].copy()
        keep = ndimage.binary_dilation(lab[sl] > 0, iterations=2)
        crop[~keep, 3] = 0
        grid[(row, col)] = Image.fromarray(crop, "RGBA")
    return grid

def bbox_of(path):
    a = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a > 10)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def register(fig, tb):
    tx0, ty0, tx1, ty1 = tb; th = ty1 - ty0 + 1
    a = np.asarray(fig)[:, :, 3]; ys, xs = np.where(a > 10)
    fig = fig.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = th / fig.height
    if fig.width * s > 760: s = 760 / fig.width
    nw, nh = max(1, round(fig.width * s)), max(1, round(fig.height * s))
    fig = fig.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    x = round((tx0 + tx1) / 2 - nw / 2); y = ty0 + (th - nh) // 2
    canvas.alpha_composite(fig, (x, y))
    return canvas, [x, y, x + nw - 1, y + nh - 1]

def main():
    mp = os.path.join(ROOT, "assets/cells354/manifest.json")
    man = json.load(open(mp))
    by = {(c["yaw_deg"], c["pitch_deg"]): c for c in man["cells"]}
    targets = {(c["yaw_deg"], c["pitch_deg"]) for c in man["cells"]
               if c["type"].startswith("transform") and c["pitch_deg"] in TARGET_PITCHES}
    print("targets at install time:", len(targets))
    report = {"lane": "unique-finish-rest", "installed": [], "rejected": [], "sheets": []}
    for fname, (cols, rows) in SHEETS.items():
        grid = panels(os.path.join(ROOT, GEN, fname), len(cols), len(rows))
        report["sheets"].append({"sheet": f"{GEN}/{fname}", "panels_found": len(grid),
                                 "expected": len(cols) * len(rows)})
        for r, pitch in enumerate(rows):
            for cidx, yaw in enumerate(cols):
                if (yaw, pitch) not in targets: continue
                cell = by[(yaw, pitch)]
                if (yaw, pitch) in REJECT or (r, cidx) not in grid:
                    report["rejected"].append({"id": cell["id"], "kept_type": cell["type"],
                        "reason": REJECT.get((yaw, pitch), "panel missing")}); continue
                dest = os.path.join(ROOT, cell["file"])
                arch = os.path.join(ROOT, "assets/superseded-do-not-use/unique-finish-rest/cells354",
                                    os.path.basename(cell["file"]))
                os.makedirs(os.path.dirname(arch), exist_ok=True)
                if not os.path.exists(arch): shutil.copy2(dest, arch)
                tb = bbox_of(arch)
                img, placed = register(grid[(r, cidx)], tb)
                img.save(dest)
                arr = np.asarray(img).astype(int)
                magenta = int(((arr[:, :, 3] > 200) &
                               (np.minimum(arr[:, :, 0], arr[:, :, 2]) - arr[:, :, 1] > 150)).sum())
                halo = int(((arr[:, :, 3] > 10) & (arr[:, :, 3] < 240) &
                            (arr[:, :, :3].sum(axis=2) < 90)).sum())
                opaque = max(1, int((arr[:, :, 3] > 200).sum()))
                cell["previous_type"] = cell["type"]; cell["type"] = "generated-drawn-unique"
                cell["source"] = (f"image-model generated UNIQUE drawn cell Dec22 lane unique-finish-rest, "
                    f"identity-locked to assets/master/MASTER-figure-front-nopupils-native.png + drawn/source "
                    f"anchor cells, sheet {GEN}/{fname} row pitch {pitch} col yaw {yaw}, magenta-keyed clean "
                    f"alpha, registered 800x1200 to prior transform bbox {tb}, one resample; all-white NO "
                    f"pupils, purple hood/white suit/black cape, stern closed mouth muted tan-rose lips")
                cell["default_eyes"] = "all-white NO PUPILS"
                cell["unique_finish_rest"] = {"sheet": f"{GEN}/{fname}", "panel_row_pitch": pitch,
                    "panel_col_yaw": yaw, "placed_bbox": placed, "target_bbox": tb,
                    "archived_previous": os.path.relpath(arch, ROOT),
                    "opaque_magenta_px": magenta, "halo_pct": round(100 * halo / opaque, 3),
                    "sha256": hashlib.sha256(open(dest, "rb").read()).hexdigest()}
                report["installed"].append({"id": cell["id"], "previous_type": cell["previous_type"],
                    "magenta_px": magenta, "halo_pct": round(100 * halo / opaque, 3)})
    man["counts"] = dict(Counter(c["type"] for c in man["cells"]))
    man["unique_finish_rest"] = {"lane": "unique-finish-rest",
        "target_transform_cells": len(targets), "installed": len(report["installed"]),
        "rejected_kept_transform": len(report["rejected"]),
        "note": "batch2 finish pitch +75/+30/+15/0/-15/-30/-45; rejected panels keep transform cell, "
                "see install-report.json. Pitch +60/+45 untouched (batch1). — Muse Cape"}
    json.dump(man, open(mp, "w"), indent=1)
    # proof sheet: all 26 targets
    rej = {r["id"] for r in report["rejected"]}
    tgt = sorted(targets, key=lambda t: (-t[1], t[0]))
    W, H = 7 * 320, 4 * 520
    sheet = Image.new("RGB", (W, H), (24, 24, 28)); d = ImageDraw.Draw(sheet)
    for i, (yaw, pitch) in enumerate(tgt):
        cell = by[(yaw, pitch)]
        im = Image.open(os.path.join(ROOT, cell["file"])).convert("RGBA"); im.thumbnail((310, 470))
        x, y = (i % 7) * 320, (i // 7) * 520
        sheet.paste(im, (x + (320 - im.width) // 2, y + 40), im)
        tag = "KEPT-TRANSFORM" if cell["id"] in rej else "DRAWN"
        d.text((x + 6, y + 8), f"y{yaw} p{pitch}", fill=(255, 255, 0))
        d.text((x + 6, y + 22), tag, fill=(255, 120, 120) if tag != "DRAWN" else (120, 255, 120))
    out = os.path.join(ROOT, "proof/sheets354-unique/finish-rest.png")
    os.makedirs(os.path.dirname(out), exist_ok=True); sheet.save(out)
    json.dump({"sources": ["assets/master/MASTER-figure-front-nopupils-native.png",
                           "assets/cells354/manifest.json"], "resamples": 1, "nearest": False,
               "lane": "unique-finish-rest"}, open(out + ".gate.json", "w"), indent=1)
    report["counts_after"] = man["counts"]
    report["remaining_transform_in_target_rows"] = len(report["rejected"])
    json.dump(report, open(os.path.join(ROOT, GEN, "install-report.json"), "w"), indent=1)
    print(json.dumps({"sheets": report["sheets"], "installed": len(report["installed"]),
        "rejected": len(report["rejected"]), "counts": man["counts"],
        "installed_ids": [i["id"] for i in report["installed"]],
        "max_magenta": max([i["magenta_px"] for i in report["installed"]] or [0]),
        "max_halo_pct": max([i["halo_pct"] for i in report["installed"]] or [0])}, indent=1))
    print("rejected:", [(r["id"], r["reason"]) for r in report["rejected"]])

if __name__ == "__main__": main()
