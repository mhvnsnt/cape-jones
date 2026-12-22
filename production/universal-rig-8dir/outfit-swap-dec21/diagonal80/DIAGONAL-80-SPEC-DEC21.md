# Diagonal 80-cell expansion spec — Cape Jones cast (owner Dec 21, 2026 23:06 CST)

Owner asked: diagonal directions (down-left / down-right / up-left / up-right)
all around the full 360 for all characters — 20 or 40 more — can you do that?
**Yes. This spec is the plan. No character art was generated for it and no cell
is faked: every new slot below is OWED until it is made and eye-checked.**

## Jerome approval record (same message, Dec 21, 2026 23:06 CST)

- **Jerome 40-cell chart: APPROVED.** Owner words: "Yeah I approve that."
- This supersedes the earlier "Jerome not approved" line **for the 40-cell
  chart only** (see inventory lane, written before this verdict).
- **Boundary — NOT approved by this verdict:** concept sheet v3, rig v3, the
  grill-visibility defect/fix in source cells, and voice v3. Each still needs
  its own verdict. The approved chart is Jerome's reference base for diagonal
  rows; if a later grill fix changes source cells, diagonal rows made from the
  pre-fix cells get re-checked against the fixed base before they count.

## The math, plain

Current chart per character (existing spherical labels, Dec 20):

- **8 yaw directions** around the circle (front, front-right corner, right
  side, back-right corner, back, back-left corner, left side, front-left
  corner — every 45 degrees)
- **x 5 pitch rows** (top-down +60, high +30, level 0, low -30, bottom-up -60)
- **= 40 cells per character** (cells 1-40, numbers unchanged forever)

Diagonal expansion (what the owner asked for):

- **8 NEW yaw directions**, each exactly halfway between two existing ones —
  22.5-degree offsets (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5)
- **x the same 5 pitch rows**
- **= 40 more cells per character** (new cells 41-80)
- **Total: 80 cells per character.** Turning now steps every 22.5 degrees
  instead of every 45, all the way around the full 360, on every pitch row.
- **8 characters x 40 new = 320 new slots. Grand total 640 slots**
  (320 existing + 320 new). Machine-readable list: `diagonal80-slots.json`.

Why 40 more and not 20: 20 more would only fill the diagonals on some pitch
rows or some sides, leaving holes in the turn. The full halfway set is 40 and
it is the clean number — every existing gap gets exactly one diagonal cell.

### The denser alternative (stated so it is never confused with this one)

If halfway **pitch** rows were added too (rows at +45, +15, -15, -45 between
the current five), the grid would be **16 yaw x 9 pitch = 144 cells per
character** — that is +104 over today's 40, or +64 over this 80 grid.
**Recommendation: do the yaw-diagonal 80 first.** Turning smoothness is what
the diagonal ask is about; pitch already steps in 30-degree rows. The 144
grid stays available later as its own decision, never silently merged into
this one.

### Owner words mapped to slot names

Down/up in the owner's words is the pitch row; left/right is the yaw. So:
low + front-left diagonal = the down-left feel, low + front-right diagonal =
down-right, high + front-left diagonal = up-left, high + front-right
diagonal = up-right — and the same diagonal fill-in continues around the
sides and the back on every row, so no direction anywhere on the 360 is
skipped.

## New yaw directions: layman names

Naming follows the existing 40 layman names exactly (pitch word first, then
direction; existing source: `cape-spherical-labels-dec20/` spherical labels).
"Corner" already means the 45-degree turns, so the halfway turns are
"diagonal". First word = the side the character is mostly facing, so the name
itself tells you where in the turn you are:

| Yaw | New layman direction | Plain meaning | Sits between (existing) |
|---|---|---|---|
| 22.5 | front-right diagonal | mostly front, turned a little to his/her right | front (0) and front-right corner (45) |
| 67.5 | right-front diagonal | mostly right side, turned a little toward front | front-right corner (45) and right side (90) |
| 112.5 | right-back diagonal | mostly right side, turned a little toward back | right side (90) and back-right corner (135) |
| 157.5 | back-right diagonal | mostly back, turned a little to his/her right | back-right corner (135) and back (180) |
| 202.5 | back-left diagonal | mostly back, turned a little to his/her left | back (180) and back-left corner (225) |
| 247.5 | left-back diagonal | mostly left side, turned a little toward back | back-left corner (225) and left side (270) |
| 292.5 | left-front diagonal | mostly left side, turned a little toward front | left side (270) and front-left corner (315) |
| 337.5 | front-left diagonal | mostly front, turned a little to his/her left | front-left corner (315) and front (0/360) |

