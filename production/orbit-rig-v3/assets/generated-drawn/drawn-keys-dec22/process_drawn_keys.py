#!/usr/bin/env python3
"""Lane drawn-keys Dec22: magenta-key generated sheets, register panels to
existing cell canvas/bbox (measured placement), archive transform cells,
update manifests 354/266/178/144 provenance. One resample per installed cell.
— Muse Cape (lane drawn-keys)"""
import json, os, shutil, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/drawn-keys-dec22"
SHEETS = {
 "level-diag": f"{GEN}/media-generation-create-one-animation-turnaroun-0-dd70db3b-9b96-4fda-b630-b91ce4f93508.webp",
 "pitch+75":   f"{GEN}/media-generation-create-one-animation-turnaroun-0-3e1be4e7-5b69-45cc-b5ba-dbe44cbd07fc.webp",
 "pitch45-diag": f"{GEN}/media-generation-create-one-animation-turnaroun-0-108da4fb-1f06-4f64-aab3-b6f3ca3ace4a.webp",
}
# (sheet, panel_index 0-7 row-major, yaw, pitch) ; y67.5 p0 REJECTED (oversized round eye lens)
KEYS = []
for i, y in enumerate([22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5]):
    if y != 67.5: KEYS.append(("level-diag", i, y, 0))
for i, y in enumerate([0, 45, 90, 135, 180, 225, 270, 315]):
    if y != 0: KEYS.append(("pitch+75", i, float(y), 75))  # yaw0 already drawn key
for i, y in enumerate([22.5, 67.5, 292.5, 337.5]): KEYS.append(("pitch45-diag", i, y, 45))
for i, y in enumerate([22.5, 67.5, 292.5, 337.5]): KEYS.append(("pitch45-diag", i + 4, y, -45))

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = np.minimum(r, b) - g  # magenta bg ~255, purple cowl ~70, rest <=0
    alpha = np.clip((150 - m) / 90.0, 0, 1)  # opaque m<=60, clear m>=150
    alpha = (alpha * 255).astype(np.uint8)
    rgb = a.copy()
    semi = (alpha > 0) & (alpha < 255)
    # despill pink fringe on semi edge px only (cap r,b near g+60)
    for ch in (0, 2):
        rgb[:, :, ch] = np.where(semi, np.minimum(rgb[:, :, ch], g + 60), rgb[:, :, ch])
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha])
    return Image.fromarray(out, "RGBA")

