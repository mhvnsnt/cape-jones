#!/usr/bin/env python3
"""Clean-354 full duplicate/perceptual audit (Dec 23). NO drawing, NO new cells.

ahash16 implementation reused verbatim from lane audits
(proof/drawn-*/build_proofs.py, identical in all 98 lane scripts):
RGBA composited over (40,40,50,255), convert L, resize 16x16 (PIL default
resample), bit = pixel > mean. Distance = Hamming distance of 256 bits.

Adjacency classes for a pair of grid cells (yaw step 11.25, pitch rows
+75..-75 step 15, plus poles):
  yaw-neighbor    same pitch, |dyaw| = 11.25 (wrap)
  pitch-neighbor  same yaw, adjacent pitch row (15 deg)  [quantization axis]
  diagonal        |dyaw| = 11.25 and adjacent pitch row
  pole-adjacent   pole vs any cell of the +-75 row
  non-adjacent    everything else (the real duplicate defect class)

Flag criteria (explicit, conservative):
  TIER-1 (not a clean unique step): cell in any ahash16 dist-0 pair.
  TIER-2 (redraw candidate): cell in any dist<=3 pair that is
         pitch-neighbor (pitch quantization), yaw-neighbor (yaw
         quantization), or non-adjacent (true duplicate).
         Diagonal dist<=3 pairs are reported but not tier-2 (expected:
         diagonal neighbours at 11.25 yaw / 15 pitch can legitimately
         silhouette-match at 16x16).
Writes proof/clean-354-audit.json. Signed — Muse Cape
"""
import hashlib, itertools, json, os, re
from collections import Counter, defaultdict
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
MANIFEST = ROOT + "proof/clean-354-manifest.json"
OUT = ROOT + "proof/clean-354-audit.json"
PITCHES = [75, 60, 45, 30, 15, 0, -15, -30, -45, -60, -75]

def ahash(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 50, 255)); bg.alpha_composite(im)
    g = bg.convert("L").resize((16, 16)); px = list(g.getdata()); avg = sum(px) / len(px)
    return "".join("1" if x > avg else "0" for x in px)

def parse(label):
    if label.startswith("pole-top"): return (None, 90)
    if label.startswith("pole-bottom"): return (None, -90)
    m = re.match(r"y([\d.]+) p([+-]\d+)", label)
    return (float(m.group(1)), int(m.group(2)))

def classify(a, b):
    (ya, pa), (yb, pb) = a, b
    if ya is None or yb is None:
        pole_p, other_p = (pa, pb) if ya is None else (pb, pa)
        if abs(pole_p) == 90 and abs(other_p) == 75 and (pole_p > 0) == (other_p > 0):
            return "pole-adjacent"
        return "non-adjacent"
    dyaw = min(abs(ya - yb), 360 - abs(ya - yb))
    dpitch_rows = abs(PITCHES.index(pa) - PITCHES.index(pb))
    if dyaw == 11.25 and dpitch_rows == 0: return "yaw-neighbor"
    if dyaw == 0 and dpitch_rows == 1: return "pitch-neighbor"
    if dyaw == 11.25 and dpitch_rows == 1: return "diagonal"
    return "non-adjacent"

