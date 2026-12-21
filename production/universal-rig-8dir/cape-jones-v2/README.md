# Cape Jones 8-direction rig v2 — NOT APPROVED pending owner verdict
Previous pack (production/universal-rig-8dir/cape-jones/) SUPERSEDED: owner
Dec 20 2026 19:41 CST rejected it as slop/guessing (near-black cowl, 3Q-back
~15deg not 45, cape tucked, grey back fists, design/proportion drift).

## Approved design (sampled from approved front reference, not invented)
Purple cowl/mask RGB ~(86,40,105), white suit, BLACK cape RGB ~(24,22,27),
black V collar, purple chest diamond, white belt rect buckle, round white
elbow/knee pads, white forearm guards, white fists, tan lower face.
(Note: cape is black in the approved reference, cowl is the purple part.)

## Method (Gumball/Foster's-style, documented repo standards)
No actual Gumball/Foster's Home production files are held in repo/workspace
(searched Dec 20: only docs/UNIVERSAL-8-DIRECTION-RIG.md naming the method +
PERFECT-FIRST-VERSION-RIG-STANDARD.md). Applied documented method honestly:
turnaround model sheet (8 directions), head turn chart (8 head angles on neck
pivot, 360 turnable unit), layered symbols (FLA pieces per direction),
peg/pivot hierarchy (landmarks + head pivots in gate/pieces JSON), dual
Grease Pencil GUIDE overlays (skeleton/full-linework/combined).
Whole-figure references generated identity-locked from approved front for
3Q-front/side/3Q-back/back, each eye-checked standalone before cutting;
back v1 (knee pads drawn on cape) rejected and regenerated. Mirrors baked
vertical-axis flip, never runtime negative scale.

## Layer law
Front/3Q-front/side: cape BEHIND body, arms front of torso/cape.
3Q-back (true ~45deg) + back: cape TOP layer covering back/torso, only
near arm/leg/head edges peek outside cape, never tucked behind torso.

## Contents
directions/ 8 clean-alpha assemblies, canonical height 1400px (<0.4% dev),
border alpha 0. pieces/<dir>/ exploded FLA pieces (head/torso/pelvis/cape/
arms/legs, shaped alpha border 0, offsets in proof/pieces-gate.json).
pieces/head-360/ 8 head units + pivots. grease-pencil/ 24 GUIDE overlays.
proof/ contact sheet, zoom (3Q-back cape-top), GP sheet, head-360 strip,
turntable + head-turn videos, gate-8dir-v2.json. refs/ source references.
build.py regenerates all.

## Honest defects
Generated directions are reference-grade assemblies, not hand-cleaned FLA
line art: side cowl nose slightly pointed; 3Q-back near knee pad double-
circle read; head units include collar/cape shoulder edge and 3Q heads sit
slightly long-necked on the fixed front body; piece cuts are band/silhouette
slices of the references (junctions overlap by band design, not authored
joint caps). NOT APPROVED until owner verdict.