def panels(sheet_path):
    """8 figures via connected components, sorted row-major by centroid."""
    im = key_magenta(Image.open(os.path.join(ROOT, sheet_path)))
    mask = np.asarray(im)[:, :, 3] > 40
    lab, n = ndimage.label(mask)
    objs = ndimage.find_objects(lab)
    comps = []
    for i, sl in enumerate(objs, 1):
        area = int((lab[sl] == i).sum())
        if area < 5000: continue
        ys, xs = np.where(lab[sl] == i)
        comps.append((sl, area, xs.mean() + sl[1].start, ys.mean() + sl[0].start))
    assert len(comps) == 8, f"{sheet_path}: {len(comps)} components"
    comps.sort(key=lambda c: (int(c[3] // 800), int(c[2] // 640)))  # strict 4x2 panel grid
    figs = []
    arr = np.asarray(im).copy()
    for sl, area, cx, cy in comps:
        # keep only this component (plus its AA edge) in its bbox crop
        sub_lab = lab[sl]
        crop = arr[sl].copy()
        keep = ndimage.binary_dilation(sub_lab > 0, iterations=2)
        crop[~keep, 3] = 0
        figs.append(Image.fromarray(crop, "RGBA"))
    return figs

def bbox_of(path):
    a = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a > 10)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def register(fig, target_bbox):
    """One LANCZOS resample: fit fig height to target bbox height (width cap),
    centre x on target centre, top at target top. Canvas 800x1200."""
    tx0, ty0, tx1, ty1 = target_bbox
    tw, th = tx1 - tx0 + 1, ty1 - ty0 + 1
    # trim fig to alpha bbox
    a = np.asarray(fig)[:, :, 3]; ys, xs = np.where(a > 10)
    fig = fig.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = th / fig.height
    if fig.width * s > 760: s = 760 / fig.width  # height/placement primary; width cap = canvas only
    nw, nh = max(1, round(fig.width * s)), max(1, round(fig.height * s))
    fig = fig.resize((nw, nh), Image.LANCZOS)  # the single resample
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    x = round((tx0 + tx1) / 2 - nw / 2); y = ty0 + (th - nh) // 2
    canvas.alpha_composite(fig, (x, y))
    return canvas, [x, y, x + nw - 1, y + nh - 1]

def main():
    figs = {name: panels(p) for name, p in SHEETS.items()}
    report = {"installed": [], "per_grid": {}}
    # canonical target bbox + file from cells354 manifest
    man354 = json.load(open(os.path.join(ROOT, "assets/cells354/manifest.json")))
    by_yp = {(c["yaw_deg"], c["pitch_deg"]): c for c in man354["cells"]}
    canonical = {}  # (yaw,pitch) -> (image, placed_bbox, sheet, panel)
    for sheet, panel, yaw, pitch in KEYS:
        cell = by_yp[(yaw, pitch)]
        arch = os.path.join(ROOT, "assets/superseded-do-not-use/transform-cells-dec22/cells354",
                            os.path.basename(cell["file"]))
        tb = bbox_of(arch if os.path.exists(arch) else os.path.join(ROOT, cell["file"]))
        img, placed = register(figs[sheet][panel], tb)
        canonical[(yaw, pitch)] = (img, placed, sheet, panel, tb)
        report["installed"].append({"yaw": yaw, "pitch": pitch, "sheet": sheet,
                                    "panel": panel, "target_bbox": tb, "placed_bbox": placed})
    for grid in (354, 266, 178, 144):
        mp = os.path.join(ROOT, f"assets/cells{grid}/manifest.json")
        man = json.load(open(mp)); n = 0
        for c in man["cells"]:
            key = (c["yaw_deg"], c["pitch_deg"])
            if key not in canonical or (c["type"] == "generated-drawn-key" and "drawn_key_dec22" not in c):
                continue
            img, placed, sheet, panel, tb = canonical[key]
            dest = os.path.join(ROOT, c["file"])
            arch = os.path.join(ROOT, "assets/superseded-do-not-use/transform-cells-dec22",
                                f"cells{grid}", os.path.basename(c["file"]))
            os.makedirs(os.path.dirname(arch), exist_ok=True)
            if not os.path.exists(arch): shutil.copy2(dest, arch)
            img.save(dest)
            c["previous_type"] = c.get("previous_type", c["type"])
            c["type"] = "generated-drawn-key"
            c["source"] = (f"image-model generated drawn key Dec22 lane drawn-keys, identity-locked "
                           f"to spherical-40 source cells, sheet {SHEETS[sheet]} panel {panel}, "
                           f"magenta-keyed clean alpha, registered to prior cell bbox {tb}, one resample")
            c["default_eyes"] = "all-white NO PUPILS"
            c["drawn_key_dec22"] = {"sheet": SHEETS[sheet], "panel": panel,
                "placed_bbox": placed, "target_bbox": tb,
                "archived_transform": os.path.relpath(arch, ROOT),
                "sha256": hashlib.sha256(open(dest, "rb").read()).hexdigest()}
            n += 1
        from collections import Counter
        man["counts"] = dict(Counter(c["type"] for c in man["cells"]))
        man["drawn_keys_dec22"] = {"lane": "drawn-keys", "replaced_this_grid": n,
            "note": "diagonal level (excl y67.5 rejected eye lens), pitch+75 main yaw, "
                    "pitch+-45 front diagonals; pitch-75 main yaw OWED (gen overload, not retried). "
                    "— Muse Cape"}
        json.dump(man, open(mp, "w"), indent=1)
        report["per_grid"][grid] = {"replaced": n, "counts": man["counts"]}
    json.dump(report, open(os.path.join(ROOT, GEN, "install-report.json"), "w"), indent=1)
    print(json.dumps(report["per_grid"], indent=1))
    print("unique keys", len(canonical))

if __name__ == "__main__":
    main()
