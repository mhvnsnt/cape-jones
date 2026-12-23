# Palette Lock — Cape Jones current attire (Dec 22, owner standard)

Future generations are palette-locked to the values below unless the owner
says otherwise per character / outfit / colorway. Repo palettes for other
outfits are exceptions ONLY on owner instruction — never silently swapped in.

## Measured palette (Cape, current attire)
- Cowl/hood + chest emblem flat purple: canonical master mode **(90,39,114)**;
  p+75 anchors y0 **(107,33,122)**, y45 **~(88,29,88)**. Generated cells use
  anchor-interpolated target by angle, dominant mode within **±12/channel**
  (gate `palette-lock-cowl`).
- Skin tan: mean ~(233,170,130); lip standard separate (STANDARDS §12,
  never pinker/paler than v2).
- White suit: ~(250,250,251). Black cape: mean ~(20,18,22).
- Eyes: all-white, NO pupils (expressions excepted as labeled).

## Generation rules
1. Prompt carries explicit RGB/hex palette + anchor references.
2. Reject on cowl mode delta >12/channel vs declared target — regenerate
   or measured correction on the master-layer cell (documented script),
   never proof edits, never ship drift.
3. **Magenta-key alpha-eat:** purple contains magenta, so magenta keying
   eats cowl alpha (interior ~165–177 vs anchor 255) and the cowl reads
   dark plum over dark backgrounds. Restore interior alpha to 255 on
   cowl/emblem components; gate `cowl-alpha-interior` FAILs ≥5000
   semi-transparent purple px.
4. Drift originals archived `assets/superseded-do-not-use/`, never reused.

## Evidence Dec 22
p+75 fills y11.25/y22.5/y33.75: before mode ~(67–70,27–30,67–70) at alpha
~170 → after (102,32,113)/(98,31,105)/(93,30,97) alpha 255, on anchor
interpolation. Palette-locked regeneration tried first, rejected
(mode (72,11,132), white bg). Script:
`proof/drawn-p75/palette_correct.py`, numbers
`proof/drawn-p75/palette-correction.json`.

— Muse Cape
