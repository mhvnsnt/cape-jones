#!/usr/bin/env python3
"""Tahoma2D lane for the Cape Jones turnaround 2D rig (round 4).

Writes, per piece set, a turnaround X-sheet an animator can open in
Tahoma2D / OpenToonz (File > Import > XDTS) with the rig's drawings as
levels, every drawing registered on the 1100x1500 rig canvas (turn axis
x 550, ground line y 1338), so cells swap with no hand placement:

  tahoma/<set>/cape_jones_turnaround_<set>.xdts
  tahoma/<set>/cape_jones_turnaround_<set>-xsheet.csv
  tahoma/<set>/levels/BODY/BODY_<n>.png   the 8 angle drawings
  tahoma/<set>/levels/HEAD/HEAD_<n>.png   head drawings, each where the rig
                                          puts it for that cell (head turn,
                                          mouth shapes)

The sheet, on twos at 24 fps:
  1. the 8 body angles, head straight, 6 frames each (0 .. -45)
  2. head turn on the front body, -85 .. +85 in 10 degree steps
  3. the drawn mouth set (rest, closed, halfsmile, A, E, O, TH) on the
     front, 3/4 and profile heads
Swap squash between angles is a pegbar move in a Tahoma2D scene; the XDTS
format carries cell timing only, so it is not in these cells.
Epistemic status: the XDTS layout matches the Purple Lot lane's exporter
(production/2d-parking-lot/clean-rig-cut/blender/export_tahoma_xdts.py,
published XDTS spec); not yet opened in Tahoma2D here (not installed).
Usage: python3 export_tahoma_turnaround.py [A] [B]        export + gate
       python3 export_tahoma_turnaround.py --check [A] [B] gate only
"""
import csv
import hashlib
import json
import os
import sys

import turnaround_rig as T

HERE = os.path.dirname(os.path.abspath(__file__))
HOLD = 6
ANGLES = [0, 45, 90, 135, 180, -135, -90, -45]
MOUTHS = ["rest", "closed", "halfsmile", "A", "E", "O", "TH"]


def sheet_rows():
    rows = []
    for a in ANGLES:
        rows.append(("angles", a, 0, "rest"))
    for h in range(-85, 86, 10):
        rows.append(("head turn", 0, h, "rest"))
    for a in (0, 45, 90):
        for m in MOUTHS:
            rows.append(("mouths", a, 0, m))
    return rows


def export(rig_set):
    T.use_set(rig_set)
    out = os.path.join(HERE, "tahoma", rig_set)
    levels = {"BODY": {}, "HEAD": {}}
    for lv in levels:
        os.makedirs(os.path.join(out, "levels", lv), exist_ok=True)

    def cell(lv, im):
        h = hashlib.sha1(im.tobytes()).hexdigest()
        if h not in levels[lv]:
            n = len(levels[lv]) + 1
            levels[lv][h] = n
            im.save(os.path.join(out, "levels", lv, "%s_%04d.png" % (lv, n)), optimize=True)
        return levels[lv][h]

    frames = []
    for part, body, head, mouth in sheet_rows():
        b, hd, left, top = T.layers(body, head, eyes="white", mouth=None if mouth == "rest" else mouth)
        hl = T._layer((T.CW, T.CH))
        hl.alpha_composite(hd, (left, top))
        cb, ch = cell("BODY", b), cell("HEAD", hl)
        for _ in range(HOLD):
            frames.append((part, body, head, mouth, cb, ch))
    with open(os.path.join(out, "cape_jones_turnaround_%s-xsheet.csv" % rig_set), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["frame", "part", "body_deg", "head_deg", "mouth", "BODY", "HEAD"])
        for i, r in enumerate(frames, 1):
            w.writerow([i] + list(r))
    tracks = []
    for no, (lv, col) in enumerate((("BODY", 4), ("HEAD", 5))):
        fr, last = [], None
        for i, r in enumerate(frames):
            if r[col] != last:
                fr.append({"frame": i, "data": [{"id": 0, "values": [str(r[col])]}]})
                last = r[col]
        tracks.append({"trackNo": no, "frames": fr})
    doc = {"header": {"cut": "1", "scene": "1"},
           "timeTables": [{"duration": len(frames), "name": "cape_jones_turnaround_" + rig_set,
                           "fields": [{"fieldId": 0, "tracks": tracks}],
                           "timeTableHeaders": [{"fieldId": 0, "names": ["BODY", "HEAD"]}]}],
           "version": 5}
    with open(os.path.join(out, "cape_jones_turnaround_%s.xdts" % rig_set), "w") as fh:
        fh.write("exchangeDigitalTimeSheet Save Data\n")
        json.dump(doc, fh, indent=1)
    print("wrote", out, "frames", len(frames), "BODY", len(levels["BODY"]), "HEAD", len(levels["HEAD"]))
    return out, frames


def check(rig_set):
    """Tahoma gate: the sheet opens as XDTS, every level drawing is on the
    registered rig canvas, and BODY + HEAD stacked in the cell order equal
    the 2D rig's own render() of that frame (soft head edges may round by a
    few values when stacked twice; no placement drift is allowed)."""
    import numpy as np
    from PIL import Image
    T.use_set(rig_set)
    out = os.path.join(HERE, "tahoma", rig_set)
    with open(os.path.join(out, "cape_jones_turnaround_%s.xdts" % rig_set)) as fh:
        assert fh.readline().strip() == "exchangeDigitalTimeSheet Save Data"
        doc = json.load(fh)
    assert doc["timeTables"][0]["timeTableHeaders"][0]["names"] == ["BODY", "HEAD"]
    with open(os.path.join(out, "cape_jones_turnaround_%s-xsheet.csv" % rig_set)) as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == doc["timeTables"][0]["duration"] == len(sheet_rows()) * HOLD
    worst = (0, 0)
    for r in rows[::HOLD]:
        b = Image.open(os.path.join(out, "levels", "BODY", "BODY_%04d.png" % int(r["BODY"]))).convert("RGBA")
        h = Image.open(os.path.join(out, "levels", "HEAD", "HEAD_%04d.png" % int(r["HEAD"]))).convert("RGBA")
        assert b.size == h.size == (T.CW, T.CH), "level not on the registered rig canvas"
        b.alpha_composite(h)
        m = None if r["mouth"] == "rest" else r["mouth"]
        ref = T.render(float(r["body_deg"]), float(r["head_deg"]), eyes="white", mouth=m)
        d = np.abs(np.asarray(b, int) - np.asarray(ref, int)).max(2)
        n, mx = int((d > 2).sum()), int(d.max())
        assert n <= 200 and mx <= 12, ("cell off the rig", r, n, mx)
        worst = max(worst, (n, mx))
    print("TAHOMA GATE PASSED", rig_set, "cells", len(rows) // HOLD, "worst edge px", worst)


if __name__ == "__main__":
    args = sys.argv[1:]
    gate = "--check" in args
    for s in ([a for a in args if a != "--check"] or ["A", "B"]):
        if not gate:
            export(s)
        check(s)