Full cell name = pitch word + direction, same as today. Examples:
"level front-left diagonal", "low front-right diagonal",
"top-down back-left diagonal", "bottom-up right-front diagonal".

## Cell numbering and slot ids

- Existing cells keep **1-40** (top-down 1-8, high 9-16, level 17-24,
  low 25-32, bottom-up 33-40). Nothing renumbers; every existing file,
  registry and label stays valid.
- New diagonal cells are **41-80**, same row order: top-down diagonals 41-48,
  high 49-56, level 57-64, low 65-72, bottom-up 73-80. Within a row, yaw
  ascending 22.5 -> 337.5.
- Slot id format: `<character-slug>/cell<NN>-<pitch>-<yaw>`, e.g.
  `velvet/cell57-level-front-right-diagonal`,
  `roxie/cell72-low-front-left-diagonal`,
  `jerome/cell80-bottom-up-front-left-diagonal`.
- Characters (8): Cape Jones, BROTHERMAN, Velvet, Roxie, Sable, AfroBeatz,
  Jerome, Pantera-2D. Pantera diagonal rows are 2D-route only (fun
  swap/reference); 3D Pantera stays show default, Episode 1 fight stays 3D,
  and 2D diagonal cells are never presented as the 3D version (2D is 2D,
  3D is 3D).
- The master dial order interleaves old and new (front, front-right diagonal,
  front-right corner, right-front diagonal, right side, ...) so turning steps
  22.5 degrees at a time; cell numbers are storage ids, dial order is by yaw.

## Locks every diagonal cell must obey (same as the cleaner sheets)

The standard is the cleaner-sheet quality of Velvet / Cape Jones /
BROTHERMAN. Every diagonal cell, every character:

1. **Same likeness** — same face, same proportions, same character. A
   diagonal cell that looks like a cousin is a FAIL, not a cell.
2. **Same outfit cut** — the character's default outfit exactly as on the
   approved/base 40 (cut, straps, rings, ties, footwear, cape/bandana/chain
   where the character wears them). No outfit drift, no swapped outfit.
3. **Same hair placement** — hair sits where it sits on the base sheet
   (part, bangs over eyes where that is the design, length, volume), turned
   with the head, never re-invented per cell.
4. **Same art style** — same line weight, same flat color/shadow language,
   same cleaner-sheet finish. No photoreal drift, no style upgrade/downgrade
   mid-chart.
5. **True diagonal angle** — the drawing must actually sit halfway between
   its two neighbouring existing cells: not a copy of the front, not a copy
   of the corner, not a flat 2.5D cheat. Judged side-by-side against both
   neighbours (the slot JSON names both neighbours for every slot).
6. **Canonical scale and pivot** — same figure height/scale and same
   pivot/registration as the base 40, so dialing old -> diagonal -> old does
   not pop, shrink or slide.
7. **Clean alpha, border 0** — transparent background, clean cut edge, zero
   border fringe/halo; **no square crops, no triangle crops, no band-slice
   pieces, no invisible clip window** (standing bans).

## Generation order: reference-attached, pilot first

Ready-before-credits applies: nothing is generated until the reference pack
for that row is assembled and shown. Order of work:

1. **Pilot: one character, one pitch row.** Velvet, level row, cells 57-64
   (8 diagonal cells). Velvet is the pilot because her default 40/40 is
   verified and she is a cleaner-sheet standard. References attached for
   every pilot cell: the approved Velvet sheet/rig **plus the two existing
   neighbouring level cells** the diagonal sits between. Generate the row,
   lay it out interleaved with the existing level row (17, 57, 18, 58, ...),
   and **eye-check the turn as a strip** before anything else is made.
2. **Owner eye-check on the pilot row.** If likeness/outfit/hair/style/angle
   fails, fix the method on the pilot — never batch a failing method across
   320 slots.
3. **Then Velvet's remaining 4 rows** (32 cells), same reference rule per row.
4. **Then character by character**, one pitch row at a time, eye-check per
   row: Cape Jones, BROTHERMAN, AfroBeatz, Jerome, Pantera-2D (order can
   swap; the one-row-at-a-time gate cannot). Known base defects are fixed in
   the reference first so they are not copied (e.g. BROTHERMAN bandana
   missing in some level source cells; Jerome grill visibility if/when that
   fix is ordered).
