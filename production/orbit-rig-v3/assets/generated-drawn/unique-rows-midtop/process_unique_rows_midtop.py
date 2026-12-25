#!/usr/bin/env python3
"""Batch 2 unique drawn cells, pitch rows +30/+15/0 (lane unique-rows-midtop).
4 identity-locked sheets x 24 panels (8 yaw x 3 pitch), magenta-key clean alpha,
register each panel to prior cells354 bbox (800x1200, one LANCZOS resample),
archive replaced cells, update cells354 manifest rows +30/+15/0 ONLY,
render row sheets proof/sheets354-unique/. Rejected panels NOT installed.
— Muse Cape (lane unique-rows-midtop)"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-rows-midtop"
ARCH = "assets/superseded-do-not-use/unique-rows-midtop-replaced/cells354"
# sheet -> first yaw; columns +11.25 each; rows top->bottom pitch +30,+15,0
SHEETS = [
    (f"{GEN}/media-generation-create-one-animation-turnaroun-0-988bc2b5-8666-4076-a51e-390768f23c57.webp", 0.0),
    (f"{GEN}/media-generation-create-one-animation-turnaroun-0-5bdfc0dd-5543-4219-a375-55c4f6a67f61.webp", 90.0),
    (f"{GEN}/media-generation-create-one-animation-turnaroun-0-ddf7b711-62a4-4539-934a-7fb8bf45087d.webp", 180.0),
    (f"{GEN}/media-generation-create-one-animation-turnaroun-0-4cbce131-ac87-45a2-b052-c2a689f662f0.webp", 270.0),
]
PITCHES = [30, 15, 0]
# Visual audit rejects (identity/angle drift; prior transform/source cell kept):
REJECTS = {
    (213.75, 15): "front three-quarter drawn instead of back three-quarter (yaw flip)",
    (225.0, 15): "front three-quarter drawn instead of back three-quarter (yaw flip)",
    (236.25, 15): "front three-quarter drawn instead of back three-quarter (yaw flip)",
    (213.75, 0): "front view with open screaming mouth instead of back three-quarter",
    (225.0, 0): "front view with open screaming mouth instead of back three-quarter",
    (236.25, 0): "front view with open screaming mouth instead of back three-quarter",
    (292.5, 0): "straight front drawn instead of front three-quarter (~67deg off)",
    (303.75, 0): "straight front drawn instead of front three-quarter (~56deg off)",
    (315.0, 0): "straight front drawn instead of three-quarter (~45deg off)",
    (292.5, 30): "oversized round eye lens (identity drift, same reject as y67.5 p0 Dec22)",
    (303.75, 30): "oversized round eye lens (identity drift, same reject as y67.5 p0 Dec22)",
}

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = np.minimum(r, b) - g  # magenta bg high, purple cowl ~70, rest <=0
    alpha = np.clip((150 - m) / 90.0, 0, 1)
    alpha = (alpha * 255).astype(np.uint8)
    rgb = a.copy()
    semi = (alpha > 0) & (alpha < 255)
    for ch in (0, 2):  # despill pink fringe on semi edge px only
        rgb[:, :, ch] = np.where(semi, np.minimum(rgb[:, :, ch], g + 60), rgb[:, :, ch])
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha]), "RGBA")

def panels(sheet_path):
    """24 figures via connected components, sorted strict 8x3 grid row-major."""
    im = key_magenta(Image.open(os.path.join(ROOT, sheet_path)))
    mask = np.asarray(im)[:, :, 3] > 40
    lab, _ = ndimage.label(mask)
    objs = ndimage.find_objects(lab)
    comps = []
    for i, sl in enumerate(objs, 1):
        area = int((lab[sl] == i).sum())
        if area < 5000:
            continue
        ys, xs = np.where(lab[sl] == i)
        comps.append((sl, area, xs.mean() + sl[1].start, ys.mean() + sl[0].start))
    assert len(comps) == 24, f"{sheet_path}: {len(comps)} components, expected 24"
    comps.sort(key=lambda c: (int(c[3] // (im.height / 3)), int(c[2] // (im.width / 8))))
    arr = np.asarray(im).copy()
    figs = []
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

def register(fig, target_bbox):
    """One LANCZOS resample onto 800x1200: height to target bbox height
    (width cap 760), centred on target centre-x, top aligned to target top."""
    tx0, ty0, tx1, ty1 = target_bbox
    tw, th = tx1 - tx0 + 1, ty1 - ty0 + 1
    a = np.asarray(fig)[:, :, 3]
    ys, xs = np.where(a > 10)
    fig = fig.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = th / fig.height
    if fig.width * s > 760:
        s = 760 / fig.width
    nw, nh = max(1, round(fig.width * s)), max(1, round(fig.height * s))
    fig = fig.resize((nw, nh), Image.LANCZOS)  # the single resample
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    x = round((tx0 + tx1) / 2 - nw / 2)
    y = ty0 + (th - nh) // 2
    canvas.alpha_composite(fig, (x, y))
    return canvas, [x, y, x + nw - 1, y + nh - 1]

def audit(img):
    a = np.asarray(img).astype(int)
    alpha, rgb = a[:, :, 3], a[:, :, :3]
    opaque = alpha > 200
    magenta = int((opaque & (rgb[:, :, 0] > 200) & (rgb[:, :, 1] < 80) & (rgb[:, :, 2] > 200)).sum())
    halo = int(((alpha > 10) & (alpha < 240) & (rgb.sum(axis=2) < 90)).sum())
    # old-rose pink-lip territory (gate PINK), whole cell report-only
    pink = int((opaque & (rgb[:, :, 0] > 190) & (rgb[:, :, 0] < 240) & (rgb[:, :, 1] > 70)
                & (rgb[:, :, 1] < 140) & (rgb[:, :, 2] > 70) & (rgb[:, :, 2] < 150)
                & (rgb[:, :, 0] - rgb[:, :, 1] > 70)).sum())
    return {"opaque_magenta_px": magenta, "halo_px": halo,
            "halo_pct_opaque": round(100 * halo / max(1, int(opaque.sum())), 3),
            "pink_rose_px": pink}

def main():
    mp = os.path.join(ROOT, "assets/cells354/manifest.json")
    man = json.load(open(mp))  # fresh read; only +30/+15/0 rows touched below
    by_yp = {(c["yaw_deg"], c["pitch_deg"]): c for c in man["cells"]}
    report = {"lane": "unique-rows-midtop", "installed": [], "rejected": [], "restored_preexisting": [], "preexisting_kept": []}
    hashes = {}
    for sheet, yaw0 in SHEETS:
        figs = panels(sheet)
        for idx, fig in enumerate(figs):
            row, col = divmod(idx, 8)
            pitch, yaw = PITCHES[row], yaw0 + 11.25 * col
            cell = by_yp[(yaw, pitch)]
            # Pre-existing unique cells (source-art / earlier drawn key) are KEPT,
            # never overwritten by a generated panel (batch-1 precedent, masters law).
            # Restore any such cell an earlier run of this script replaced.
            if "unique_drawn_dec22" in cell and (cell.get("previous_type") == "source-art"
                                                 or "drawn_key_dec22" in cell):
                arch = os.path.join(ROOT, ARCH, os.path.basename(cell["file"]))
                shutil.copy2(arch, os.path.join(ROOT, cell["file"]))
                if cell.get("previous_type") == "source-art":
                    cell["type"] = "source-art"
                    cell["source"] = "production/universal-rig-8dir/spherical-40-dec20/cape-jones/cells (8x5)"
                    del cell["previous_type"]
                else:
                    dk = cell["drawn_key_dec22"]
                    cell["type"] = "generated-drawn-key"
                    cell["source"] = (f"image-model generated drawn key Dec22 lane drawn-keys, identity-locked "
                        f"to spherical-40 source cells, sheet {dk['sheet']} panel {dk['panel']}, "
                        f"magenta-keyed clean alpha, registered to prior cell bbox {dk['target_bbox']}, one resample")
                del cell["unique_drawn_dec22"]
                report["restored_preexisting"].append(cell["id"])
                continue
            if cell["type"] in ("source-art", "generated-drawn-key", "generated-drawn-unique") \
                    and "unique_drawn_dec22" not in cell:
                report["preexisting_kept"].append({"id": cell["id"], "type": cell["type"],
                    "panel_rejected": REJECTS.get((yaw, pitch))})
                continue
            if (yaw, pitch) in REJECTS:
                report["rejected"].append({"yaw": yaw, "pitch": pitch, "sheet": sheet,
                                            "panel": idx, "reason": REJECTS[(yaw, pitch)],
                                            "kept_type": cell["type"]})
                continue
            if "unique_drawn_dec22" in cell:
                continue  # idempotent re-run guard
            dest = os.path.join(ROOT, cell["file"])
            arch = os.path.join(ROOT, ARCH, os.path.basename(cell["file"]))
            os.makedirs(os.path.dirname(arch), exist_ok=True)
            if not os.path.exists(arch):
                shutil.copy2(dest, arch)
            tb = bbox_of(arch)
            img, placed = register(fig, tb)
            img.save(dest)
            sha = hashlib.sha256(open(dest, "rb").read()).hexdigest()
            hashes.setdefault(sha, []).append(cell["id"])
            au = audit(img)
            cell["previous_type"] = cell.get("previous_type", cell["type"])
            cell["type"] = "generated-drawn-key"
            cell["source"] = (f"image-model generated UNIQUE drawn cell Dec22 batch2 lane unique-rows-midtop, "
                              f"identity-locked to assets/master/MASTER-figure-front-nopupils-native.png, "
                              f"sheet {sheet} panel {idx} (row p{pitch:+d} col y{yaw}), magenta #FF00FF keyed "
                              f"clean alpha, registered to prior cell bbox {tb}, 800x1200, one resample; "
                              f"all-white eyes NO pupils, stern closed mouth no pink lips")
            cell["default_eyes"] = "all-white NO PUPILS"
            cell["unique_drawn_dec22"] = {"lane": "unique-rows-midtop", "sheet": sheet, "panel": idx,
                "placed_bbox": placed, "target_bbox": tb,
                "archived_replaced": os.path.relpath(arch, ROOT), "sha256": sha, "audit": au}
            report["installed"].append({"id": cell["id"], "yaw": yaw, "pitch": pitch,
                "panel": idx, "sheet": os.path.basename(sheet), "sha256": sha, **au})
    report["duplicate_hashes"] = {k: v for k, v in hashes.items() if len(v) > 1}
    man["counts"] = dict(Counter(c["type"] for c in man["cells"]))
    rows = [c for c in man["cells"] if c["pitch_deg"] in PITCHES]
    n_mine = sum(1 for c in rows if "unique_drawn_dec22" in c)
    n_pre = sum(1 for c in rows if "unique_drawn_dec22" not in c
                and c["type"] in ("source-art", "generated-drawn-key", "generated-drawn-unique"))
    n_owed = sum(1 for c in rows if c["type"].startswith("transform-derived"))
    report["summary"] = {"rows_cells": len(rows), "installed_this_lane": n_mine,
                         "preexisting_unique_kept": n_pre, "transform_owed": n_owed}
    man["unique_rows_midtop_dec22"] = {
        "lane": "unique-rows-midtop", "batch": 2, "pitch_rows": PITCHES,
        "installed_this_lane": n_mine, "preexisting_unique_kept": n_pre,
        "unique_total_in_rows": n_mine + n_pre, "transform_owed": n_owed,
        "rejected": report["rejected"],
        "note": "96 panels drawn (4 sheets x 24); pre-existing source-art/drawn-key cells kept, "
                "not overwritten; rejected transform panels not installed, redraw owed. "
                "Angle/pitch accuracy approximate (pitch separation subtle, some yaw "
                "compressed toward 3q/front). Owner verdict pending. — Muse Cape"}
    json.dump(man, open(mp, "w"), indent=1)
    json.dump(report, open(os.path.join(ROOT, GEN, "install-report.json"), "w"), indent=1)
    print(f"summary {report['summary']} installed_this_run {len(report['installed'])} rejected {len(report['rejected'])} restored {len(report['restored_preexisting'])} "
          f"dup_hashes {len(report['duplicate_hashes'])} counts {man['counts']}")
    if report["installed"]:
        print("max magenta", max(i["opaque_magenta_px"] for i in report["installed"]),
              "max halo%", max(i["halo_pct_opaque"] for i in report["installed"]),
              "max pink", max(i["pink_rose_px"] for i in report["installed"]))

    # Row sheets proof/sheets354-unique/ (export only, one resample from cells)
    os.makedirs(os.path.join(ROOT, "proof/sheets354-unique"), exist_ok=True)
    for pitch in PITCHES:
        cells = sorted([c for c in man["cells"] if c["pitch_deg"] == pitch],
                       key=lambda c: c["yaw_deg"])
        assert len(cells) == 32
        tw, th, lab_h = 160, 240, 22
        sheet_img = Image.new("RGB", (tw * 32, th + lab_h), (18, 18, 24))
        d = ImageDraw.Draw(sheet_img)
        for i, c in enumerate(cells):
            thumb = Image.open(os.path.join(ROOT, c["file"])).convert("RGBA").resize((tw, th), Image.LANCZOS)
            sheet_img.paste(thumb, (i * tw, lab_h), thumb)
            tag = "UNIQUE" if "unique_drawn_dec22" in c else ("SRC/GEN" if c["type"] in ("source-art","generated-drawn-key","generated-drawn-unique") else "REJ-KEPT")
            d.text((i * tw + 3, 4), f"y{c['yaw_deg']} p{pitch:+d} {tag}", fill=(255, 230, 0))
        out = os.path.join(ROOT, f"proof/sheets354-unique/row-p{pitch:+d}.png")
        sheet_img.save(out)
        json.dump({"sources": ["assets/master/MASTER-figure-front-nopupils-native.png",
                               "assets/cells354/manifest.json"],
                   "resamples": 1, "nearest": False, "lane": "unique-rows-midtop",
                   "note": "row proof export from installed cells354 cells; REJ-KEPT = rejected panel, prior cell kept. — Muse Cape"},
                  open(out + ".gate.json", "w"), indent=1)
        print("sheet", out, sheet_img.size)

if __name__ == "__main__":
    main()
