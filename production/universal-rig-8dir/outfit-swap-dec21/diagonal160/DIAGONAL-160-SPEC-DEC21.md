# 160-cell turn system spec — Cape Jones cast (owner Dec 21, 2026 23:09 CST)

Owner order: double again with in-between angles to **160 per character**,
more FPS/realistic at every angle, build full Gumball/Foster's-level rigs
that turn, go around, move arms, do everything full 360 like real 3D space
even though 2D.

**Yes — this spec is the plan. It supersedes/extends the 80 spec**
(`../diagonal80/DIAGONAL-80-SPEC-DEC21.md`): the 80 grid is kept whole inside
the 160 grid, existing cells 1–40 and diagonal cells 41–80 keep their numbers
and names, and the new in-between cells are 81–160. **No character art was
generated for this spec and no cell is faked: every diagonal and in-between
slot is OWED until it is made and eye-checked.**

## The math, plain

| Grid | Yaw directions (per pitch row) | Angle jump per swap | x 5 pitch rows | Per character | 8 characters |
|---|---|---|---|---|---|
| Existing 40 | 8 (every 45°) | 45° | 8 x 5 | **40 HELD** | 320 held |
| Diagonal 80 | 16 (every 22.5°) | 22.5° | 16 x 5 | **80** (40 held + 40 diagonal OWED) | 640 |
| **In-between 160** | **32 (every 11.25°)** | **11.25°** | **32 x 5** | **160** (40 held + 40 diagonal OWED + 80 in-between OWED) | **1280** |

- **160 = 32 yaw directions (11.25-degree steps) x 5 pitch rows**
  (+60 top-down / +30 high / 0 level / −30 low / −60 bottom-up).
- Existing 40 (8 yaw at 0, 45, 90 … 315) **+ diagonal 40** (8 yaw at the
  22.5° offsets: 22.5, 67.5 … 337.5) **= 80**; **+ new in-between 80**
  (16 yaw at the 11.25° odd offsets: 11.25, 33.75, 56.25 … 348.75, x 5 pitch)
  **= 160 per character.**
- **All 8 characters x 160 = 1280 total slots. Owed new = 120 per character
  (40 diagonal + 80 in-between), 960 cast-wide.** Machine-readable list with
  every slot: `diagonal160-slots.json` (counts verified programmatically by
  `build_diagonal160.py`, which fails loudly if they drift).

## "More FPS" — said plainly and honestly

More angle drawings = **smoother turn/step resolution**: the angle jump each
time the drawing swaps shrinks 45° → 22.5° → 11.25°, so the character reads
correct and realistic at every angle instead of snapping between far-apart
views. That is what doubling buys, and it is real.

It is **NOT literally higher FPS**. Playback FPS and timing are a separate
thing: exposure/timing charts, ones and twos, how long each drawing is held.
A 160-cell rig can still be timed on twos, and a 40-cell rig on ones; the
cell count sets how fine the angles are, the timing chart sets how fast they
play. Both matter; neither substitutes for the other.

And body angle cells alone do not make movement. Movement comes from
**inbetweens + pose banks + arm/hand/mouth/eye/outfit swap banks per angle**,
timed on the exposure chart. In particular **arms move via arm pose banks
parented in sandwich slots** (arm pieces layered in front of / behind the
torso at the shoulder pivot, swapped per pose), not from body angle cells
alone. A character with 160 body angles and one arm pose still cannot wave.

## How 2D does "full 360 like real 3D space" (the Gumball/Foster's way)

This is a 2D rig, and 2D is 2D: there is no model to rotate. The full-360
effect is **drawing substitution through pre-drawn angles on locked pivots,
inside a layered room/comp**:

- The animator/rig picks the pre-drawn angle cell nearest the direction the
  character faces (now within 5.625° instead of 22.5°), on the same locked
  pivot/registration, so swapping angles never pops, shrinks or slides.
