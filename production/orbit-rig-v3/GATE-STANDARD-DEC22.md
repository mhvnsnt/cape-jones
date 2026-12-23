# QUALITY GATE STANDARD — Cape Jones rig (owner Dec 22, PERMANENT)

Owner: "primarily make a gate and a standard to keep that malfunction from
happening and have bullshit from happening." Quality was rotting because
laws lived in docs, lanes re-derived instead of reading masters, parallel
lanes overwrote same files, proofs became inputs, and owner was the QA gate.

## THE LAW
**Every agent runs `gate.py` before shipping ANY proof/piece/sheet.**
`python3 production/orbit-rig-v3/gate.py <file...> [--lane NAME]`
Exit 0 PASS = ship. Exit 1 FAIL = BLOCKED, do not show owner, fix first.
No exceptions. Gate report (PASS/FAIL per check) goes in the handoff.

## Checks enforced
1. Frozen hashed masters only (master-manifest.json sha256 verify; drift = FAIL)
2. Proofs never inputs (declared sources in `<file>.gate.json`; proof/verdict/hires source = FAIL)
3. One resample max, no NEAREST presentation, PNG only (JPEG/GIF = FAIL)
4. Placement diff vs manifest (recorded centre/bbox, e.g. sleepy 44x18 @239,154; drift = FAIL)
5. Sharpness floor sheets lap>=400 (approved bank-v8 eyes 517.3, targeted-14 master 550.2)
6. Pupil audit: 0 dark px in eye interiors unless pupil-labeled expression
7. Flat-fill audit: known hand-tooled flat colors (90,40,140)/(242,183,140) exact px = FAIL
8. Pink/pale lip audit vs owner-approved v2 standard (targeted-12 outer band: too-pink old-rose OR too-pale washed-to-skin >=40px = FAIL; tongue/gums interior exempt; non-targeted owner-approved colors report-only). Post-approval fix Dec 22: pre-approval logic exempted targeted pieces, so old rose passed the pink audit — inverted and verified (v2 max 13px, rose originals min 78px).
9. Clean alpha, no black halo (semi-transparent near-black edge >5% = FAIL)
10. Provenance required per bank piece (source/generated-drawn/procedural-placeholder)
11. Lane file ownership claim check (lane-claims.json; other lane's file = FAIL)
12. Palette lock (PALETTE-LOCK-DEC22.md, Cape current attire): declared cowl_target mode delta >12/channel = FAIL; semi-transparent purple interior >=5000px (magenta-key alpha-eat) = FAIL. Other outfits/colorways exception only on owner instruction.

## Tested Dec 22
- targeted-14 master + native master: GATE PASS (lap 550.2)
- Deliberately bad sample (flat fill + pupil + blur): GATE FAIL 3 checks, blocked

## Companion laws
QUALITY-FREEZE-DEC22.md (masters/one-resample), STANDARDS-DEC22.md,
EXPRESSION-MEASUREMENT-STANDARD.md, PIVOT-GRID-STANDARD.md, LAYERING-LAWS.md.
Approved masters only — never re-render proofs as sources, never downscale.

— Muse Cape