def main():
    man = json.load(open(MANIFEST))
    cells, integrity = [], {"entries": len(man)}
    labels = [e["label"].replace(" NEW", "") for e in man]
    files = [e["file"] for e in man]
    integrity["dup_labels"] = [l for l, c in Counter(labels).items() if c > 1]
    integrity["dup_files"] = [f for f, c in Counter(files).items() if c > 1]
    integrity["new_labelled"] = [e["label"] for e in man if e["label"].endswith(" NEW")]
    rows = Counter()
    for e in man:
        yaw, pitch = parse(e["label"])
        rows[pitch] += 1
        path = ROOT + e["file"]
        rec = {"n": e["n"], "label": e["label"], "yaw": yaw, "pitch": pitch,
               "file": e["file"], "exists": os.path.exists(path)}
        if rec["exists"]:
            im = Image.open(path)
            rec["size"] = list(im.size); rec["mode"] = im.mode
            rec["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
            rec["ahash16"] = ahash(path)
        cells.append(rec)
    integrity["rows"] = {str(p): rows[p] for p in [90] + PITCHES + [-90]}
    integrity["missing_files"] = [c["label"] for c in cells if not c["exists"]]
    integrity["distinct_sha256"] = len({c["sha256"] for c in cells if c["exists"]})
    integrity["distinct_ahash16"] = len({c["ahash16"] for c in cells if c["exists"]})
    integrity["dims_modes"] = dict(Counter(
        f"{c['size'][0]}x{c['size'][1]} {c['mode']}" for c in cells if c["exists"]))
    integrity["poles"] = [{"label": c["label"], "size": c.get("size"), "mode": c.get("mode")}
                          for c in cells if c["yaw"] is None]
    integrity["non_800x1200_rgba"] = [c["label"] for c in cells
                                      if c["exists"] and (c["size"] != [800, 1200] or c["mode"] != "RGBA")]

    pairs = []
    for a, b in itertools.combinations(cells, 2):
        if not (a["exists"] and b["exists"]): continue
        d = sum(x != y for x, y in zip(a["ahash16"], b["ahash16"]))
        if d <= 20:
            pairs.append({"a": a["label"], "b": b["label"], "dist": d,
                          "class": classify((a["yaw"], a["pitch"]), (b["yaw"], b["pitch"])),
                          "a_pitch": a["pitch"], "b_pitch": b["pitch"]})
    pairs.sort(key=lambda p: (p["dist"], p["a"], p["b"]))

    thresholds = {}
    for t in (0, 3, 5, 10, 20):
        sub = [p for p in pairs if p["dist"] <= t]
        thresholds[str(t)] = {"pairs": len(sub),
                              "by_class": dict(Counter(p["class"] for p in sub)),
                              "cells_involved": len({p["a"] for p in sub} | {p["b"] for p in sub})}

    per_row = {}
    for p in [90] + PITCHES + [-90]:
        sub = [q for q in pairs if p in (q["a_pitch"], q["b_pitch"])]
        per_row[str(p)] = {f"<={t}": sum(1 for q in sub if q["dist"] <= t)
                           for t in (0, 3, 5, 10, 20)}

    tier1 = sorted({p["a"] for p in pairs if p["dist"] == 0} |
                   {p["b"] for p in pairs if p["dist"] == 0})
    tier2_pairs = [p for p in pairs if p["dist"] <= 3 and p["class"] != "diagonal"]
    tier2 = sorted({p["a"] for p in tier2_pairs} | {p["b"] for p in tier2_pairs})
    # The "newer/intermediate" side of each tier-2 pair is the redraw
    # candidate; both sides listed, candidate side marked in the doc.
    audit = {
        "audit": "clean-354 full duplicate/perceptual audit, Dec 23",
        "manifest": "proof/clean-354-manifest.json",
        "method": "ahash16 verbatim from proof/drawn-*/build_proofs.py: RGBA over "
                  "(40,40,50,255), L, resize 16x16, bit>mean; Hamming distance /256. "
                  "All 62481 pairs. Adjacency classes + tier criteria in "
                  "proof/audit_clean354.py docstring.",
        "total_pairs": len(cells) * (len(cells) - 1) // 2,
        "integrity": integrity,
        "thresholds": thresholds,
        "per_row_pair_counts": per_row,
        "tier1_dist0_cells": tier1,
        "tier2_le3_nondiagonal_cells": tier2,
        "pairs_le20": pairs,
        "cells": [{k: c[k] for k in ("n", "label", "yaw", "pitch", "file", "size", "mode", "sha256")}
                  for c in cells],
        "signed": "— Muse Cape",
    }
    json.dump(audit, open(OUT, "w"), indent=1)
    print(json.dumps({"integrity": integrity, "thresholds": thresholds,
                      "per_row": per_row,
                      "tier1_n": len(tier1), "tier1": tier1,
                      "tier2_n": len(tier2), "tier2": tier2}, indent=1))
    print("\nPAIRS <=5:")
    for p in pairs:
        if p["dist"] <= 5: print(p["dist"], p["class"], "|", p["a"], "<->", p["b"])
    print("\nNON-ADJACENT PAIRS <=20:")
    for p in pairs:
        if p["class"] == "non-adjacent": print(p["dist"], "|", p["a"], "<->", p["b"])

if __name__ == "__main__":
    main()
