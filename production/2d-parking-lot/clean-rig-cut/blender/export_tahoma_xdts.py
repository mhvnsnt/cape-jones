"""Tahoma2D lane: export the Purple Lot drawing swaps as an X-sheet.

Reads the X-sheet the Blender rig build writes (purple_lot_cutout_rig-
xsheet.json: one row per drawing on twos) and writes
  tahoma/purple_lot.xdts        - XDTS (eXchange Digital Timesheet), the
                                  timesheet format Tahoma2D / OpenToonz
                                  import (File > Import > XDTS)
  tahoma/purple_lot-xsheet.csv  - the same sheet as a plain CSV, like the
                                  repo's other X-sheets
  tahoma/levels/<LEVEL>/<n>.png - the drawings each level's cells point to
Levels: MOUTH (painted, closed, halfsmile, A, E, O, TH), HAND (gloved,
gloved_remote, bare_remote), EYES (white, smug, pupil).
Epistemic status: the XDTS layout follows the published XDTS spec; it has
not been opened in Tahoma2D on this machine yet (Tahoma2D isn't installed
here).
Usage: python3 export_tahoma_xdts.py
"""
import csv
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import render_clean_rig_cut as R  # noqa: E402

OUT = os.path.join(HERE, "tahoma")
LEVELS = {
    "MOUTH": ["painted", "closed", "halfsmile", "A", "E", "O", "TH"],
    "HAND": ["gloved", "gloved_remote", "bare_remote"],
    "EYES": ["white", "smug", "pupil"],
}


def level_drawings():
    head = R.sl("Head_Front")
    for i, name in enumerate(LEVELS["MOUTH"], 1):
        im = head.copy() if name == "painted" else R.draw_mouth(head.copy(), name, R.S)
        save("MOUTH", i, im)
    hand = R.limb_pieces("arm_L")["hand"]
    save("HAND", 1, hand.crop(hand.getbbox()))
    save("HAND", 2, R.v2("remote_small", 0.52))
    save("HAND", 3, R.part(os.path.join(R.HERE, "parts", "hand_bare_remote.png"), 0.52))
    e = R.v2("eyes_smug_sideeye", 0.42)
    for i, name in enumerate(LEVELS["EYES"], 1):
        im = head.copy()
        if name == "smug":
            im.alpha_composite(e, (round(im.size[0] / 2 - e.size[0] / 2), round(76.4 * R.S - e.size[1] / 2)))
        if name == "pupil":                       # pupil_gag dots, at the audience
            d = ImageDraw.Draw(im)
            r = max(1.5, 2.2 * R.S)
            for ex in (34.5, 82.9):
                x, y = ex * R.S, 76.5 * R.S
                d.ellipse((x - r, y - r, x + r, y + r), fill=(12, 8, 20, 255))
        save("EYES", i, im)


def save(level, n, im):
    d = os.path.join(OUT, "levels", level)
    os.makedirs(d, exist_ok=True)
    im.save(os.path.join(d, "%s_%04d.png" % (level, n)))


def main():
    xs = json.load(open(os.path.join(HERE, "purple_lot_cutout_rig-xsheet.json")))
    os.makedirs(OUT, exist_ok=True)
    rows = {r["frame"]: r for r in xs}
    cells = {lv: [] for lv in LEVELS}
    for f in range(1, R.NF + 1):
        r = rows.get(f - ((f - 1) % 2))
        for lv in LEVELS:
            if r is None:                                  # BLACK: empty cell
                cells[lv].append(None)
                continue
            key = {"MOUTH": r["mouth"], "HAND": r["hand"], "EYES": r["eyes"]}[lv]
            cells[lv].append(LEVELS[lv].index(key) + 1)
    with open(os.path.join(OUT, "purple_lot-xsheet.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["frame", "shot"] + list(LEVELS))
        for f in range(1, R.NF + 1):
            w.writerow([f, R.shot_of(f)] + [cells[lv][f - 1] or "" for lv in LEVELS])
    tracks = []
    for no, lv in enumerate(LEVELS):
        frames, last = [], "start"
        for i, c in enumerate(cells[lv]):
            if c != last:
                frames.append({"frame": i, "data": [{"id": 0, "values": [str(c) if c else "SYMBOL_NULL_CELL"]}]})
                last = c
        tracks.append({"trackNo": no, "frames": frames})
    doc = {"header": {"cut": "1", "scene": "1"},
           "timeTables": [{"duration": R.NF, "name": "purple_lot",
                           "fields": [{"fieldId": 0, "tracks": tracks}],
                           "timeTableHeaders": [{"fieldId": 0, "names": list(LEVELS)}]}],
           "version": 5}
    with open(os.path.join(OUT, "purple_lot.xdts"), "w") as fh:
        fh.write("exchangeDigitalTimeSheet Save Data\n")
        json.dump(doc, fh, indent=1)
    level_drawings()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
