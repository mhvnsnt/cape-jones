# Flow/Gemini v2 sheets eye-gated, sliced — Dec 21 17:04 CST

Status: **NOT APPROVED pending owner verdict. EYE GATE FAIL, canonical 40
GATE FAIL. Reference only, never rig base. Roxie/Sable default approved
still 1/40 each; Velvet only dancer with default 40/40.**

Owner Dec21 16:47 CST: v1 too photorealistic, outfits wrong, stick closer
to likeness, do it the way the approved sheets for the other characters
were done but through this so outfits do not change / generation does not
block. Also Google Gemini (most recent model) might do it.

## Downloaded v2 (browser_downloads 16:40-16:53 CST, all 1344x756, not 2K)
- `sheets-v2/roxie-v2a-10fig.jpg` 10 figures, cartoon-ish
- `sheets-v2/sable-v2a-15fig.jpg` 15 figures, small, floor grid
- `sheets-v2/sable-v2b-10fig.jpg` 10 figures, larger, floor grid
- `sheets-v2/roxie-v2b-15fig-panels.jpg` 15 figures, baked panel borders
- `sheets-v2/roxie-v2c-15fig-chibi.webp` 15 figures, chibi proportions
Hashes/bytes in `gate-flow-v2.json`. Sliced reference cells `cells-v2/`
(Roxie 40, Sable 25), canonical 1100x1500 height 1400 baseline 1460,
alpha gate recorded per cell (panels/chibi sheets partly fail alpha).
Proof: `proof/flow-v2-eye-gate-fail-proof.jpg` (approved fronts on top).

## Eye gate FAIL reasons (vs approved fronts, eye-checked)
1. Roxie eyes visible in every front figure on all 3 sheets. Approved:
   blunt bangs completely cover eyes, eyes never shown.
2. Roxie outfit wrong: tiger halter/crop top + shorts/skirt, no side-tie
   bikini bottom, gold pendant missing/inconsistent. Approved: orange
   tiger two-piece, side ties, gold pendant, pink platform heels.
3. Roxie style/proportions drift: v2c chibi big-head; others semi-real
   cartoon, not approved retro TV-cartoon likeness.
4. Sable outfit/hair wrong both sheets: snow-leopard top + longer shorts
   with garter straps, short bob, lighter skin. Approved: long brown
   waves, exact thin black straps, silver rings, crossed midriff straps,
   boy-short bottom with ring details, pink platform heels.
5. Angles not spec: 15-fig yaw side-to-side front hemisphere only, no
   3q-back/back pitch-row sequence; pitch mild high/level/low, not
   +60/+30/0/-30/-60; 10-fig sheets 2 rows, not 5-figure pitch rows.
6. Baked panel borders (Roxie v2b), floor grid lines (Sable).
7. 1344x756 originals, small source figures, multi-x upscale; not FLA
   source resolution, not 2K.

Likeness drift pattern says approved-front reference was not actually
attached/used as identity lock in these generations (text description
only behavior). That is the fix, not more text.

## FLA
**Blocked by eye gate fail.** No FLA pieces from v2 sheets; wrong
likeness/outfit must not enter the rig. Catsuit swap-only unchanged,
nothing faked/mirrored into default attire.

## Next (parent/main browser route, exact)
Regenerate Flow Nano Banana 3 and/or Gemini latest image model with
approved front + Velvet 40 chart **actually attached as reference images**
(identity/style first), one 5-figure pitch row per generation
(front, 3q-front-right, side-right, 3q-back-right, back), 5 rows/char
(+60/+30/0/-30/-60), identity/style locks in `flow-prompts-v2.json`,
no text/panels/floor, 2K download, eye-check first row vs approved front
before batching the rest. Plain request; if a service blocks, record the
exact message and stop that row, no rewording around a block. On
gate-pass rows: slice canonical 40 + baked left-yaw mirrors, clean-alpha
gate, FLA capsule extraction, land, registry.
