#!/usr/bin/env python3
"""Lane unique-final Dec22: final 16 transform cells in cells354
(p+45:1 p+30:1 p+15:3 p0:2 p-15:2 p-45:7). Identity-locked image-model
magenta sheets (master ref + drawn/source anchors), magenta-key clean alpha,
register 800x1200 to prior transform bbox, ONE LANCZOS resample, archive
replaced transforms, manifest provenance generated-drawn-unique, row sheets
for the 6 affected pitch rows + final-16 sheet. Installs ONLY those 16;
anchor panels in sheet A (y225 p0, y213.75 p-15) NOT installed; first
p-45 sheet rejected wholesale (yaw progression shifted/compressed, giant
boot soles) in favour of redraw. — Muse Cape"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-final"
ARCH = "assets/superseded-do-not-use/unique-final/cells354"
# sheet file -> (cols, rows, {(row,col): (yaw,pitch) install targets})
SHEETS = {
 "media-generation-create-one-production-animatio-0-5d6d46c7-6695-4717-91a7-e410517fe5f2.webp":
   (3, 3, {(0,0):(213.75,15),(0,1):(225.0,15),(0,2):(236.25,15),
           (1,0):(213.75,0),(1,2):(236.25,0),
           (2,1):(225.0,-15),(2,2):(236.25,-15)}),
 "media-generation-create-one-production-animatio-0-ddbf6e7c-83b7-43c3-850e-336c5736d744.webp":
   (3, 2, {(0,0):(202.5,-45),(0,1):(213.75,-45),(0,2):(225.0,-45),
           (1,0):(236.25,-45),(1,1):(247.5,-45),(1,2):(258.75,-45)}),
 "media-generation-create-one-production-animatio-0-d01ece40-d7c3-4212-bf7d-00f33c1a056d.webp":
   (3, 1, {(0,0):(56.25,45),(0,1):(292.5,30),(0,2):(11.25,-45)}),
}
EXPECTED = {(56.25,45),(292.5,30),(213.75,15),(225.0,15),(236.25,15),
            (213.75,0),(236.25,0),(225.0,-15),(236.25,-15),(11.25,-45),
            (202.5,-45),(213.75,-45),(225.0,-45),(236.25,-45),
            (247.5,-45),(258.75,-45)}
REJECTED_SHEET = f"{GEN}/media-generation-create-one-production-animatio-0-14f0bc5f-3bb6-4533-835c-1b490fab3b86.webp"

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
        if int((lab[sl] == i).sum()) < 5000: continue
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
    by = {(c["yaw_deg"], c["pitch_deg"]): c for c in man["cells"] if c["yaw_deg"] is not None}
    targets = {(c["yaw_deg"], c["pitch_deg"]) for c in man["cells"]
               if c["type"].startswith("transform")}
    assert targets == EXPECTED, f"target mismatch: extra={targets-EXPECTED} missing={EXPECTED-targets}"
    report = {"lane": "unique-final", "installed": [], "rejected": [],
              "rejected_sheet": {"sheet": REJECTED_SHEET,
                "reason": "p-45 first sheet: yaw progression shifted/compressed (202.5 straight back, 236-258 full profile), giant boot soles; redraw used instead, no panels installed from it"},
              "anchor_panels_not_installed": ["y225.0_p+0 (sheet A centre)", "y213.75_p-15 (sheet A bottom-left)"],
              "sheets": []}
    for fname, (ncols, nrows, mapping) in SHEETS.items():
        grid = panels(os.path.join(ROOT, GEN, fname), ncols, nrows)
        report["sheets"].append({"sheet": f"{GEN}/{fname}", "panels_found": len(grid),
                                 "expected": ncols * nrows})
        assert len(grid) == ncols * nrows, (fname, len(grid))
        for (r, cidx), (yaw, pitch) in sorted(mapping.items()):
            cell = by[(yaw, pitch)]
            assert cell["type"].startswith("transform"), cell["id"]
            dest = os.path.join(ROOT, cell["file"])
            arch = os.path.join(ROOT, ARCH, os.path.basename(cell["file"]))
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
            cell["source"] = (f"image-model generated UNIQUE drawn cell Dec22 lane unique-final, "
                f"identity-locked to assets/master/MASTER-figure-front-nopupils-native.png + drawn/source "
                f"anchor cells, sheet {GEN}/{fname} panel row {r} col {cidx}, magenta-keyed clean "
                f"alpha, registered 800x1200 to prior transform bbox {tb}, one resample; all-white NO "
                f"pupils, purple hood/white suit/black cape, stern closed mouth muted tan-rose lips")
            cell["default_eyes"] = "all-white NO PUPILS"
            cell["unique_final"] = {"sheet": f"{GEN}/{fname}", "panel_row": r, "panel_col": cidx,
                "placed_bbox": placed, "target_bbox": tb,
                "archived_previous": os.path.relpath(arch, ROOT),
                "opaque_magenta_px": magenta, "halo_pct": round(100 * halo / opaque, 3),
                "sha256": hashlib.sha256(open(dest, "rb").read()).hexdigest()}
            report["installed"].append({"id": cell["id"], "previous_type": cell["previous_type"],
                "sheet": f"{GEN}/{fname}", "panel": [r, cidx],
                "magenta_px": magenta, "halo_pct": round(100 * halo / opaque, 3),
                "sha256": cell["unique_final"]["sha256"]})
    assert len(report["installed"]) == 16
    assert len({i["sha256"] for i in report["installed"]}) == 16
    man["counts"] = dict(Counter(c["type"] for c in man["cells"]))
    man["unique_final_dec22"] = {"lane": "unique-final",
        "target_transform_cells": 16, "installed": 16, "rejected_kept_transform": 0,
        "note": "final batch p+45:1 p+30:1 p+15:3 p0:2 p-15:2 p-45:7; back quadrant arm image-RIGHT/cape image-LEFT; "
                "first p-45 sheet rejected wholesale, redraw installed. See install-report.json. — Muse Cape"}
    json.dump(man, open(mp, "w"), indent=1)
    # row sheets (8x4) for 6 affected rows + final-16 sheet
    new_ids = {i["id"] for i in report["installed"]}
    tag = {"generated-drawn-unique": "UNI", "generated-drawn-key": "GEN", "source-art": "SRC"}
    def sheet(cells, out, cols=8):
        rows = (len(cells) + cols - 1) // cols
        W, H = cols * 260, rows * 430
        img = Image.new("RGB", (W, H), (24, 24, 28)); d = ImageDraw.Draw(img)
        for i, cell in enumerate(cells):
            im = Image.open(os.path.join(ROOT, cell["file"])).convert("RGBA")
            im.thumbnail((250, 395))
            x, y = (i % cols) * 260, (i // cols) * 430
            img.paste(im, (x + (260 - im.width) // 2, y + 28), im)
            t = tag.get(cell["type"], "TRF")
            if cell["id"] in new_ids: t += " NEW"
            d.text((x + 6, y + 6), f"y{cell['yaw_deg']} p{cell['pitch_deg']}", fill=(255, 255, 0))
            d.text((x + 6, y + 18), t, fill=(255, 120, 120) if t == "TRF" else (120, 255, 120))
        os.makedirs(os.path.dirname(out), exist_ok=True); img.save(out)
        json.dump({"sources": ["assets/master/MASTER-figure-front-nopupils-native.png",
                               "assets/cells354/manifest.json"],
                   "resamples": 1, "nearest": False, "lane": "unique-final",
                   "note": "UNI=generated-drawn-unique GEN=generated-drawn-key SRC=source-art TRF=transform; NEW=unique-final lane. — Muse Cape"},
                  open(out + ".gate.json", "w"), indent=1)
        print("sheet", os.path.relpath(out, ROOT), img.size)
    for pitch, name in [(45, "p+45.png"), (30, "row-p+30.png"), (15, "row-p+15.png"),
                        (0, "row-p+0.png"), (-15, "row-p-15.png"), (-45, "row-p-45.png")]:
        row = sorted([c for c in man["cells"] if c["pitch_deg"] == pitch and c["yaw_deg"] is not None],
                     key=lambda c: c["yaw_deg"])
        assert len(row) == 32, (pitch, len(row))
        sheet(row, os.path.join(ROOT, "proof/sheets354-unique", name))
    final16 = [by[k] for k in sorted(EXPECTED, key=lambda t: (-t[1], t[0]))]
    sheet(final16, os.path.join(ROOT, "proof/sheets354-unique/final-16.png"), cols=4)
    report["counts_after"] = man["counts"]
    report["remaining_transform"] = sum(1 for c in man["cells"] if c["type"].startswith("transform"))
    report["row_counts"] = {str(p): dict(Counter(c["type"] for c in man["cells"]
                            if c["pitch_deg"] == p and c["yaw_deg"] is not None))
                            for p in (45, 30, 15, 0, -15, -45)}
    json.dump(report, open(os.path.join(ROOT, GEN, "install-report.json"), "w"), indent=1)
    print(json.dumps({"sheets": report["sheets"], "installed": len(report["installed"]),
        "counts": man["counts"], "remaining_transform": report["remaining_transform"],
        "row_counts": report["row_counts"],
        "max_magenta": max(i["magenta_px"] for i in report["installed"]),
        "max_halo_pct": max(i["halo_pct"] for i in report["installed"])}, indent=1))

if __name__ == "__main__": main()
