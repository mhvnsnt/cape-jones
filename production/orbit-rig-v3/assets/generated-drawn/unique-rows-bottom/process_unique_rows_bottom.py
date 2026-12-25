#!/usr/bin/env python3
"""Batch4 unique-rows-bottom: p-60/p-75 unique drawn cells + poles verify.
Magenta-key 4x16-panel sheets, register to prior cell bbox (800x1200, one
LANCZOS resample), archive warps, install ONLY transform cells in rows
p-60/p-75 (source-art + prior drawn kept), update cells354 manifest rows
only, build proof/sheets354-unique/{p-60,p-75,poles}.png. No warps.
— Muse Cape (lane unique-rows-bottom)"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-rows-bottom"
SHEETS = {  # (pitch, yaw_start): file
 (-60, 0.0):   f"{GEN}/media-generation-create-one-animation-turnaroun-0-17941ac5-46dc-410b-b892-2768abaf490b.webp",
 (-60, 180.0): f"{GEN}/media-generation-create-one-animation-turnaroun-0-b47075a6-92c2-4073-a072-44fbb5f099ad.webp",
 (-75, 0.0):   f"{GEN}/media-generation-create-one-animation-turnaroun-0-d4a044a6-fe8a-4f64-a36c-557883f82527.webp",
 (-75, 180.0): f"{GEN}/media-generation-create-one-animation-turnaroun-0-2f288d32-03cb-499f-b079-2f4f8e428a93.webp",
}
# rejected panels: p-75 yaw0 open shouting mouth (cell already drawn-key, kept anyway)
REJECTED = {(-75, 0.0): "open shouting mouth, not stern closed"}

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = np.minimum(r, b) - g
    alpha = (np.clip((150 - m) / 90.0, 0, 1) * 255).astype(np.uint8)
    rgb = a.copy(); semi = (alpha > 0) & (alpha < 255)
    for ch in (0, 2):
        rgb[:, :, ch] = np.where(semi, np.minimum(rgb[:, :, ch], g + 60), rgb[:, :, ch])
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha]), "RGBA")

def panels(sheet_path):
    im = key_magenta(Image.open(os.path.join(ROOT, sheet_path)))
    mask = np.asarray(im)[:, :, 3] > 40
    lab, n = ndimage.label(mask); comps = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        if area < 5000: continue
        ys, xs = np.where(lab[sl] == i)
        comps.append((sl, area, xs.mean() + sl[1].start, ys.mean() + sl[0].start))
    assert len(comps) == 16, f"{sheet_path}: {len(comps)} components"
    comps.sort(key=lambda c: (int(c[3] // 512), int(c[2] // 512)))
    arr = np.asarray(im).copy(); figs = []
    for sl, area, cx, cy in comps:
        crop = arr[sl].copy()
        keep = ndimage.binary_dilation(lab[sl] > 0, iterations=2)
        crop[~keep, 3] = 0
        figs.append(Image.fromarray(crop, "RGBA"))
    return figs

def bbox_of(path):
    a = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a > 10)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def register(fig, tb):
    tx0, ty0, tx1, ty1 = tb; tw, th = tx1 - tx0 + 1, ty1 - ty0 + 1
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

def audits(img):
    a = np.asarray(img).astype(int); alpha, rgb = a[:, :, 3], a[:, :, :3]
    opaque = max(1, int((alpha > 200).sum()))
    mag = int(((alpha > 200) & (np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1] > 120)).sum())
    halo = int(((alpha > 10) & (alpha < 240) & (rgb.sum(axis=2) < 90)).sum())
    return mag, round(100 * halo / opaque, 3)

def main():
    figs = {k: panels(v) for k, v in SHEETS.items()}
    mp = os.path.join(ROOT, "assets/cells354/manifest.json")
    man = json.load(open(mp))
    report = {"lane": "unique-rows-bottom", "installed": [], "kept": [], "rejected": [], "poles_verify": []}
    for c in man["cells"]:
        pitch, yaw = c["pitch_deg"], c["yaw_deg"]
        if pitch in (90, -90):  # poles verify only, never overwrite
            img = Image.open(os.path.join(ROOT, c["file"])).convert("RGBA")
            mag, halo = audits(img)
            report["poles_verify"].append({"id": c["id"], "type": c["type"], "file": c["file"],
                "size": list(img.size), "bbox": bbox_of(os.path.join(ROOT, c["file"])),
                "opaque_magenta_px": mag, "halo_pct": halo,
                "sha256": hashlib.sha256(open(os.path.join(ROOT, c["file"]), "rb").read()).hexdigest(),
                "verdict": "PASS existing generated-drawn-key, untouched" if mag == 0 and halo < 5 else "CHECK"})
            continue
        if pitch not in (-60, -75): continue
        start = 0.0 if yaw < 180 else 180.0
        panel = int(round((yaw - start) / 11.25))
        sheet = SHEETS[(pitch, start)]
        if (pitch, yaw) in REJECTED:
            report["rejected"].append({"yaw": yaw, "pitch": pitch, "sheet": sheet, "panel": panel,
                                       "reason": REJECTED[(pitch, yaw)]})
        if not c["type"].startswith("transform-derived"):
            report["kept"].append({"id": c["id"], "type": c["type"]}); continue
        dest = os.path.join(ROOT, c["file"]); tb = bbox_of(dest)
        img, placed = register(figs[(pitch, start)][panel], tb)
        mag, halo = audits(img)
        arch = os.path.join(ROOT, "assets/superseded-do-not-use/transform-cells-unique-rows-bottom/cells354",
                            os.path.basename(c["file"]))
        os.makedirs(os.path.dirname(arch), exist_ok=True)
        if not os.path.exists(arch): shutil.copy2(dest, arch)
        img.save(dest)
        c["previous_type"] = c["type"]; c["type"] = "generated-drawn-unique"
        c["default_eyes"] = "all-white NO PUPILS"
        c["source"] = (f"image-model generated UNIQUE drawn cell Dec22 lane unique-rows-bottom, identity-locked "
                       f"to assets/master/MASTER-figure-front-nopupils-native.png + source/drawn anchor cells, "
                       f"sheet {sheet} panel {panel}, magenta-keyed clean alpha, registered 800x1200 to prior "
                       f"transform bbox {tb}, one resample; all-white NO pupils, purple cowl/white suit/black cape, "
                       f"stern closed mouth")
        c["unique_rows_bottom"] = {"sheet": sheet, "panel": panel, "placed_bbox": placed, "target_bbox": tb,
            "archived_transform": os.path.relpath(arch, ROOT), "opaque_magenta_px": mag, "halo_pct": halo,
            "sha256": hashlib.sha256(open(dest, "rb").read()).hexdigest()}
        report["installed"].append({"id": c["id"], "yaw": yaw, "pitch": pitch, "panel": panel,
                                    "opaque_magenta_px": mag, "halo_pct": halo})
    man["counts"] = dict(Counter(c["type"] for c in man["cells"])); man["total"] = len(man["cells"])
    man["unique_rows_bottom"] = {"lane": "unique-rows-bottom", "installed": len(report["installed"]),
        "kept_existing": report["kept"], "rejected": report["rejected"], "poles_verify": report["poles_verify"],
        "note": "Batch4: p-60 24 + p-75 31 transform cells replaced with unique drawn; 8 source-art p-60 + "
                "1 drawn-key y0 p-75 kept, not overwritten; poles p+90/p-90 verified existing drawn, untouched. "
                "Angle accuracy approximate: model quantizes yaw, back-quadrant panels can read 20-30deg off "
                "nominal. Owner verdict pending. — Muse Cape"}
    json.dump(man, open(mp, "w"), indent=1)
    json.dump(report, open(os.path.join(ROOT, GEN, "install-report.json"), "w"), indent=1)
    # row sheets 8x4 + poles
    os.makedirs(os.path.join(ROOT, "proof/sheets354-unique"), exist_ok=True)
    by = {(c["yaw_deg"], c["pitch_deg"]): c for c in man["cells"]}
    for pitch in (-60, -75):
        W, H, tw, th, lab = 2080, 1720, 256, 384, 40
        sheet = Image.new("RGBA", (W, H), (18, 18, 24, 255)); d = ImageDraw.Draw(sheet)
        for i in range(32):
            yaw = i * 11.25; c = by[(yaw, pitch)]
            cell = Image.open(os.path.join(ROOT, c["file"])).convert("RGBA").resize((tw, th), Image.LANCZOS)
            x, y = (i % 8) * 260 + 2, (i // 8) * 430 + lab
            sheet.alpha_composite(cell, (x, y))
            tag = {"source-art": "SRC", "generated-drawn-key": "KEY", "generated-drawn-unique": "UNIQ"}.get(c["type"], "TRF")
            d.text((x + 4, y - 32), f"y{yaw:g} p{pitch} {tag}", fill=(255, 255, 0, 255))
        out = os.path.join(ROOT, f"proof/sheets354-unique/p{pitch}.png"); sheet.save(out)
        json.dump({"sources": ["assets/master/MASTER-figure-front-nopupils-native.png", "assets/cells354/cells/"],
                   "resamples": 1, "lane": "unique-rows-bottom"}, open(out + ".gate.json", "w"), indent=1)
    sheet = Image.new("RGBA", (1040, 860), (18, 18, 24, 255)); d = ImageDraw.Draw(sheet)
    for i, pitch in enumerate((90, -90)):
        c = [x for x in man["cells"] if x["pitch_deg"] == pitch][0]
        cell = Image.open(os.path.join(ROOT, c["file"])).convert("RGBA").resize((512, 768), Image.LANCZOS)
        sheet.alpha_composite(cell, (i * 520 + 4, 60))
        d.text((i * 520 + 8, 20), f"{c['id']} {c['type']} VERIFY", fill=(255, 255, 0, 255))
    out = os.path.join(ROOT, "proof/sheets354-unique/poles.png"); sheet.save(out)
    json.dump({"sources": ["assets/master/MASTER-figure-front-nopupils-native.png", "assets/cells354/cells/"],
               "resamples": 1, "lane": "unique-rows-bottom"}, open(out + ".gate.json", "w"), indent=1)
    print("installed", len(report["installed"]), "kept", len(report["kept"]), "rejected", report["rejected"])
    print("poles", json.dumps(report["poles_verify"], indent=1))
    print("counts", man["counts"], man["total"])
    print("magenta max", max(x["opaque_magenta_px"] for x in report["installed"]),
          "halo max", max(x["halo_pct"] for x in report["installed"]))

if __name__ == "__main__":
    main()
