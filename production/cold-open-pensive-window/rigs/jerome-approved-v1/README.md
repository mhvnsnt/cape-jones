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

## UPDATE 2026-12-19 13:16 CST — boss hand fix, v3 proof, HAND/WRIST GATE permanent
Boss: hands not attached perfectly to wrist, square crop giving it
away, hands flipped/upside down in movements; hands-up wrists were
perfect, every other frame hands floated away from wrists. Study
animation anatomy: palm up/down per gesture, wrist flush forearm,
never mirrored/flipped, toes-to-knees realism principle.
Root causes: (1) hand swaps carried long forearm stubs with straight
square cuts, pivot inside stub + 20px inset in transform = hand offset
from wrist joint in most poses; (2) one mirror rule for all swaps,
but relaxed/open/fist are drawn screen-left hands and
point/grip/gesture screen-right, so the latter flipped thumb/palm.
Fix (tools/fix_hands_v3.py + rig.py): swaps trimmed at anatomical
wrist, short tapered rounded wrist tongue shaped alpha (no straight
edge), pivot = wrist centre placed EXACTLY on wrist joint, finger
direction = forearm elbow->wrist direction + natural bend <=14deg
(hand continues forearm flush), per-swap drawn_side/palm table,
mirror ONLY opposite side (thumb medial, palm anatomical).
HAND/WRIST GATE (gate.py, PERMANENT FLOOR, boss 13:17): every proof
frame both hands measured - pivot error, wrist-hand gap, overlap.
Floor: gap 0px, overlap >=40 canvas px, pivot err <1. Floor only
rises, never regresses. Self-detect before showing, every rig.
GATE PASS v3 (gate-output-v3.txt): 144 hand-frames, max pivot err
0.0, max gap 0.0px, min overlap 370px; clean alpha 0 border px,
fringe 0.08%. Own-eyes wrist crops f000/f018/f030/f042/f054: hands
flush both wrists all poses, thumbs medial, point thumb down,
gesture palm-up presenting, open palm to viewer hands-up.
Minors remain: wrist skin/tattoo transition band abrupt, faint knee
rings, cuff ragged at elbow extremes.
Proof v3: proof/jerome-approved-v3-proof.mp4 (1080x1350, 24fps on
twos, 6s). v2 parts/frames backed up. No repo push/spend/taps.

## UPDATE 2026-12-19 13:25 CST — boss REJECTED v3 wrist, v4 fix, gate RAISED
Boss: wrist fat/detached, forearm+hand aligned but in-between wrist
unaligned, "meat watches of his own skin". Measured root causes:
(1) forearm parts carried plain-orange body-hand blob below tattoo
wrist, offset from centreline; (2) flat skin DISC underlap r=10 at
each wrist (discs banned); (3) hand pivots off art centreline
(fist/grip/gesture 26-33 art px); (4) wrist joint ~6px off forearm
centreline. V3 gap gate could not see any of it.
Fix (tools/fix_wrist_v4.py + rig.py): forearm end tapered 44->34px
on measured centreline, blob cut; hand tattoo stub tapered narrower
than forearm, socketed UNDER forearm (z44<45); pivots re-centred on
measured centreline; wrist PT on centreline; wrist discs REMOVED.
RAISED GATE (gate.py permanent): wrist silhouette profile every
frame - bulge vs forearm <=3px, centreline jump <=3px, wrist width
26-40px, no wrist disc in spec. V4 measured: max bulge 1.5px, max
jump 2.9px, width 31.5-37.8px, 144 hand-frames (v3 worst bulge
13.5px). GATE PASS gate-output-v4.txt. Own-eyes qa/v4-wrist-crops.png
f000/018/030/042/054: taper continuous, no meat-watch band.
Proof v4: proof/jerome-approved-v4-proof.mp4. Minors remain: plain
wrist/palm skin transition (hand art itself), knee rings, cuff
ragged at elbow extremes, elbow underlap discs still present.
No repo push/spend/taps.

## UPDATE 2026-12-19 13:37 CST — boss REJECTED v4 skin blob, v5 provenance rebuild PARTIAL
Boss: hand-coloured skin blob over wrists covering crop, obvious, kept
after dislike. Audit (tools/fix_wrist_v5.py header): v4 plain band =
body-sheet plain wrist, alpha reshaped by taper cap, laid over hand
tattoo stub; plus cyan-dot inpaint radius19 in forearm, outward alpha
band, rig.load edge recolour, hand tongue alpha shaping.
V5: NO painted/inpainted blob, NO wrist disc/underlap. Forearm exact
sheet RGB, alpha subset, dot holes cut never filled, concave socket
arc in tattoo; hand exact clean-alpha swap RGB, alpha subset, ball
arc in own tattoo stub; load() exact, no recolour. Magenta fringe
pixels cut, never recoloured. Provenance gate PASS: all 8 wrist parts
0 RGB-bad / 0 alpha-bad. Own-eyes qa/v5-wrist-crops.png: plain band
gone, tattoo-to-tattoo seam, hands flush, gap 0 all 144 hand-frames.
PARTIAL: gate FAIL overlap min 16px (floor 40, grip/fist stubs short
in source art) + silhouette width 43.5px/bulge 3.9 (floor 40/3,
gesture frames). Gate NOT lowered. Non-wrist underlap discs remain
pre-existing v1 (removing all fragmented torso frame38). Proof v5
rendered for boss verdict, NOT approved. No repo push/spend/taps.

