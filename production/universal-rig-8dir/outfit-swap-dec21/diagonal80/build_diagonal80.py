#!/usr/bin/env python3
"""Build diagonal-80 spec artifacts: slots JSON + labeled proof diagram.
No character art is generated; new cells are OWED slots only."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "proof"), exist_ok=True)

PITCH = [  # existing rows, top to bottom (spherical-40-cell-labels.json)
    ("top-down", "Top-down looking down at him", 60),
    ("high", "High angle slightly above", 30),
    ("level", "Level eye-level", 0),
    ("low", "Low angle slightly below", -30),
    ("bottom-up", "Bottom-up looking up at him", -60),
]
EXISTING_YAW = [  # deg, slug, layman
    (0, "front", "front"), (45, "front-right-corner", "front-right corner"),
    (90, "right-side", "right side"), (135, "back-right-corner", "back-right corner"),
    (180, "back", "back"), (225, "back-left-corner", "back-left corner"),
    (270, "left-side", "left side"), (315, "front-left-corner", "front-left corner"),
]
NEW_YAW = [  # halfway between existing yaw steps: +22.5 deg offsets
    (22.5, "front-right-diagonal", "front-right diagonal", "mostly front, turned a little to his/her right"),
    (67.5, "right-front-diagonal", "right-front diagonal", "mostly right side, turned a little toward front"),
    (112.5, "right-back-diagonal", "right-back diagonal", "mostly right side, turned a little toward back"),
    (157.5, "back-right-diagonal", "back-right diagonal", "mostly back, turned a little to his/her right"),
    (202.5, "back-left-diagonal", "back-left diagonal", "mostly back, turned a little to his/her left"),
    (247.5, "left-back-diagonal", "left-back diagonal", "mostly left side, turned a little toward back"),
    (292.5, "left-front-diagonal", "left-front diagonal", "mostly left side, turned a little toward front"),
    (337.5, "front-left-diagonal", "front-left diagonal", "mostly front, turned a little to his/her left"),
]
CHARACTERS = [  # slug, display, base dependency for the diagonal default rows
    ("cape-jones", "Cape Jones", "Existing default 40 (white-eyes) is the reference base; cleaner-sheet lock like Velvet/BROTHERMAN. 40-pack verdict still pending - diagonal rows inherit that verdict state, never claim approved."),
    ("brotherman", "BROTHERMAN", "Existing default 40 is the reference base; cleaner-sheet lock. Bandana-missing level source cells must be fixed in the base/reference first so the defect is not copied into diagonal rows."),
    ("velvet", "Velvet", "Existing default 40/40 (yellow cheetah one-piece) is the reference base; cleaner-sheet lock. Pilot character for the diagonal expansion."),
    ("roxie", "Roxie", "BLOCKED until default-outfit base 40 passes (currently 1/40 default, 39 owed; existing 40/40 is the spy-catsuit swap). Diagonal DEFAULT rows only after default 40 passes eye-check. Catsuit diagonal rows, if ever ordered, are a separate swap bank, never the default."),
    ("sable", "Sable", "BLOCKED until default-outfit base 40 passes (currently 1/40 default, 39 owed; existing 40/40 is the spy-catsuit swap). Diagonal DEFAULT rows only after default 40 passes eye-check. Catsuit diagonal rows, if ever ordered, are a separate swap bank, never the default."),
    ("afrobeatz", "AfroBeatz", "Existing default 40/40 (chain-on) is the reference base. 40-pack verdict still pending - diagonal rows inherit that verdict state."),
    ("jerome", "Jerome", "40-cell chart APPROVED by owner Dec 21, 2026 23:06 CST ('Yeah I approve that') - that approved chart is the reference base. Boundary: sheet v3 / rig v3 / grill visibility / voice v3 are NOT approved by that verdict."),
    ("pantera-2d", "Pantera-2D", "Existing classic-purple 40/40 is the reference base. 2D fun swap/reference only; 3D Pantera stays show default and Episode 1 fight stays 3D. Diagonal rows are 2D-route only, never presented as the 3D version."),
]

slots = []
for slug, display, dependency in CHARACTERS:
    cell = 40
    for pslug, plabel, pdeg in PITCH:
        for i, (ydeg, yslug, ylay, yplain) in enumerate(NEW_YAW):
            cell += 1
            left = EXISTING_YAW[i]          # existing yaw just before (counterclockwise neighbour)
            right = EXISTING_YAW[(i + 1) % 8]  # existing yaw just after
            slots.append({
                "slot_id": f"{slug}/cell{cell:02d}-{pslug}-{yslug}",
                "character": display,
                "character_slug": slug,
                "cell": cell,
                "bank": "default",
                "pitch_row": plabel,
                "pitch_slug": pslug,
                "pitch_deg": pdeg,
                "yaw_deg": ydeg,
                "yaw_slug": yslug,
                "layman_name": f"{pslug} {ylay}",
                "plain_meaning": f"{plabel.lower()}, {yplain}",
                "between_existing": [f"{pslug} {left[2]} ({left[0]} deg)",
                                     f"{pslug} {right[2]} ({right[0]} deg)"],
                "status": "OWED",
                "art": None,
                "base_dependency": dependency,
            })

assert len(slots) == 320, len(slots)
assert len({s["slot_id"] for s in slots}) == 320
doc = {
    "standard": "diagonal-80-expansion-v1",
    "owner_order": "2026-12-21 23:06 CST: diagonal directions all around the full 360 for all characters, 20 or 40 more; Jerome 40-cell chart approved ('Yeah I approve that')",
    "math": {
        "existing_per_character": "8 yaw x 5 pitch = 40",
        "new_per_character": "8 diagonal yaw (22.5-degree offsets, halfway between existing yaw steps) x 5 pitch = 40 more",
        "total_per_character": 80,
        "characters": 8,
        "new_slots_total": 320,
        "grand_total_slots": 640,
        "denser_alternative_not_recommended_first": "halfway pitch too: 16 yaw x 9 pitch = 144/character (+104 over current 40, +64 over the 80 grid)",
    },
    "status_rule": "Every new slot is OWED with art=null. No generated character art, no faked cells. A slot leaves OWED only after reference-attached generation + eye-check gate pass (see DIAGONAL-80-SPEC-DEC21.md).",
    "jerome_approval_record": {
        "what": "Jerome 40-cell chart",
        "verdict": "APPROVED",
        "when": "2026-12-21 23:06 CST",
        "owner_words": "Yeah I approve that",
        "boundary": "Sheet v3, rig v3, grill visibility fix, and voice v3 are NOT approved by this verdict; each still needs its own verdict.",
    },
    "slots": slots,
}
with open(os.path.join(OUT, "diagonal80-slots.json"), "w") as f:
    json.dump(doc, f, indent=1)
print("slots:", len(slots))

# ---------------- proof diagram (no character art) ----------------
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def font(sz, bold=False, cond=False):
    name = "DejaVuSansCondensed" if cond else "DejaVuSans"
    if bold: name += "-Bold"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}.ttf", sz)

W, H = 2620, 1980
img = Image.new("RGB", (W, H), (18, 20, 28))
d = ImageDraw.Draw(img)
d.text((40, 28), "CAPE JONES CAST - DIAGONAL 80-CELL EXPANSION (spec diagram, no character art)", font=font(40, True), fill=(255, 255, 255))
d.text((40, 86), "Existing 40 = 8 yaw x 5 pitch (blue).  NEW diagonal 40 = 8 halfway yaw at 22.5-degree offsets x 5 pitch (orange, OWED).  Total 80 / character.",
       font=font(27), fill=(210, 220, 240))
d.text((40, 126), "8 characters x 40 new = 320 new slots; 640 total.  Cells 41-80 are the new diagonal slots; existing cells 1-40 keep their numbers.",
       font=font(27), fill=(210, 220, 240))
d.text((40, 166), "Jerome 40-cell chart: APPROVED Dec 21, 2026 23:06 CST (\"Yeah I approve that\") - sheet v3 / rig v3 / grill / voice NOT thereby approved.",
       font=font(27, True), fill=(140, 255, 170))

# interleaved 16 yaw columns: existing, new, existing, new...
cols = []
for i in range(8):
    cols.append(("old", EXISTING_YAW[i][0], EXISTING_YAW[i][2]))
    cols.append(("new", NEW_YAW[i][0], NEW_YAW[i][2]))

x0, y0, cw, ch = 250, 250, 145, 225
# column headers
for j, (kind, deg, name) in enumerate(cols):
    x = x0 + j * cw
    col = (255, 170, 60) if kind == "new" else (120, 180, 255)
    d.text((x + cw // 2, y0 - 34), f"{deg:g}\u00b0", font=font(24, True), fill=col, anchor="mm")
    d.text((x + cw // 2, y0 - 8), "NEW" if kind == "new" else "have", font=font(18, True), fill=col, anchor="mm")

for r, (pslug, plabel, pdeg) in enumerate(PITCH):
    y = y0 + r * ch
    d.text((x0 - 16, y + ch // 2 - 30), pslug.upper(), font=font(28, True), fill=(255, 255, 255), anchor="rm")
    d.text((x0 - 16, y + ch // 2 + 8), f"pitch {pdeg:+d}\u00b0", font=font(22), fill=(190, 200, 220), anchor="rm")
    d.text((x0 - 16, y + ch // 2 + 40), f"cells {r*8+1}-{r*8+8} / {41+r*8}-{48+r*8}", font=font(19), fill=(150, 160, 185), anchor="rm")
    new_idx = 0
    for j, (kind, deg, name) in enumerate(cols):
        x = x0 + j * cw
        if kind == "new":
            fill, edge, tcol = (92, 52, 14), (255, 170, 60), (255, 225, 190)
            cellno = 41 + r * 8 + new_idx; new_idx += 1
            tag = f"cell {cellno} OWED"
        else:
            fill, edge, tcol = (28, 44, 78), (120, 180, 255), (215, 232, 255)
            cellno = r * 8 + (j // 2) + 1
            tag = f"cell {cellno}"
        d.rounded_rectangle([x + 4, y + 6, x + cw - 4, y + ch - 6], 12, fill=fill, outline=edge, width=3)
        d.text((x + cw // 2, y + 32), tag, font=font(19, True, cond=True), fill=edge, anchor="mm")
        lines = [pslug] + name.split(" ")
        for k, ln in enumerate(lines[:4]):
            d.text((x + cw // 2, y + 74 + k * 31), ln, font=font(22, cond=True), fill=tcol, anchor="mm")
        d.text((x + cw // 2, y + ch - 28), f"yaw {deg:g}\u00b0", font=font(20), fill=tcol, anchor="mm")

ly = y0 + 5 * ch + 36
notes = [
    "How to read it: walk left to right and the character turns in 22.5-degree steps instead of 45 - front, front-right diagonal, front-right corner,",
    "right-front diagonal, right side... all the way around the full 360, on every pitch row (top-down / high / level / low / bottom-up).",
    "Owner words mapped: low + front-left diagonal = down-left feel; low + front-right diagonal = down-right; high + front-left diagonal = up-left;",
    "high + front-right diagonal = up-right - and the same diagonal fill-in continues around the back, so no direction is skipped.",
    "NOT the denser grid: halfway pitch rows too would be 16 yaw x 9 pitch = 144/character. Recommendation: yaw-diagonal 80 first.",
    "All 320 orange slots are OWED (art = none). Nothing here is generated character art and no cell is faked. Roxie/Sable diagonal default rows",
    "wait until their default-outfit base 40 passes; catsuit stays a separate swap bank. Pilot first: one character, one pitch row, eye-check, then batch.",
]
for i, n in enumerate(notes):
    d.text((40, ly + i * 38), n, font=font(26), fill=(225, 232, 245))
img.save(os.path.join(OUT, "proof", "diagonal80-proof.jpg"), quality=92)
print("proof saved", img.size)
