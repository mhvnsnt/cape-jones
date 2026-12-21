# Pantera pants side design exact + all Western Heart attires, 8 angles (owner Dec 20 20:49 CST)

Status: other cast 8-direction packs APPROVED by owner Dec 20 20:49 CST.
Pantera exact pants design + classic-purple fixed 8-dir sheet APPROVED PERFECT by owner Dec 20 22:51 CST ("Perfect."). Other attire sheets keep prior status.
2D Pantera is occasional-fun attire rig only; 3D Pantera remains show default.

## Exact pants side design found (not a black splotch)
Extracted every texture from `pantera_classic_V6.glb` (54 images). The design on
the side of the purple pants is in `King_PantsLower_D` (Modelthighs baseColor,
512x512): a **black leaping/climbing panther** in profile, head upper-left
snarling with fangs and yellow eye, red claw-scratch marks at all four paws,
long tail curling down, on vivid purple tights. Canonical placement
(Western Heart decal-library MANIFEST): pixel rect x=176 y=34 w=186 h=390,
both thighs share the UV region mirrored. Canon (western-heart
roster/pantera/CANON.md): "a tattoo-panther with red claw marks on the thigh."
Trunks logo texture `King_PantsLogo_D`: black banner, red jagged **PANTERA**,
black **ANGER OF BEAST** below. Pants upper: black trunks with navy claw bars
and angular chevrons. Zoom proof: `proof/design-zoom-sheet.jpg`.

## Fix applied to Pantera 2D 8 directions (classic purple, Slot 3)
Splotch removed from both outer thighs in all 8 directions; the exact decal
(`customization/decal-library/pantera/pantera-logo-red-scratches.png`, the
original thigh decal, transparent) texture-mapped onto each thigh with wrap
clipping per angle (front/back partial wrap, three-quarter mostly visible,
side full), mirrored per leg like the shared UV. Red blur box on trunks
replaced with the exact red PANTERA wordmark cropped from the GLB logo
texture. Clean alpha, border alpha 0, 1000x1500 canonical size unchanged.
Files: `classic-purple/directions/*.png`, sheet + turntable in `proof/`.

## All Western Heart Pantera attires (canonical slots, ATTIRE-SLOTS.md)
| Slot | Attire | Design (verified from files) | 8-angle 2D |
|---|---|---|---|
| 1 | Leo man (Tripo original) | Golden lion mane/head, bead+fang necklace, studded armbands, black jeans, purple PANTERA belt, right leg giant black panther head/paw, left leg 4 red claw slashes, furry leg warmers, paw feet, tuft tail | Generated identity-locked turnaround from WH front+side renders, split 8 cells |
| 2 | Leopard King (Tripo original) | White snow-leopard head, saber fangs, spotted paw gloves, white rosette tights + tiger-emblem trunk panel, spotted boots, thick spotted tail black tip | Generated identity-locked turnaround from WH front render, split 8 cells |
| 3 | Classic P1 purple (T7 King reskin) | Black panther mask yellow eyes, purple tights black-panther red-scratch thigh design, black trunks red PANTERA, red/black armbands+gloves, red-strap boots | Fixed measured 8-dir (above) |
| 4 | Snow Leopard | White rosetted head pink nose blue eyes, white/black armbands+gloves, blue tights with lunging snow-leopard + white claw slashes decal, white PANTERA | Recolor/design-swap on fixed classic 8-dir, exact decal-library snow leopard |
| 5 | Crimson Rage | Deep crimson tights, black panther + red scratches decal, black trunks red PANTERA, yellow tiger eyes | Recolor on fixed classic 8-dir |
| 6 | T7 P2 bronze | Black tights bronze tribal swirl (King_PantsLower_P2_D), black trunks bronze claw bars/chevrons + bronze KING ANGER OF BEAST logo, black boots red trim | Recolor/design-swap on fixed classic 8-dir, exact P2 diffuse tribal |
| backlog | PANTXRA-88 cyborg | Concept doc only (`attires/cyborg/CYBORG-88.md`), assets pending heavy-Leomon source | OWED exact: no model/texture held, not faked |
| backlog | Tekken 3 King retro + other King attires | Listed backlog in ATTIRE-SLOTS.md | OWED exact: not wired, not faked |

Classic archive build (`attires/classic/`) is the pre-reskin archive of Slot 3,
never a wired slot. Decal options also held: white-scratches original,
red-scratches, snow-leopard owner artwork, blue tights clean/baked,
black trunks texture (customization/decal-library/pantera/).

## Honest defects
- Side views: glove hangs over the top of the thigh design (same as 3D);
  panther body/tail/claws read below it.
- Snow Leopard 2D head is recolored white from the classic mask (no rosette
  spots/pink nose yet); white streaks remain on torso shading, and black
  panther outline remnants mix with the snow-leopard decal on the blue tights.
- Crimson/P2 swaps keep small purple halo patches at the outer thigh; P2
  black panther outline remnants remain under the bronze tribal.
- Leo man / Leopard King 8 cells are generated turnaround splits, not
  measured DWPose rig packs; FLA piece cutting + landmarks owed if owner
  approves the designs.
- P2 wordmark on trunks kept as PANTERA red in 2D swap; exact P2 logo is
  bronze KING (texture in proof sheet) - swap owed if owner wants KING.

## APPROVED PERFECT — owner Dec 20 22:51 CST
Owner replying to the design-zoom + classic-fixed sheet presentation: "Perfect."
The exact Pantera pants side design (black leaping panther, snarling fangs/yellow
eye, red claw-scratch marks at all four paws, long curling tail on purple
tights, both thighs mirrored) and the classic-purple fixed 8-direction sheet
are APPROVED PERFECT and locked as the design standard — never a black splotch,
never regress. 3D Pantera remains show default; 2D is occasional-fun swap.
Other Western Heart attire sheets in this pack keep their prior status unless
owner approves them separately.
