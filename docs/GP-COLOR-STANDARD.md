# Grease Pencil color standard
# Grease Pencil color standard + Gumball/Foster's rig level — Dec 20 2026 (owner 20:22 CST)
Status: NOT APPROVED pending owner verdict. Approved rigs unchanged.

## Answer: how the BROTHERMAN GP sheet was made
Whole-figure reference per direction; DWPose RTMW-x-l 133-point landmarks
COMPUTED on the pixels (never eyeballed); skeleton = landmark bones;
full linework = ink mask (lum<70) + shadow mask (70<=lum<140) +
medial-axis silhouette skeleton (skeletonize); similarity-only canonical
normalization height1400/baseline1460. That is now THE way: whenever the
owner says "grease pencil overlay" for a model/rig, this computed method
is used, separate skeleton / full / combined, never beneath this standard.

## Color standard added (owner liked old Cape GP colors)
Old Cape GP: red bones, yellow joints, cyan linework — kept. Split further
so every line type reads at a glance, same palette every character:
- outline (outer contour) CYAN #00C8FF
- inner linework (ink inside silhouette) MAGENTA #FF2EA6
- shadow mask BLUE #3355FF translucent
- highlight mask ORANGE #FF8C00 translucent
- medial-axis silhouette GREEN #00C85A
- bones RED #FF3C3C, joints YELLOW #FFDC00 black ring, face landmarks LIME #78FF3C
Legend strip on every sheet. Layers computed from pixels, counts in
proof/gate-gp-color.json. Sheets: BROTHERMAN + Cape Jones all 8 directions;
Cast (Velvet/Roxie/Sable/AfroBeatz/Jerome): clean-alpha whole-figure
neutral assemblies NOT held locally (scene-background renders only, checked
Dec20 — color masks flood the background, rejected by eye-check, not
shipped). GP color sheets owed per character when neutral alpha assembly
rendered from approved rig; 7 directions missing each. Not faked.

## Gumball / Foster's evaluation — what their rigs can do
No actual Gumball/Foster's production files held (searched repo/workspace);
evaluated from documented production method, honestly:
- Foster's (Flash/Illustrator/After Effects, first CN Flash series):
  nested symbols — character symbol contains part symbols on separate
  layers; library of reusable walk cycles, poses, hands, arms, legs;
  swap = change symbol instance/frame inside the part; reuse across
  scenes is the whole point; shape-tween + motion-tween on symbols.
- Gumball-era Harmony cut-out: drawing layers per part, peg hierarchy
  (master peg > pelvis > spine > chest > neck > head; shoulder>upper>
  fore>hand; hip>thigh>shin>foot), permanent pivots on pegs, DRAWING
  SUBSTITUTION: scroll [ ] through a part's drawing library (mouths
  A-G/X lip-sync chart, eyes, brows, hands, feet, outfits) at canonical
  scale/pivot; deformers (bone/mesh) bend without new drawings; IK
  chains; draw-order keys (arm front/behind); 360 turnaround drawing
  swaps per angle on the same pegs.
- Scrolling parts: select part layer, [ / ] cycles its substitution
  library; library view shows thumbnails; every swap shares pivot,
  scale, peg — no re-placing by eye.

## Our rig level vs theirs (registry: rig-swap-registry.json)
Have: 8-direction packs BROTHERMAN/Cape, measured landmarks+pivots,
clean-alpha FLA pieces, mouth/eye/hand swaps (AfroBeatz, dancers,
BROTHERMAN), outfit swaps (dancers APPROVED), arms-front draw-order law,
Chowder texture layer, canonical scale gates.
Gap to close, ranked: 1) substitution libraries per part per character
in one registry with scroll order (started here); 2) 7 missing directions
Velvet/Roxie/Sable/AfroBeatz/Jerome measured same pipeline; 3) deformer
mesh weights sum1.0 at elbows/knees/neck; 4) IK arm/leg chains with bend
direction; 5) reusable pose/walk library Foster's-style, named, shared
across scenes; 6) lip-sync mouth chart A-G/X naming on every character.