5. **Roxie and Sable last, and only after their default base passes** (see
   sequencing below).

Per-cell reference rule, always: approved/base sheet for that character +
both neighbouring existing cells at the same pitch. A diagonal cell is never
generated from a text prompt alone and never from another diagonal cell
(no chain drift around the circle).

## Mirror / bake policy for left diagonals

Default: **bake every diagonal cell as its own drawing.** Mirroring a right
diagonal to fake the left one is allowed only as a draft candidate, and only
when all of these hold:

- The character's design is symmetric at that angle: hair part/placement,
  outfit ties/straps/rings, cape drape, bandana knot, chain, grill, any
  one-sided detail must read correctly mirrored — if any one-sided detail
  exists, mirroring is banned for that character/row, bake it.
- **Hand anatomy re-check after any mirror:** thumbs must end up on the
  correct side of each hand, left/right hands must not swap identity, and
  fingers must not read backwards. A mirrored cell with wrong thumbs is a
  FAIL even if everything else matches.
- Text, logos, numbers or asymmetric patterns must not read reversed.
- A mirrored candidate still passes the full gate below and is recorded as
  mirrored in its slot record; it is never auto-approved by symmetry math.

When in doubt, bake. 320 baked cells is the honest count; mirroring is a
shortcut that has to earn its place per character.

## Gate (a slot leaves OWED only when all pass)

1. Likeness matches the base sheet (face, proportions, character identity).
2. Outfit cut matches default exactly; hair placement matches base.
3. Art style matches the cleaner sheet (line, color, shadow, finish).
4. True halfway angle, checked side-by-side against both named neighbours;
   the interleaved strip turns smoothly with no pop.
5. Canonical scale/pivot — no size or position jump vs neighbouring cells.
6. Clean alpha border 0; no square/triangle crops, no band slices, no clip
   window, no halo/fringe.
7. Hand anatomy correct (thumb side, hand identity) — mandatory re-check on
   any mirrored cell.
8. Eye-checked zoomed by the agent before showing; defects named plainly,
   failed cells stay OWED and are never shown as progress.

## Sequencing and bank separation

- **Roxie / Sable:** their diagonal **default** rows are blocked until their
  default-outfit base 40 passes eye-check (today: 1/40 default each, 39 owed;
  their existing 40/40 is the spy-catsuit swap). Diagonal cells made from a
  base that has not passed would multiply the failure by 40. Once default 40
  passes, their diagonal default 40 follows the same pilot-row rule.
- **Catsuit and every other outfit = separate banks.** This spec covers the
  default bank only (slot field `bank: "default"`). A catsuit diagonal set,
  or any outfit-swap diagonal set, is its own bank with its own slots,
  generated from that outfit's own passed 40 — never mixed into default
  counts and never used as a stand-in for default.
- **Approval states carry honestly:** diagonal rows for characters whose
  40-pack verdict is still pending (all except Jerome's chart, approved
  Dec 21 23:06 CST) inherit that pending state. Landed/generated is not
  approved; each character's 80 set gets its own owner verdict.
- Swap banks (mouth/eye/hand/outfit) scroll inside diagonal cells at the same
  pivot/scale once built; they are not part of this spec's 320 count.

## Files in this pack

- `DIAGONAL-80-SPEC-DEC21.md` — this spec.
- `diagonal80-slots.json` — all 320 new slots (8 characters x 40): slot id,
  character, cell 41-80, pitch row/degrees, yaw degrees, layman name, plain
  meaning, both existing neighbours, status **OWED**, art `null`, and the
  base dependency for that character.
- `proof/diagonal80-proof.jpg` — labeled diagram: existing 40 (blue) with
  the new diagonal 40 (orange, OWED) interleaved, names and degrees readable.
  Diagram only — no generated character art, no faked cells.
- `build_diagonal80.py` — rebuilds the JSON + diagram from the naming tables
  above (deterministic; re-run to verify counts).

## Counts recap

| | Per character | 8 characters |
|---|---|---|
| Existing cells (have) | 40 | 320 |
| New diagonal cells (OWED) | 40 | 320 |
| **Total** | **80** | **640** |
| Denser pitch+halfway alternative (not now) | 144 | 1152 |