- Head, torso, arms, hands, mouth, eyes and outfit pieces are separate
  sandwich layers with their own pivots and swap banks, frame-aligned per
  angle — so the character can turn *while* talking, gesturing, walking.
- The room is layered (background plates, midground, foreground, floor
  contact/shadow), and the character moves through it by position + scale +
  angle-cell choice. That layered comp is what sells "moving in 3D space."
- **There is no auto-360 dial.** Measured Giga-rig evidence: production 2D
  rigs of this class do not rotate a drawing through arbitrary angles; they
  substitute pre-drawn views. Anyone promising a dial that spins a flat
  drawing into a true new angle is selling a 2.5D cheat, which is banned.
  160 pre-drawn angles is how the turn gets fine — by drawings, not by a dial.

## The 32 yaw directions: degrees primary, layman secondary

**Degrees are the primary name** (11.25° steps are too fine for layman words
alone to stay unambiguous); the layman name rides along for plain talk.
Existing 8 and diagonal 8 layman names are unchanged from the 40/80 specs.
The 16 new in-between names use **"leaning"**: the anchor direction the
drawing sits nearest, leaning toward the next direction. Full cell name =
pitch word + direction, e.g. "level front leaning right",
"low back-left corner leaning left". Cell numbers below are per pitch row
(top-down / high / level / low / bottom-up).

| Yaw | Layman direction | Layer | Cells (5 rows) | Sits between |
|---|---|---|---|---|
| 0° | front | existing HELD | 1 / 9 / 17 / 25 / 33 | — |
| 11.25° | front leaning right | **in-between OWED** | 81 / 97 / 113 / 129 / 145 | front ↔ front-right diagonal |
| 22.5° | front-right diagonal | diagonal OWED | 41 / 49 / 57 / 65 / 73 | front ↔ front-right corner |
| 33.75° | front-right corner leaning front | **in-between OWED** | 82 / 98 / 114 / 130 / 146 | front-right diagonal ↔ front-right corner |
| 45° | front-right corner | existing HELD | 2 / 10 / 18 / 26 / 34 | — |
| 56.25° | front-right corner leaning right | **in-between OWED** | 83 / 99 / 115 / 131 / 147 | front-right corner ↔ right-front diagonal |
| 67.5° | right-front diagonal | diagonal OWED | 42 / 50 / 58 / 66 / 74 | front-right corner ↔ right side |
| 78.75° | right side leaning front | **in-between OWED** | 84 / 100 / 116 / 132 / 148 | right-front diagonal ↔ right side |
| 90° | right side | existing HELD | 3 / 11 / 19 / 27 / 35 | — |
| 101.25° | right side leaning back | **in-between OWED** | 85 / 101 / 117 / 133 / 149 | right side ↔ right-back diagonal |
| 112.5° | right-back diagonal | diagonal OWED | 43 / 51 / 59 / 67 / 75 | right side ↔ back-right corner |
| 123.75° | back-right corner leaning right | **in-between OWED** | 86 / 102 / 118 / 134 / 150 | right-back diagonal ↔ back-right corner |
| 135° | back-right corner | existing HELD | 4 / 12 / 20 / 28 / 36 | — |
| 146.25° | back-right corner leaning back | **in-between OWED** | 87 / 103 / 119 / 135 / 151 | back-right corner ↔ back |
| 157.5° | back-right diagonal | diagonal OWED | 44 / 52 / 60 / 68 / 76 | back-right corner ↔ back |
| 168.75° | back leaning right | **in-between OWED** | 88 / 104 / 120 / 136 / 152 | back-right diagonal ↔ back |
| 180° | back | existing HELD | 5 / 13 / 21 / 29 / 37 | — |
| 191.25° | back leaning left | **in-between OWED** | 89 / 105 / 121 / 137 / 153 | back ↔ back-left diagonal |
| 202.5° | back-left diagonal | diagonal OWED | 45 / 53 / 61 / 69 / 77 | back ↔ back-left corner |
| 213.75° | back-left corner leaning back | **in-between OWED** | 90 / 106 / 122 / 138 / 154 | back-left diagonal ↔ back-left corner |
| 225° | back-left corner | existing HELD | 6 / 14 / 22 / 30 / 38 | — |
| 236.25° | back-left corner leaning left | **in-between OWED** | 91 / 107 / 123 / 139 / 155 | back-left corner ↔ left-back diagonal |
| 247.5° | left-back diagonal | diagonal OWED | 46 / 54 / 62 / 70 / 78 | back-left corner ↔ left side |
| 258.75° | left side leaning back | **in-between OWED** | 92 / 108 / 124 / 140 / 156 | left-back diagonal ↔ left side |
| 270° | left side | existing HELD | 7 / 15 / 23 / 31 / 39 | — |
| 281.25° | left side leaning front | **in-between OWED** | 93 / 109 / 125 / 141 / 157 | left side ↔ left-front diagonal |
| 292.5° | left-front diagonal | diagonal OWED | 47 / 55 / 63 / 71 / 79 | left side ↔ front-left corner |
| 303.75° | front-left corner leaning left | **in-between OWED** | 94 / 110 / 126 / 142 / 158 | left-front diagonal ↔ front-left corner |
| 315° | front-left corner | existing HELD | 8 / 16 / 24 / 32 / 40 | — |
| 326.25° | front-left corner leaning front | **in-between OWED** | 95 / 111 / 127 / 143 / 159 | front-left corner ↔ front-left diagonal |
| 337.5° | front-left diagonal | diagonal OWED | 48 / 56 / 64 / 72 / 80 | front-left corner ↔ front |
| 348.75° | front leaning left | **in-between OWED** | 96 / 112 / 128 / 144 / 160 | front-left diagonal ↔ front |

