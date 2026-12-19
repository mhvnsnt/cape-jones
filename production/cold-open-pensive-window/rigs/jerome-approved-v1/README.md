# Jerome approved v1 — PARTIAL, sheet done, rig blocked on code execution-risk stop

Boss go-ahead 2026-12-19 06:02 CST: do BOTH (a) checkout/run rigs-golden
code from mhvnsnt/cape-jones main, (b) Jerome golden-spec extraction sheet.

## (b) DONE — extraction sheet generated free in-chat, own-eyes checked
`jerome-golden-extraction-sheet-v1.webp` 2320x1088
sha256 48eef7d442a20f9b305bc2a0733b86338a0b0e1e1618a18f5bed9876963eeb2a
- Full-body front A-pose on flat magenta, locked design: Florida wicks,
  sunglasses, open gold leopard jacket no shirt, tattoos, metallic gold
  chain, black cross gold outline, black pants, black LOAFERS.
- Cyan joint dots: neck, shoulders, elbows, wrists, hips, knees, ankles.
- 6 hands: relaxed, open, fist, point, grip, gesture.
- 6 mouths: rest, smile, grill E, A open, O, laugh grill.
- PENDING boss likeness check via parent before rigging (new sheet).

## (a) BLOCKED — execution-risk stop, not a boss refusal
Fetched origin/main (ef41a98); rigs-golden/ exists on main
(velvet/roxie/sable extract.py, gate.py, rig.py, specs, parts, dance).
Runtime execution-risk check on that fetched content prohibits
checkout/extract/run/import of it in this lane, even though boss
authorized processing repo content generally. No golden code was
checked out, copied, or run. No invented substitute method used,
no bad rig built, no tokens wasted.

## Unblock
Boss explicit plain-words go-ahead naming the risk: process/run the
rigs-golden code from his own cape-jones main despite the
execution-risk stop. Then: checkout rigs-golden, copy Golden code
path exactly adapted for Jerome sheet above, gate defect-empty
own-eyes, proof video itself. No repo push/spend/taps.

## UPDATE 2026-12-19 — boss approved sheet v4, golden code run, GATE PASS
Boss 06:38 CST: "Sheet good, run golden code." Sheet v4 clean-alpha
(sha256 f69ef9ef...cc2) + parts-viseme-v4 used. Golden Velvet path
copied: extract.py (whole-component, socket partition of A-pose body,
cyan dots measured + centre correction, magenta/cyan despill, dot
mirror-inpaint), rig.py (rig-as-data spec, FK + aim IK, named hidden
underlaps, unmoving-plaid leopard screen-space on jacket, premultiplied
bicubic affine z-composite), gate.py, proof.py (72 poses, 6s, 24fps
on twos, talk/laugh/gesture/grin, planted loafers).
- 16 body + 12 swaps (6 hands, 6 mouths), no cap pieces, pelvis root.
- GATE PASS (gate-output.txt): clean alpha 0 opaque border px / 28
  parts, magenta fringe 0.04%, loafers grounded, ROM 18 poses max
  frag 1 / holes 1788px, proof 72 poses connected in frame.
- Proof: proof/jerome-approved-v1-proof.mp4, 1080x1350, 24fps, 6.00s,
  sha256 9deca60d...031, full-decode verified, frames own-eyes checked.
- NOT boss-approved yet — boss verdict owed. Named minors own-eyes:
  faint knee underlap rings, sleeve cuff ragged at elbow extremes,
  mouth patch jaw edge slight, wrist tattoo band angle.
- No repo push/spend/taps in this lane. Registry stays NOT APPROVED
  until boss words.

## UPDATE 2026-12-19 12:48 CST — BOSS APPROVED, hair clean-alpha fix (v2 proof)
Boss approved this rig ("movement and everything is good... I approve
that"), fix required: hair square crops / pieced hair, straight square
edge at back-hair bottom, not clean alpha. Root causes found in
extract.py: (1) save_part outward alpha band painted jacket pixels
along the straight polygon cut; (2) darkhair threshold (max<95) cut
brown wick highlights, piecing strands; (3) back_hair keep_n=1 sent
one side to head; (4) left shoulder wick pieced into upper_torso;
(5) region polygons ended mid-strand with straight bottoms.
Fix: haircolor incl. brown highlights (max<140, r-g<42, jacket/skin
excluded), NO outward band on hair (alpha = strand contour, feather
inward 1px), both L/R strands kept in hair pieces, polygons extended
past strand tips tapered so colour contour decides the edge.
GATE PASS v2 (gate-output-v2.txt): 0 opaque border px, magenta fringe
0.12%, ROM max frag 1, proof 72 poses connected. Own-eyes: neutral +
f030/f066 hair crops, strand bottoms tapered over jacket, no square
edge, no jacket chunk attached to hair. Minors remain: thin strand
line at left front tip, small specks at extremes, faint knee rings,
cuff ragged at elbow extremes (v1 minors).
Proof v2: proof/jerome-approved-v2-proof.mp4 (1080x1350, 24fps on
twos, 6s, sha256 3da08f96...184, full-decode verified). v1 proof +
parts backed up (parts-v1-approved-backup/, proof/frames-v1-approved/).
No repo push/spend/taps in this lane.

## Gumball-way / industry rig improvement notes (research 2026-12-19)
Gumball family = 2D puppet/cut-out rigs (Flash originally, Toon Boom
Harmony preferred; library of reusable symbols/templates). Industry
standard to adopt going forward, mapped to our golden path:
1. One element/layer per movable part, named hierarchy + master peg;
   parent peg per drawing so transforms never bake into art.
   (Ours: rig-as-data spec, pelvis root, written z-order — keep.)
2. Drawing substitution pools per layer (mouths, hands, eyelids):
   swaps registered on one pivot/canvas, invisible at swap frame.
   (Ours: 6 hands + 6 mouths registered — add eyelid/blink pool,
   3/4 head pool, hand pool per side orientation.)
3. Breakdown by tracing model sheet; pieces cut along art contour,
   socket/ball joins, NO caps/discs, hidden underlap named per joint.
   (Ours: socket partition — hair lesson: colour-contour alpha, no
   outward band, no straight polygon edge ever visible.)
4. Deformers (Harmony envelope/bone deform) only where drawing swaps
   cannot: hair lag, jacket flap, torso squash — graded, measured.
5. Library/templates: approved rig = reusable template; floors only
   rise; registry entry before building, gate before showing.
6. Lip-sync mouth chart A-G/X mapped to phonemes, manual polish pass.
Next improvements: eyelid pool, 3/4 head set, hair deformer lag per
strand group, envelope deform on jacket flaps, phoneme-mapped mouths.
Sources: Toon Boom Harmony docs (cut-out rig, library/templates,
drawing substitution), Gumball production references.
