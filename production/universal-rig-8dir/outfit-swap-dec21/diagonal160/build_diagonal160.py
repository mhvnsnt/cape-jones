#!/usr/bin/env python3
"""Build diagonal-160 spec artifacts: slots JSON + labeled proof diagram.

Deterministic. No character art is generated; every owed cell is an OWED
slot with art=null. Nothing is faked.

Math: 160 = 32 yaw directions (11.25-degree steps) x 5 pitch rows.
  layer "existing"   : 8 yaw at multiples of 45 deg        -> cells 1-40,   HELD
  layer "diagonal"   : 8 yaw at 22.5-degree offsets        -> cells 41-80,  OWED
  layer "in-between" : 16 yaw at 11.25 odd offsets         -> cells 81-160, OWED
Per character: 40 held + 120 owed = 160. 8 characters: 1280 slots, 960 owed.
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "proof"), exist_ok=True)

PITCH = [  # existing rows, top to bottom (unchanged from the 40/80 specs)
    ("top-down", "Top-down looking down at him", 60),
    ("high", "High angle slightly above", 30),
    ("level", "Level eye-level", 0),
    ("low", "Low angle slightly below", -30),
    ("bottom-up", "Bottom-up looking up at him", -60),
]

# The 32 yaw directions in dial order. Degrees are PRIMARY; layman name is
# secondary. Existing 8 and diagonal 8 names are carried over unchanged from
# the 40/80 specs. The 16 new in-between names use "leaning": the anchor
# direction the drawing sits nearest, leaning toward the next direction.
# (yaw_deg, slug, layman, layer, plain meaning)
YAW32 = [
    (0.0,    "front",                        "front",                        "existing",   "facing the camera straight on"),
    (11.25,  "front-leaning-right",          "front leaning right",          "in-between", "mostly front, just starting to turn to his/her right"),
    (22.5,   "front-right-diagonal",         "front-right diagonal",         "diagonal",   "mostly front, turned a little to his/her right"),
    (33.75,  "front-right-corner-leaning-front", "front-right corner leaning front", "in-between", "almost the front-right corner, still a touch toward front"),
    (45.0,   "front-right-corner",           "front-right corner",           "existing",   "halfway between front and right side"),
    (56.25,  "front-right-corner-leaning-right", "front-right corner leaning right", "in-between", "just past the front-right corner, leaning toward right side"),
    (67.5,   "right-front-diagonal",         "right-front diagonal",         "diagonal",   "mostly right side, turned a little toward front"),
    (78.75,  "right-side-leaning-front",     "right side leaning front",     "in-between", "almost pure right side, still a touch toward front"),
    (90.0,   "right-side",                   "right side",                   "existing",   "pure right profile"),
    (101.25, "right-side-leaning-back",      "right side leaning back",      "in-between", "just past right side, leaning toward back"),
    (112.5,  "right-back-diagonal",          "right-back diagonal",          "diagonal",   "mostly right side, turned a little toward back"),
    (123.75, "back-right-corner-leaning-right", "back-right corner leaning right", "in-between", "almost the back-right corner, still a touch toward right side"),
    (135.0,  "back-right-corner",            "back-right corner",            "existing",   "halfway between right side and back"),
    (146.25, "back-right-corner-leaning-back", "back-right corner leaning back", "in-between", "just past the back-right corner, leaning toward back"),
    (157.5,  "back-right-diagonal",          "back-right diagonal",          "diagonal",   "mostly back, turned a little to his/her right"),
    (168.75, "back-leaning-right",           "back leaning right",           "in-between", "mostly back, just a touch toward his/her right"),
    (180.0,  "back",                         "back",                         "existing",   "facing directly away"),
    (191.25, "back-leaning-left",            "back leaning left",            "in-between", "mostly back, just a touch toward his/her left"),
    (202.5,  "back-left-diagonal",           "back-left diagonal",           "diagonal",   "mostly back, turned a little to his/her left"),
    (213.75, "back-left-corner-leaning-back", "back-left corner leaning back", "in-between", "almost the back-left corner, still a touch toward back"),
    (225.0,  "back-left-corner",             "back-left corner",             "existing",   "halfway between back and left side"),
    (236.25, "back-left-corner-leaning-left", "back-left corner leaning left", "in-between", "just past the back-left corner, leaning toward left side"),
    (247.5,  "left-back-diagonal",           "left-back diagonal",           "diagonal",   "mostly left side, turned a little toward back"),
    (258.75, "left-side-leaning-back",       "left side leaning back",       "in-between", "almost pure left side, still a touch toward back"),
    (270.0,  "left-side",                    "left side",                    "existing",   "pure left profile"),
    (281.25, "left-side-leaning-front",      "left side leaning front",      "in-between", "just past left side, leaning toward front"),
    (292.5,  "left-front-diagonal",          "left-front diagonal",          "diagonal",   "mostly left side, turned a little toward front"),
    (303.75, "front-left-corner-leaning-left", "front-left corner leaning left", "in-between", "almost the front-left corner, still a touch toward left side"),
    (315.0,  "front-left-corner",            "front-left corner",            "existing",   "halfway between left side and front"),
    (326.25, "front-left-corner-leaning-front", "front-left corner leaning front", "in-between", "just past the front-left corner, leaning toward front"),
    (337.5,  "front-left-diagonal",          "front-left diagonal",          "diagonal",   "mostly front, turned a little to his/her left"),
    (348.75, "front-leaning-left",           "front leaning left",           "in-between", "mostly front, just starting to turn to his/her left"),
]

CHARACTERS = [  # slug, display, base dependency (carried from the 80 spec)
    ("velvet", "Velvet", "Existing default 40/40 (yellow cheetah one-piece) is the reference base; cleaner-sheet lock. Pilot character for the diagonal and in-between expansion."),
    ("afrobeatz", "AfroBeatz", "Existing default 40/40 (chain-on) is the reference base. 40-pack verdict still pending - diagonal/in-between rows inherit that verdict state."),
    ("cape-jones", "Cape Jones", "Existing default 40 (white-eyes) is the reference base; cleaner-sheet lock like Velvet/BROTHERMAN. 40-pack verdict still pending - diagonal/in-between rows inherit that verdict state, never claim approved."),
    ("brotherman", "BROTHERMAN", "Existing default 40 is the reference base; cleaner-sheet lock. Bandana-missing level source cells must be fixed in the base/reference first so the defect is not copied into diagonal/in-between rows."),
    ("pantera-2d", "Pantera-2D", "Existing classic-purple 40/40 is the reference base. 2D fun swap/reference only; 3D Pantera stays show default and Episode 1 fight stays 3D. Diagonal/in-between rows are 2D-route only, never presented as the 3D version."),
    ("jerome", "Jerome", "40-cell chart APPROVED by owner Dec 21, 2026 23:06 CST ('Yeah I approve that') - that approved chart is the reference base. Boundary: sheet v3 / rig v3 / grill visibility / voice v3 are NOT approved by that verdict; each still needs its own verdict."),
    ("roxie", "Roxie", "BLOCKED until default-outfit base 40 passes (currently 1/40 default, 39 owed; existing 40/40 is the spy-catsuit swap). Diagonal AND in-between DEFAULT rows only after default 40 passes eye-check. Catsuit rows, if ever ordered, are a separate swap bank, never the default."),
    ("sable", "Sable", "BLOCKED until default-outfit base 40 passes (currently 1/40 default, 39 owed; existing 40/40 is the spy-catsuit swap). Diagonal AND in-between DEFAULT rows only after default 40 passes eye-check. Catsuit rows, if ever ordered, are a separate swap bank, never the default."),
]


def cell_number(layer, pitch_index, yaw_index_within_layer):
    """Storage ids: existing 1-40, diagonal 41-80, in-between 81-160.
    Within a layer: pitch rows top-down -> bottom-up, yaw ascending."""
    base = {"existing": 1, "diagonal": 41, "in-between": 81}[layer]
    per_row = {"existing": 8, "diagonal": 8, "in-between": 16}[layer]
    return base + pitch_index * per_row + yaw_index_within_layer


# index of each yaw entry within its own layer (for cell numbering)
layer_counter = {"existing": 0, "diagonal": 0, "in-between": 0}
YAW_INDEX_IN_LAYER = []
for entry in YAW32:
    YAW_INDEX_IN_LAYER.append(layer_counter[entry[3]])
    layer_counter[entry[3]] += 1
assert layer_counter == {"existing": 8, "diagonal": 8, "in-between": 16}, layer_counter


def fmt_deg(d):
    return f"{d:g}"


slots = []
for slug, display, dependency in CHARACTERS:
    for p_idx, (pslug, plabel, pdeg) in enumerate(PITCH):
        for y_idx, (ydeg, yslug, ylay, layer, yplain) in enumerate(YAW32):
            cell = cell_number(layer, p_idx, YAW_INDEX_IN_LAYER[y_idx])
            # immediate neighbours on the 160 dial (same pitch, +/-11.25 deg)
            neighbours = []
            for delta in (-1, 1):
                n_idx = (y_idx + delta) % 32
                ndeg, nslug, nlay, nlayer, _ = YAW32[n_idx]
                ncell = cell_number(nlayer, p_idx, YAW_INDEX_IN_LAYER[n_idx])
                neighbours.append({
                    "slot_id": f"{slug}/cell{ncell:03d}-{pslug}-{nslug}",
                    "cell": ncell,
                    "yaw_deg": ndeg,
                    "layman_name": f"{pslug} {nlay}",
                    "layer": nlayer,
                    "status": "HELD" if nlayer == "existing" else "OWED",
                })
            # generation reference neighbours: the two already-built-grid cells
            # this drawing must sit truthfully between. Diagonal cells are
            # judged against the existing 40; in-between cells against the
            # 80 grid (existing + diagonal). Existing cells are the base.
            if layer == "diagonal":
                ref_idx = [(y_idx - 2) % 32, (y_idx + 2) % 32]
            elif layer == "in-between":
                ref_idx = [(y_idx - 1) % 32, (y_idx + 1) % 32]
            else:
                ref_idx = []
            reference_neighbours = []
            for n_idx in ref_idx:
                ndeg, nslug, nlay, nlayer, _ = YAW32[n_idx]
                ncell = cell_number(nlayer, p_idx, YAW_INDEX_IN_LAYER[n_idx])
                reference_neighbours.append({
                    "slot_id": f"{slug}/cell{ncell:03d}-{pslug}-{nslug}",
                    "cell": ncell,
                    "yaw_deg": ndeg,
                    "layman_name": f"{pslug} {nlay}",
                    "layer": nlayer,
                })
            slots.append({
                "slot_id": f"{slug}/cell{cell:03d}-{pslug}-{yslug}",
                "character": display,
                "character_slug": slug,
                "cell": cell,
                "bank": "default",
                "layer": layer,
                "pitch_row": plabel,
                "pitch_slug": pslug,
                "pitch_deg": pdeg,
                "yaw_deg": ydeg,
                "yaw_slug": yslug,
                "layman_name": f"{pslug} {ylay}",
                "plain_meaning": f"{plabel.lower()}, {yplain}",
                "dial_neighbours": neighbours,
                "reference_neighbours": reference_neighbours,
                "status": "HELD" if layer == "existing" else "OWED",
                "art": "existing-40-chart" if layer == "existing" else None,
                "base_dependency": dependency,
            })

# ---- programmatic count verification (fails loudly, never silently) ----
from collections import Counter

assert len(slots) == 1280, len(slots)
assert len({s["slot_id"] for s in slots}) == 1280
per_char = Counter(s["character"] for s in slots)
assert set(per_char.values()) == {160}, per_char
assert len(per_char) == 8, per_char
by_status = Counter(s["status"] for s in slots)
assert by_status == {"HELD": 320, "OWED": 960}, by_status
by_layer = Counter(s["layer"] for s in slots)
assert by_layer == {"existing": 320, "diagonal": 320, "in-between": 640}, by_layer
for slug, display, _ in CHARACTERS:
    mine = [s for s in slots if s["character_slug"] == slug]
    assert Counter(s["status"] for s in mine) == {"HELD": 40, "OWED": 120}, display
    assert sorted(s["cell"] for s in mine) == list(range(1, 161)), display
    assert len({(s["pitch_deg"], s["yaw_deg"]) for s in mine}) == 160, display
# yaw grid is exactly 32 directions at 11.25-degree steps
assert [e[0] for e in YAW32] == [i * 11.25 for i in range(32)]

doc = {
    "standard": "diagonal-160-expansion-v1",
    "supersedes": "diagonal-80-expansion-v1 (DIAGONAL-80-SPEC-DEC21.md) - the 80 grid is kept whole inside this one; existing cells 1-40 and diagonal cells 41-80 keep their numbers and names",
    "owner_order": "2026-12-21 23:09 CST: double again with in-between angles to 160 per character, more FPS/realistic at every angle, full Gumball/Foster's-level rigs that turn/go around/move arms/do everything full 360 like real 3D space even though 2D",
    "math": {
        "grid": "32 yaw directions (11.25-degree steps) x 5 pitch rows (+60/+30/0/-30/-60) = 160 per character",
        "existing_40": "8 yaw (45-degree steps) x 5 pitch = 40, HELD, cells 1-40",
        "diagonal_40": "8 yaw at 22.5-degree offsets x 5 pitch = 40, OWED, cells 41-80",
        "in_between_80": "16 yaw at 11.25 odd offsets (11.25, 33.75, ..., 348.75) x 5 pitch = 80, OWED, cells 81-160",
        "total_per_character": 160,
        "owed_new_per_character": 120,
        "characters": 8,
        "total_slots": 1280,
        "held_slots": 320,
        "owed_slots": 960,
    },
    "fps_plain": "More angle drawings = smaller angle jump per swap (45 -> 22.5 -> 11.25 degrees), so turns read smoother and more realistic at every angle. It is NOT literally higher FPS: playback FPS and timing are separate (exposure/timing charts, ones/twos). Movement comes from inbetweens + pose banks + arm/hand/mouth/eye/outfit swap banks per angle; arms move via arm pose banks parented in sandwich slots, not from body angle cells alone.",
    "status_rule": "Existing 40 per character are HELD (the base chart). Diagonal 40 and in-between 80 per character are OWED with art=null. No generated character art, no faked cells. HELD means the chart slot is held, not that every character's default base is approved/passed - see base_dependency per slot (Roxie/Sable default base must still pass; Jerome boundary below). A slot leaves OWED only after reference-attached generation + eye-check gate pass (see DIAGONAL-160-SPEC-DEC21.md).",
    "jerome_approval_record": {
        "what": "Jerome 40-cell chart",
        "verdict": "APPROVED",
        "when": "2026-12-21 23:06 CST",
        "owner_words": "Yeah I approve that",
        "boundary": "Sheet v3, rig v3, grill visibility fix, and voice v3 are NOT approved by that verdict; each still needs its own verdict. The approved chart is Jerome's reference base for diagonal/in-between rows.",
    },
    "counts_verified": {
        "total_slots": len(slots),
        "per_character": dict(sorted(per_char.items())),
        "by_status": dict(by_status),
        "by_layer": dict(by_layer),
    },
    "slots": slots,
}
with open(os.path.join(OUT, "diagonal160-slots.json"), "w") as f:
    json.dump(doc, f, indent=1)
print("slots:", len(slots), "| held:", by_status["HELD"], "| owed:", by_status["OWED"],
      "| per char:", dict(per_char))

# ---------------- proof diagram (no character art) ----------------
def font(sz, bold=False):
    name = "DejaVuSans-Bold" if bold else "DejaVuSans"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}.ttf", sz)


LAYER_STYLE = {
    "existing":   ((28, 44, 78),  (120, 180, 255), (215, 232, 255), "HELD"),
    "diagonal":   ((92, 52, 14),  (255, 170, 60),  (255, 225, 190), "OWED"),
    "in-between": ((24, 70, 52),  (80, 230, 170),  (215, 255, 238), "OWED"),
}

CW, CH = 96, 128           # grid cell size
X0, Y0 = 300, 725          # grid origin (below title + comparison panel)
W = X0 + 32 * CW + 40
H = Y0 + 5 * CH + 330
img = Image.new("RGB", (W, H), (18, 20, 28))
d = ImageDraw.Draw(img)

d.text((40, 26), "CAPE JONES CAST - 160-CELL TURN SYSTEM (spec diagram, no character art)",
       font=font(42, True), fill=(255, 255, 255))
d.text((40, 84), "160 / character = 32 yaw directions (11.25-degree steps) x 5 pitch rows.  Existing 40 HELD (blue) + diagonal 40 OWED (orange) + in-between 80 OWED (green).",
       font=font(27), fill=(210, 220, 240))
d.text((40, 122), "8 characters x 160 = 1280 slots; owed new = 120 / character, 960 cast.  Cells 1-40 existing, 41-80 diagonal, 81-160 in-between. Degrees are the primary name.",
       font=font(27), fill=(210, 220, 240))
d.text((40, 160), "Jerome 40-cell chart: APPROVED Dec 21, 2026 23:06 CST (\"Yeah I approve that\") - sheet v3 / rig v3 / grill / voice NOT thereby approved.",
       font=font(27, True), fill=(140, 255, 170))

# --- step-resolution comparison: 40 vs 80 vs 160 (one pitch row, top view) ---
d.text((40, 216), "STEP RESOLUTION - how big the angle jump is each time the drawing swaps (one pitch row, looking down on the turn):",
       font=font(28, True), fill=(255, 255, 255))
panels = [
    ("40 cells", "8 yaw / row", "45-degree jumps", 8, (120, 180, 255)),
    ("80 cells", "16 yaw / row", "22.5-degree jumps", 16, (255, 170, 60)),
    ("160 cells", "32 yaw / row", "11.25-degree jumps", 32, (80, 230, 170)),
]
for i, (title, sub, jump, n, col) in enumerate(panels):
    cx = 430 + i * 1050
    cy, r = 425, 132
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 100, 125), width=3)
    for k in range(n):
        a = math.radians(k * 360.0 / n - 90)
        x1, y1 = cx + (r - 26) * math.cos(a), cy + (r - 26) * math.sin(a)
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([x1, y1, x2, y2], fill=col, width=5)
        d.ellipse([x2 - 6, y2 - 6, x2 + 6, y2 + 6], fill=col)
    d.text((cx, cy - 26), title, font=font(40, True), fill=col, anchor="mm")
    d.text((cx, cy + 18), sub, font=font(26), fill=(225, 232, 245), anchor="mm")
    d.text((cx, cy + 54), jump, font=font(26, True), fill=(255, 255, 255), anchor="mm")
    if i < 2:
        d.text((cx + 525, cy), "double >", font=font(30, True), fill=(160, 170, 195), anchor="mm")
d.text((40, 582), "Smaller jumps = smoother, more realistic turn at every angle. That is angle resolution, not literally higher FPS - playback FPS/timing (ones/twos) is separate.",
       font=font(27), fill=(225, 232, 245))

# --- main grid: 5 pitch rows x 32 yaw columns ---
for j, (ydeg, yslug, ylay, layer, _) in enumerate(YAW32):
    x = X0 + j * CW
    col = LAYER_STYLE[layer][1]
    d.text((x + CW // 2, Y0 - 40), f"{fmt_deg(ydeg)}\u00b0", font=font(21, True), fill=col, anchor="mm")
    tag = {"existing": "have", "diagonal": "diag", "in-between": "in-betw"}[layer]
    d.text((x + CW // 2, Y0 - 14), tag, font=font(17, True), fill=col, anchor="mm")

for r, (pslug, plabel, pdeg) in enumerate(PITCH):
    y = Y0 + r * CH
    d.text((X0 - 18, y + CH // 2 - 34), pslug.upper(), font=font(27, True), fill=(255, 255, 255), anchor="rm")
    d.text((X0 - 18, y + CH // 2 + 2), f"pitch {pdeg:+d}\u00b0", font=font(22), fill=(190, 200, 220), anchor="rm")
    d.text((X0 - 18, y + CH // 2 + 34), f"cells {r*8+1}-{r*8+8} / {41+r*8}-{48+r*8} / {81+r*16}-{96+r*16}", font=font(17), fill=(150, 160, 185), anchor="rm")
    for j, (ydeg, yslug, ylay, layer, _) in enumerate(YAW32):
        x = X0 + j * CW
        fill, edge, tcol, status = LAYER_STYLE[layer]
        cell = cell_number(layer, r, YAW_INDEX_IN_LAYER[j])
        d.rounded_rectangle([x + 3, y + 4, x + CW - 3, y + CH - 4], 10, fill=fill, outline=edge, width=3)
        d.text((x + CW // 2, y + 24), f"cell {cell}", font=font(20, True), fill=edge, anchor="mm")
        # layman name, wrapped by hand to fit the narrow cell
        words, lines, cur = ylay.split(" "), [], ""
        for w_ in words:
            if len(cur) + len(w_) + 1 > 11 and cur:
                lines.append(cur); cur = w_
            else:
                cur = f"{cur} {w_}".strip()
        if cur:
            lines.append(cur)
        for k, ln in enumerate(lines[:4]):
            d.text((x + CW // 2, y + 47 + k * 19), ln, font=font(15), fill=tcol, anchor="mm")
        d.text((x + CW // 2, y + CH - 13), status, font=font(15, True), fill=edge, anchor="mm")

ly = Y0 + 5 * CH + 34
notes = [
    "How to read it: walk left to right on any row and the character turns in 11.25-degree steps - front, front leaning right, front-right diagonal,",
    "front-right corner leaning front, front-right corner... all the way around the full 360, on every pitch row (top-down / high / level / low / bottom-up).",
    "Blue = existing 40 (HELD base chart). Orange = diagonal 40 (OWED). Green = new in-between 80 (OWED). 960 owed slots cast-wide; nothing here is",
    "generated character art and no cell is faked. Arms/hands/mouth/eyes/outfits move via swap banks parented per angle - body cells alone do not move arms.",
    "Roxie/Sable diagonal + in-between default rows wait until their default-outfit base 40 passes; catsuit stays a separate bank. Pilot first: Velvet level",
    "row diagonal, eye-check the interleaved strip, then in-between, then batch. Build the views/poses episodes use first; promote recurring ones.",
]
for i, n in enumerate(notes):
    d.text((40, ly + i * 40), n, font=font(26), fill=(225, 232, 245))

img.save(os.path.join(OUT, "proof", "diagonal160-proof.jpg"), quality=92)
print("proof saved", img.size)