Slot id format: `<character-slug>/cell<NNN>-<pitch>-<yaw-slug>`, e.g.
`velvet/cell113-level-front-leaning-right`,
`jerome/cell160-bottom-up-front-leaning-left`. Characters (8): Velvet,
AfroBeatz, Cape Jones, BROTHERMAN, Pantera-2D, Jerome, Roxie, Sable.
Pantera rows are 2D-route only (fun swap/reference); 3D Pantera stays show
default, Episode 1 fight stays 3D, 2D cells never presented as the 3D
version (2D is 2D, 3D is 3D).

## Locks every new cell must obey

The standard is the cleaner-sheet quality of Velvet / Cape Jones /
BROTHERMAN. Every diagonal and in-between cell, every character:

1. **Same likeness** — same face, proportions, character. A cell that looks
   like a cousin is a FAIL, not a cell.
2. **Same outfit cut** — default outfit exactly as on the base 40 (cut,
   straps, rings, ties, footwear, cape/bandana/chain where worn). No drift.
3. **Same hair placement** — part, bangs over eyes where that is the design,
   length, volume, turned with the head, never re-invented per cell.
4. **Same art style** — same line weight, flat color/shadow language,
   cleaner-sheet finish. No photoreal drift, no style change mid-chart.
5. **True angle** — the drawing actually sits at its stated degrees between
   its neighbours (diagonal: halfway between the existing pair; in-between:
   halfway between the 80-grid pair). Not a copy of either neighbour, not a
   flat 2.5D cheat. Judged side-by-side against both named neighbours; the
   slot JSON names dial neighbours (±11.25°) and reference neighbours for
   every slot.
6. **Canonical scale and pivot** — same figure height/scale and
   pivot/registration as the base 40, so dialing through all 32 directions
   never pops, shrinks or slides.
7. **Clean alpha, border 0** — transparent background, clean cut edge, zero
   fringe/halo; **no square crops, no triangle crops, no band-slice pieces,
   no invisible clip window** (standing bans).

## What each finished cell delivers (per-cell deliverables)

A cell is not done when a picture exists. Each finished cell ships:

