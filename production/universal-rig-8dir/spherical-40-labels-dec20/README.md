# Spherical rig: 40 labeled cells on every character rig (owner Dec20 20:45 CST)
NOT APPROVED pending owner verdict. Labels/slots landed; cell art status honest per character manifest (level rows held/in-progress, pitch rows owed/generated-sheet, never claimed built where owed).

## The 40 names, layman terms (verbatim order)
Top-down looking down at him: 1 top-down front, 2 top-down front-right corner, 3 top-down right side, 4 top-down back-right corner, 5 top-down back, 6 top-down back-left corner, 7 top-down left side, 8 top-down front-left corner.
High angle slightly above: 9 high front, 10 high front-right corner, 11 high right side, 12 high back-right corner, 13 high back, 14 high back-left corner, 15 high left side, 16 high front-left corner.
Level eye-level: 17 level front, 18 level front-right corner, 19 level right side, 20 level back-right corner, 21 level back, 22 level back-left corner, 23 level left side, 24 level front-left corner.
Low angle slightly below: 25 low front, 26 low front-right corner, 27 low right side, 28 low back-right corner, 29 low back, 30 low back-left corner, 31 low left side, 32 low front-left corner.
Bottom-up looking up at him: 33 bottom-up front, 34 bottom-up front-right corner, 35 bottom-up right side, 36 bottom-up back-right corner, 37 bottom-up back, 38 bottom-up back-left corner, 39 bottom-up left side, 40 bottom-up front-left corner.

## Labeling on each rig
Every character manifest `characters/<slug>-spherical-rig.json` carries all 40 cells labeled
"<Character> cell NN: <layman name>", rig slot `<slug>/NN-<pitch>-<yaw>`, pitch/yaw degrees,
status. Characters: Cape Jones, BROTHERMAN, Sable, Roxie, Velvet, Jerome, AfroBeatz,
Pantera-2D (fun version; 3D show default). 8 characters x 40 = 320 labeled slots.
Master dial (pitch,yaw) swaps whole body+head+shoulders+cape together; head chart,
expressions, hands, outfits, poses scroll same pivot/scale on every cell.

## Giga leak repos: correction + study (Dec20 20:45)
Earlier "no Giga files held" was WRONG. Owner repos exist: `mhvnsnt/cn-gigaleak-gumball`
(private; bible/guides/palettes in tree, full 43.52GB pull + S2 .fla rigs 9 files in
Releases), `mhvnsnt/cn-gigaleak-fosters-home` (private; FOSTERS.zip 4.37GB + Frankie rig
.fla in 9 Releases), plus ~30 sibling cn-gigaleak-* study repos. Repo trees are small;
material lives in Releases. STUDY ONLY absolute per those repos' HANDOFF: technique,
timing, layer structure, rig construction studied; characters/art/names/logos/dialogue
never ingested into production. This lane studied the HANDOFF/README/WORKING-METHOD docs;
release archives were not re-downloaded this turn (pull-back verification owed before any
claim about archive contents beyond the handoffs).

## How those rigs work, plain (method we wire)
Drawing-substitution puppet, not real 3D: character symbol > body-part symbols > swap
libraries (eyes/brows/mouth/hands/arms/legs/outfits/poses), each part on a peg with
permanent anatomical pivot, hierarchy root>pelvis>torso>neck>head + limb chains.
Turning = master dial swaps the whole drawing set to the next angle cell (our 40 cells);
expressions/hands scroll [ ] inside the cell at identical pivot/scale, so nothing is
re-placed or rescaled by hand. Deformers/autopatch blend joints between neighbouring
cells; draw-order keys handle arms front/behind. Foster's: Illustrator art into Flash
nested symbols + reuse libraries for huge cast. Gumball: 2D puppet composited with
lighting/shadow matching photo backgrounds + perspective cheats. Smiling Friends:
Animate/Harmony design rules 3/4/profile/hands/mouth. Our measured layer on top:
whole-figure reference eye-checked per cell, DWPose landmarks, GP color skeleton/full/
combined, similarity normalization, clean alpha border0, generated FLA only.
