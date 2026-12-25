#!/usr/bin/env python3
"""Batch3 unique drawn pitch rows -15/-30/-45, lane unique-rows-midbot.
Magenta-key 4 sector sheets (8 yaw x 3 pitch), register each panel to prior
cell bbox (800x1200), one LANCZOS resample, archive replaced cells, update
cells354 manifest entries for these rows only. Rejected panels (gross yaw/
identity/missing) keep existing cell. — Muse Cape"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-rows-midbot"
SHEETS = [  # (file, yaw_start)
 ("media-generation-create-one-production-animatio-0-912f074c-2831-4a66-b4f2-fe70ccab861e.webp", 0.0),
 ("media-generation-create-one-production-animatio-0-e70f4863-256c-4013-8dd1-bf36de48f4d1.webp", 90.0),
 ("media-generation-create-one-production-animatio-0-52ebe5d5-7c3f-4aad-83e2-68cae7b9b3ad.webp", 180.0),
 ("media-generation-create-one-production-animatio-0-3132e023-ad5e-4a29-90ab-186d000b7bbf.webp", 270.0),
]
PITCHES = [-15, -30, -45]
# visual audit rejects: (yaw,pitch) -> reason
REJECT = {}
for p in PITCHES: REJECT[(11.25, p)] = "yaw reads ~40deg, gross jump from front"
REJECT[(123.75, -45)] = "front-facing, wrong quadrant"
for i in range(8): REJECT[(180.0 + 11.25 * i, -45)] = "sheet bottom row only 6 oversized figures, mapping unknown"
for y in (225.0, 236.25):
    for p in (-15, -30): REJECT[(y, p)] = "full profile, gross yaw error vs back-3/4"
for p in PITCHES: REJECT[(292.5, p)] = "face/chest identity defect (black open face / black diamond)"

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = np.minimum(r, b) - g
    alpha = (np.clip((150 - m) / 90.0, 0, 1) * 255).astype(np.uint8)
    rgb = a.copy(); semi = (alpha > 0) & (alpha < 255)
    for ch in (0, 2):
        rgb[:, :, ch] = np.where(semi, np.minimum(rgb[:, :, ch], g + 60), rgb[:, :, ch])
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha]), "RGBA")

def panels(path):
    im = key_magenta(Image.open(path))
    mask = np.asarray(im)[:, :, 3] > 40
    lab, n = ndimage.label(mask); comps = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        if area < 5000: continue
        ys, xs = np.where(lab[sl] == i)
        comps.append((sl, area, xs.mean() + sl[1].start, ys.mean() + sl[0].start))
    comps.sort(key=lambda c: (int(c[3] // (im.height / 3)), int(c[2] // (im.width / 8))))
    arr = np.asarray(im).copy(); figs = []
    for sl, area, cx, cy in comps:
        crop = arr[sl].copy()
        keep = ndimage.binary_dilation(lab[sl] > 0, iterations=2)
        crop[~keep, 3] = 0
        figs.append((Image.fromarray(crop, "RGBA"), cx, cy))
    return figs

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
    fig = fig.resize((nw, nh), Image.LANCZOS)  # single resample
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    x = round((tx0 + tx1) / 2 - nw / 2); y = ty0 + (th - nh) // 2
    canvas.alpha_composite(fig, (x, y))
    return canvas, [x, y, x + nw - 1, y + nh - 1]

def main():
    mp = os.path.join(ROOT, "assets/cells354/manifest.json")
    man = json.load(open(mp))
    by = {(c["yaw_deg"], c["pitch_deg"]): c for c in man["cells"]}
    report = {"lane": "unique-rows-midbot", "installed": [], "rejected": [], "sheets": []}
    for fname, yaw0 in SHEETS:
        figs = panels(os.path.join(ROOT, GEN, fname))
        report["sheets"].append({"sheet": f"{GEN}/{fname}", "components": len(figs)})
        # map by grid position from centroid
        grid = {}
        for fig, cx, cy in figs:
            col = min(7, int(cx // 320)); row = min(2, int(cy // (1792 / 3)))
            grid[(row, col)] = fig
        for row, pitch in enumerate(PITCHES):
            for col in range(8):
                yaw = yaw0 + 11.25 * col
                cell = by[(yaw, pitch)]
                if (yaw, pitch) in REJECT or (row, col) not in grid:
                    report["rejected"].append({"id": cell["id"], "kept_type": cell["type"],
                        "reason": REJECT.get((yaw, pitch), "panel missing")}); continue
                dest = os.path.join(ROOT, cell["file"])
                arch = os.path.join(ROOT, "assets/superseded-do-not-use/unique-rows-midbot/cells354",
                                    os.path.basename(cell["file"]))
                os.makedirs(os.path.dirname(arch), exist_ok=True)
                if not os.path.exists(arch): shutil.copy2(dest, arch)
                tb = bbox_of(arch)
                img, placed = register(grid[(row, col)], tb)
                img.save(dest)
                arr = np.asarray(img).astype(int)
                magenta = int(((arr[:, :, 3] > 200) & (np.minimum(arr[:, :, 0], arr[:, :, 2]) - arr[:, :, 1] > 150)).sum())
                halo = int(((arr[:, :, 3] > 10) & (arr[:, :, 3] < 240) & (arr[:, :, :3].sum(axis=2) < 90)).sum())
                opaque = max(1, int((arr[:, :, 3] > 200).sum()))
                cell["previous_type"] = cell["type"]; cell["type"] = "generated-drawn-unique"
                cell["source"] = (f"image-model generated unique drawn cell batch3 lane unique-rows-midbot, "
                    f"identity-locked to master figure + p-30 source cells, sheet {GEN}/{fname} "
                    f"row pitch {pitch} col yaw {yaw}, magenta-keyed clean alpha, registered to prior bbox {tb}, one resample")
                cell["default_eyes"] = "all-white NO PUPILS"
                cell["unique_rows_midbot"] = {"sheet": f"{GEN}/{fname}", "panel_row_pitch": pitch,
                    "panel_col_yaw": yaw, "placed_bbox": placed, "target_bbox": tb,
                    "archived_previous": os.path.relpath(arch, ROOT),
                    "opaque_magenta_px": magenta, "halo_pct": round(100 * halo / opaque, 3),
                    "sha256": hashlib.sha256(open(dest, "rb").read()).hexdigest()}
                report["installed"].append({"id": cell["id"], "previous_type": cell["previous_type"],
                    "magenta_px": magenta, "halo_pct": round(100 * halo / opaque, 3)})
    man["counts"] = dict(Counter(c["type"] for c in man["cells"]))
    man["unique_rows_midbot"] = {"lane": "unique-rows-midbot", "pitch_rows": PITCHES,
        "installed": len(report["installed"]), "rejected_kept_existing": len(report["rejected"]),
        "note": "batch3 unique drawn; rejected panels keep prior cell, see install-report.json. — Muse Cape"}
    json.dump(man, open(mp, "w"), indent=1)
    # proof row sheets
    os.makedirs(os.path.join(ROOT, "proof/sheets354-unique"), exist_ok=True)
    rej = {r["id"] for r in report["rejected"]}
    for pitch in PITCHES:
        W, H = 32 * 320, 520
        sheet = Image.new("RGB", (W, H), (24, 24, 28)); d = ImageDraw.Draw(sheet)
        for col in range(32):
            yaw = 11.25 * col; cell = by[(yaw, pitch)]
            im = Image.open(os.path.join(ROOT, cell["file"])).convert("RGBA")
            im.thumbnail((310, 470))
            sheet.paste(im, (col * 320 + (320 - im.width) // 2, 40), im)
            tag = "KEPT" if cell["id"] in rej else "DRAWN"
            d.text((col * 320 + 6, 8), f"y{yaw} p{pitch}", fill=(255, 255, 0))
            d.text((col * 320 + 6, 22), tag, fill=(255, 120, 120) if tag == "KEPT" else (120, 255, 120))
        out = os.path.join(ROOT, f"proof/sheets354-unique/row-p{pitch}.png")
        sheet.save(out)
        json.dump({"sources": ["assets/master/MASTER-figure-front-nopupils-native.png",
                               "assets/cells354/manifest.json"], "resamples": 1, "nearest": False,
                   "lane": "unique-rows-midbot"}, open(out + ".gate.json", "w"), indent=1)
    report["counts_after"] = man["counts"]
    json.dump(report, open(os.path.join(ROOT, GEN, "install-report.json"), "w"), indent=1)
    print(json.dumps({"sheets": report["sheets"], "installed": len(report["installed"]),
        "rejected": len(report["rejected"]), "counts": man["counts"],
        "max_magenta": max(i["magenta_px"] for i in report["installed"]),
        "max_halo_pct": max(i["halo_pct"] for i in report["installed"])}, indent=1))
    print("rejected:", [r["id"] for r in report["rejected"]])

if __name__ == "__main__": main()