1. **Clean-alpha FLA pieces** — the character as separated sandwich layers
   (back hair/cape, far arm, torso/outfit, head, near arm, front hair, etc.
   as the character's design requires), clean alpha, border 0.
2. **Grease Pencil (GP) overlay** — the Blender GP cleanup/rig overlay for
   that angle, registered to the same pivot, so the angle can be posed,
   inbetweened and corrected in the 2D route.
3. **Pivot / z / offset registry entry** — pivot point, z-order of every
   layer, and offset vs the base-40 registration, recorded in the registry
   (machine-readable, per slot id), so the rig assembles the cell with no
   hand-nudging.
4. **Swap banks frame-aligned per angle** — mouth, eye, hand, arm-pose and
   outfit swap pieces drawn/registered for that angle at the same pivot and
   scale, scrolling inside the cell without re-registration. Arm banks are
   parented in the sandwich slots (front-of-torso / behind-torso) so arms
   move independently of the body angle.

## Generation order: pilot first, approved bases first

Ready-before-credits applies: nothing is generated until the reference pack
for that row is assembled and shown. A diagonal row must pass before the
in-between row that references it (in-between cells are judged against the
80-grid neighbours, so those neighbours must exist and have passed first).

1. **Pilot: Velvet, level row, diagonal first** (cells 57–64, 8 cells),
   references attached per cell: approved Velvet sheet/rig + both existing
   neighbouring level cells. Lay out interleaved with the existing level row
   and **eye-check the turn as a strip**.
2. **Then Velvet level in-between** (cells 113–128, 16 cells), references:
   sheet/rig + both 80-grid neighbours per cell. Eye-check the full 32-step
   level strip (11.25° steps, no pop, no likeness drift around the circle).
3. **Owner eye-check on the pilot.** If likeness/outfit/hair/style/angle
   fails, fix the method on the pilot — never batch a failing method across
   960 slots.
4. **Then Velvet's remaining rows**, then character by character, one pitch
   row at a time (diagonal row, then its in-between row), eye-check per row.
   Order: **Velvet → AfroBeatz → Cape Jones → BROTHERMAN → Pantera-2D**
   (approved/verified bases first), **then Jerome** (chart approved, sheet/
   rig pending — see boundary below), **Roxie and Sable last** (below).
   Known base defects are fixed in the reference first so they are not copied
   (e.g. BROTHERMAN bandana missing in some level source cells).
5. Per-cell reference rule, always: base sheet for that character + both
   reference neighbours at the same pitch. Never generated from a text prompt
   alone, never chained from another new cell around the circle (no drift).

## Sequencing and bank separation

- **Jerome boundary (Dec 21, 2026 23:06 CST):** the Jerome **40-cell chart
  is APPROVED** ("Yeah I approve that") and is his reference base for
  diagonal/in-between rows. **NOT approved by that verdict:** concept sheet
  v3, rig v3, the grill-visibility defect/fix, and voice v3 — each still
  needs its own verdict. If a later grill fix changes source cells, rows made
  from pre-fix cells get re-checked against the fixed base before they count.
- **Roxie / Sable:** diagonal **and** in-between **default** rows are blocked
  until their default-outfit base 40 passes eye-check (today: 1/40 default
  each, 39 owed; their existing 40/40 is the spy-catsuit swap). New rows made
  from an unpassed base would multiply the failure by 120. Once default 40
  passes, their rows follow the same pilot-row rule. (Their existing-40 slots
  are HELD as chart slots in the JSON; HELD means the slot is held, not that
  the default base has passed — the dependency is stated on every slot.)
- **Catsuit and every other outfit = separate banks.** This spec covers the
  default bank only (slot field `bank: "default"`). A catsuit 160 set, or
  any outfit-swap set, is its own bank with its own slots, built from that
  outfit's own passed base — never mixed into default counts, never a
  stand-in for default.
- **Approval states carry honestly:** rows for characters whose 40-pack
  verdict is still pending inherit that pending state. Generated/landed is
  not approved; each character's 160 set gets its own owner verdict.

## Mirror / bake policy

Default: **bake every cell as its own drawing.** Mirroring a right-side cell
to fake its left twin is allowed only as a draft candidate, and only when:
the design is symmetric at that angle (hair part/placement, outfit
ties/straps/rings, cape drape, bandana knot, chain, grill, any one-sided
detail must read correctly mirrored — otherwise banned for that
character/row); **hand anatomy re-checks after any mirror** (thumbs on the
correct side, left/right hands keep identity, fingers not backwards — wrong
thumbs = FAIL); text/logos/asymmetric patterns do not read reversed; and the
mirrored candidate still passes the full gate and is recorded as mirrored in
its slot record. When in doubt, bake. 960 baked cells is the honest count.

## Gate (a slot leaves OWED only when all pass)

1. Likeness matches the base sheet (face, proportions, identity).
2. Outfit cut matches default exactly; hair placement matches base.
3. Art style matches the cleaner sheet (line, color, shadow, finish).
4. True stated angle, checked side-by-side against both reference neighbours;
   the interleaved strip turns smoothly at 11.25° steps with no pop.
5. Canonical scale/pivot — no size or position jump vs neighbouring cells;
   pivot/z/offset registry entry present and correct.
6. Clean alpha border 0; no square/triangle crops, no band slices, no clip
   window, no halo/fringe.
7. Hand anatomy correct (thumb side, hand identity) — mandatory re-check on
   any mirrored cell.
8. Swap banks (mouth/eye/hand/arm/outfit) frame-aligned at that angle, or
   explicitly recorded as still owed for that cell — never silently absent.
9. Eye-checked zoomed by the agent before showing; defects named plainly,
   failed cells stay OWED and are never shown as progress.

## Cost honesty

Drawings multiply, and this spec does not pretend otherwise: **960 owed body
cells** in the default bank alone, and each finished cell also carries FLA
layers, a GP overlay, a registry entry and per-angle swap banks — so the
real piece count is several times 960, before any outfit bank. That is the
price of 11.25° resolution, and it is why the build order matters:

- **Build the views/poses episodes actually use first** (level row and the
  angles scenes call for), pilot-gated, and **promote recurring views** into
  the permanent bank as episodes prove them.
- The full 160 is the ceiling the system is designed to, not a gate that
  blocks finishing an episode: finish-first still rules — an episode ships
  on the angles it needs while the bank fills in behind it, piece by approved
  piece (snowball), never removing a working piece before its better
  replacement is in hand.
- Ready-before-credits: no generation spend until references, prompts,
  sheets and the row plan are assembled and shown; free top-level routes
  first.

## Files in this pack

- `DIAGONAL-160-SPEC-DEC21.md` — this spec.
- `diagonal160-slots.json` — all **1280 slots** (8 characters x 160): slot
  id, character, cell 1–160, layer (existing/diagonal/in-between), pitch
  row/degrees, yaw degrees, layman name, plain meaning, dial neighbours
  (±11.25°), reference neighbours, status (**HELD** existing 40/character,
  **OWED** diagonal 40 + in-between 80 per character), art, and the base
  dependency for that character.
- `proof/diagonal160-proof.jpg` — labeled diagram: 5 pitch rows x 32 yaw
  directions with degrees, layman names, cell numbers and HELD/OWED status,
  plus the 40/80/160 step-resolution comparison (45° / 22.5° / 11.25° jumps).
  Diagram only — no generated character art, no faked cells. Eye-checked
  readable.
- `build_diagonal160.py` — rebuilds the JSON + diagram deterministically and
  asserts every count (1280 total; 160/character; 320 HELD; 960 OWED =
  320 diagonal + 640 in-between; 120 owed/character).

## Counts recap

| | Per character | 8 characters |
|---|---|---|
| Existing cells (HELD) | 40 | 320 |
| Diagonal cells (OWED) | 40 | 320 |
| In-between cells (OWED) | 80 | 640 |
| **Total** | **160** | **1280** |
| Owed new | 120 | 960 |