## UPDATE 2026-12-19 14:00 CST — boss chin semicircle, v6 ALL cover-ups removed PARTIAL
Boss: weird half semicircle under chin = cover-up, stop adding
cover-ups, rig clean so cover-ups not needed. Audit: rig.py drew 14
flat blurred DISC pieces at render (head_base skin r28 = chin
semicircle over neck/chain, neck_base skin r30, waist/pelvis black,
shoulder leopard, elbow tattoo, hip/knee/ankle black). ALL removed:
SPEC underlaps={}, disc code deleted from rig.py, gate check
'NO cover-up discs/underlaps whole rig' PASS.
Rebuild (tools/fix_coverups_v6.py): joints socketed with duplicate
REAL sheet art extensions hidden under covering piece (neck up under
head/down under torso, chin region cut out of head mask so neck art
shows naturally; lower_torso full pelvis width; upper_arm into torso
+ past elbow; thigh up under pelvis; calf up under thigh; shoe up
under calf). RGB exact sheet, alpha subset, magenta cut not
recoloured, forearm/hand v5 floor untouched. Whole-rig provenance
gate PASS (non-dot RGB-bad 0, alpha-bad 0 all 14 rebuilt parts).
ROM holes 2064->389px, proof 72 poses connected, fringe 0.00%.
Own-eyes qa/v6-chin-crops.png + v6-full-montage.png f000/018/030/
042/054/066: chin semicircle GONE all poses, neck tattoo/chain
continuous, no disc at any joint.
PARTIAL, gate FAIL unchanged v5 wrist floors (overlap min 16<40,
silhouette bulge 3.9>3 gesture) - not lowered. Declared remaining
cleanup: cyan guide dots baked into approved sheet, mirror-fill
cleanup px counted in gate (permanent clean fix = dot-free sheet,
boss call); faint knee rings + orange ankle spots from that cleanup
remain minors. Proof v6: proof/jerome-approved-v6-proof.mp4
1080x1350 24fps on twos 6.00s sha256 4944e5e1...a364 decode verified.
v5 parts/frames backed up parts-v5-floor-backup/, proof/frames-v5-floor/.
No repo push/spend/taps.

## UPDATE 2026-12-19 14:27 CST — boss TWO NOSES, v6 DISAPPROVED, v7 nose cut PARTIAL
Boss: v6 (and all last versions) disapproved - nose baked into mouth
viseme swaps, extra nose on face. Both boss fix options tested
own-eyes: (A) erase nose from swap, (B) scale/align swap nose over
base nose. Chose A, industry standard: nose belongs to head, mouth
chart sits below it, nostrils never move/change per viseme. B shrank
mouths and kept a moving swap nose.
Fix (tools/fix_mouth_nose_v7.py): nose notched out of all 6 swaps'
alpha (arc peak y62 centre, plateau +-38, taper +-68, 4px inward
feather), RGB untouched, alpha strict subset of v6, cheek/jaw/chin/
lips/teeth byte-identical. Mouth pivot y 39->56 (rig.py + spec json)
registers swap lips/chin over base mouth/chin; head's single nose
shows through notch. NO cover-up/inpaint/blob.
SINGLE-NOSE GATE added permanent (gate.py): nose zone alpha 0 +
RGB exact + alpha subset, all 6 swaps PASS (0,0,0). Own-eyes
qa/v7-face-crops.png proof f000/012/024/030/048/060 + swaps alone:
single nose every frame/viseme.
PARTIAL: gate FAIL only pre-existing v5 wrist floors unchanged
(overlap min 16<40, silhouette bulge 3.9>3 / width 43.5>40 gesture)
- gate not lowered. Minors: faint patch seam arc under nose/cheeks,
swap philtrum contour above rest lips. Proof v7:
proof/jerome-approved-v7-proof.mp4 1080x1350 24fps on twos 6.00s
sha256 5c9896ec...c8ed full-decode verified. v6 parts/frames backed
up parts-v6-disapproved-backup/, proof/frames-v6-disapproved/ as
DISAPPROVED reference only, never regress. No repo push/spend/taps.
