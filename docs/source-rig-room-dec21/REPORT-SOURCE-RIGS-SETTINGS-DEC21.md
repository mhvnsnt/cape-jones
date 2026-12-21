# Source rigs straight from the file + settings/rooms from pictures
Owner order Dec 21 13:56 CST. Study-only for Giga material: mechanics/structure/naming, never art/names/logos into production. NOT APPROVED pending owner verdict.

## The plain answer first
Yes, exactly what you described exists and it is how those shows work. The rig is NOT a 3D model and NOT one drawing. It is a **library of drawn parts put together in advance**: every body part is its own symbol, every part holds a bank of drawn poses/angles inside it, and the animator scrubs a dial (frame picker) to swap eyes, mouth, hands, head angle, whole body angle. Turning "360 like a 3D thing" is really **drawing substitution**: front, 3/4, side, back are separate drawn part-sets, swapped in sequence on the same pivots, so it reads as a turn. 2D in 3D space = those flat drawn parts living on layers/planes inside a real 3D-ish room made from pictures, with real light/shadow logic in comp. That is the Foster's/Gumball/Smiling Friends system, and now ours: `studio/` + `timeline-projects/` + this pack.

## What opens what, straight from the source
| Source file | What it is | Free/top tool to look inside assembled | What you see |
|---|---|---|---|
| `.fla` (CS4+) | Animate/Flash project = ZIP of XFL XML + library | Unzip = XFL; Adobe Animate opens assembled; **JPEXS FFDec** (free, GPL, Linux) views/exports symbols/shapes/sprites, SWF→FLA/XFL | Library tree: character > view folders > part symbols > pose banks; stage with parts already put together |
| `.fla` (old binary, Foster's era) | OLE compound binary | Our parser read 607 streams + UTF-16LE naming taxonomy; FFDec/Animate for geometry | Stock names `st-<char>-<view>-<part>-NNN`, hand bank numbers, view tokens fv/34/sv/34bv/bv |
| `.swf` | Compiled preview shipped beside scene FLA | FFDec export shape/sprite/image; Ruffle player | Same symbols flattened to preview; shape/sprite extraction |
| `.ai` / Illustrator-cleaned vector | Foster's cleanup stage | Inkscape (free) / Illustrator | Elementalized parts, sectioned backgrounds, zoomable vector |
| `.psd` | Smiling Friends backgrounds, Gumball texture/matte work | Krita/GIMP (free) / Photoshop | Layered BG: plate, paint-over, foreground, light/shadow layers |
| `.aep` | After Effects comp (all three shows) | After Effects; our equivalent = Blender compositor + VSE | Exposure/ambient tint/rim/shadow/fog grade stack |
| `.blend` | OUR studio file | Blender 4.0.2 on this VM, headless-verified | EDIT / RIG-LINKS / PRODUCTION-LAYERS / POST-PRODUCTION scenes; Grease Pencil objects |
| `.tnz` + levels | Tahoma2D/OpenToonz scene | Tahoma2D (free, OpenToonz fork) | Xsheet columns = parts, levels = drawing banks, sub-Xsheets = nested rigs |
| `.pli/.tlv/.png` levels | Toonz vector/raster drawing banks | Tahoma2D/OpenToonz | Numbered drawings per part = the swap bank |

## How the full rig is put together (measured, Giga actuals Dec 21)
1. **Almost no tweens.** Stock puppet 1,760 keyframes, 0 tweens; scenes 2,082–3,562 kf, only pupil shape tweens. Easing is hand spacing. Blink = 8 stored shapes.
2. **100% graphic symbols.** Part = pose bank scrubbed by parent; single-frame instances; swap by changing firstFrame (measured to 230); nesting depth 4–5. Frame Picker in Animate is the dial: pick mouth/eye/hand frame, keyframe auto-created.
3. **15-layer sandwich puppet:** front limbs / neck-hide patch / headcomp / body / behind limbs / tail + overlay layer for shot fixes, labeled pose-bank timeline, all views stacked over a locked template. Arms-front law is literally layer order.
4. **Banks carry index labels:** mouth 280f/133 labels, eyes 445f mask-over-pupils, headcomp 309f, arm 90f standard+specials. Foster's hand bank 59 numbers with retired gaps; hair biggest family.
5. **Pivots at joint/top-left, art in positive quadrant, never center.** Transformation point on 100% of instances. Rotation common, skew rare.
6. **Every angle its own drawn part set.** Foster's five views; Gumball FRONTVIEW/BACKVIEW/FLOPPED puppet folders. Nobody flips front and calls it 3/4. Our version: 8 yaw × 5 pitch = 40 cells/character, master dial swaps whole body+head+shoulders+cape, swap libraries scroll same pivot/scale.
7. **Stock vs scene hard split.** `st-` stock vs scene-coded; `GB200_ORIGINAL_PUPPET_<char>_VERSION_NNN` vs `GB202REMOTE_Sc094_Clean_V023_STN`. Scene fixes never overwrite stock. Ours: `studio/library/` stock vs `studio/episodes/` + `timeline-projects/` scene side.

## Blender / Grease Pencil / Tahoma2D: same machine, three doors
- **Blender Grease Pencil:** strokes in layers inside objects; objects parented like symbols; armature or object-transform FK; Time Offset modifier = frame-picker dial for blink/hands; layers carry line-above-color, shadow multiply masked by fills; multiplane = planes parallel to camera at real depths. One GP object per physical element (~60 lead) is the studio-proven pattern; rig must never block redrawing. Our `.blend` projects already carry EDIT/RIG-LINKS/PRODUCTION-LAYERS/POST-PRODUCTION.
- **Tahoma2D/OpenToonz:** level = numbered drawing bank (the swap library), Xsheet column = part layer, cell = which drawing shows; Skeleton tool = hierarchical cutout parenting (hand→forearm→upper arm→torso), Plastic tool = mesh+skeleton deform for hair/cloth; sub-Xsheet = nested character rig; Stage Schematic = parent graph; FX schematic = comp. `.tnz` scene + drawings/extras folders.
- **Animate/FLA (source):** graphic symbol + Frame Picker is the original dial. FFDec reads it free on Linux.
- **Ours:** project.json + registry dials are the same data, tool-agnostic: view dial 0–7 (40 cells with pitch), eye/mouth/hand/outfit bank index, pivot/scale/z per part, arms-front order, cape top layer. Any door (Blender/Tahoma/Animate) rebuilds from the same registry; no copy-paste, references by repo path.

## Settings/rooms from pictures: how a flat picture becomes a real room
1. **Plate first:** Gumball = high-res photo plate (measured scene BG: one flat bitmap 3840×2160 at 0.848 scale for pan room) or 3D-rendered plate from Maya passes (lighting pass, cloud, Z-depth for focal) comped into a BG plate. Foster's = Illustrator vector BG cleaned in sections, zoomable. Smiling Friends = Photoshop BG department, layered PSD.
2. **Layer split:** background plate / midground furniture / character layer / foreground occlusion (drawn separate, passes in front) / effects. Fieldguide + frame counter + layout guide in the scene rack lock framing before animation.
3. **Camera projection (when camera moves):** plate projected onto simple room geometry (back wall, side walls, floor) from the layout camera; small camera moves get real parallax. Blender: UV Project modifier from projection camera, emission plate material, shadow-catcher floor, holdout foreground proxies, compositor plate × shadow-catcher pass then alpha-over character.
4. **Lighting that sells it (comp stage, all three shows):** character exposure halfway to plate, ambient-color tint from room, hard rim light ONLY with a real directional source in the plate, ambient-colored cast/contact shadow (never black blob), fog layer for depth, "characters always look the same" gate. Light direction in plate = highlight/shadow direction on character, matched by hand.
5. **Layout is the contract:** framing, camera, BG plate, 2D/3D fit locked before departments split, pieces come back and fit exactly. Timing locks before animation (script→voice→boards; Smiling Friends improv→boards).

## Built this lane (proof in this pack)
- `rig-360-manifest.json`: Cape Jones 360 dial (8 level views + 40-cell grid), swap banks (eyes white-default/pupils-expression, mouth, hands L/R dorsal law, outfit), pivot/z/layer-sandwich order, room plate stack + lighting recipe, tool doors.
- `build_blender_rig_room.py` + `cape-rig-room-dec21.blend`: Blender scene, collections RIG_360 (8 view planes on an arc, front at center), SWAP_BANKS (labeled bank planes), ROOM_PLATES (back-wall plate from approved cold-open frame, floor, side walls, foreground occlusion), LIGHTING (lamp point + ambient), CAMERA. Reopen-verified object/collection counts.
- `proof/source-rig-room-proof.jpg`: 8-view dial + room layer stack eye-check sheet.
- Honest limits: view planes are the landed spherical cells (generated references), swap-bank planes are labeled bank slots referencing repo libraries, not new art; room plate is the approved cold-open frame, projection geometry is the layout shell, final plate painting is BG-department work per scene. Roxie/Sable default-attire cells still owed. Smiling Friends source material none held, internet sources only.

## Sources
Giga actuals: `docs/studio-dec21/GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md` (main 3a9fd56e4331). Foster's process: AWN + McCracken interview (Illustrator cleanup → Flash break-up → After Effects comp, reuse libraries, vector zoom). Smiling Friends: pilot Animate CC + After Effects (animator portfolio), Photoshop backgrounds, AE comp handoff S3. Animate symbols/Frame Picker: Adobe Learn + School of Motion. FFDec: github.com/jindrapetrik/jpexs-decompiler (GPL-3.0). Tahoma2D manual: tahoma2d.readthedocs.io (levels, Xsheet, Skeleton/Plastic, subscenes). Blender GP + camera projection/shadow catcher: Blender docs/forum + fSpy projection workflow. Gumball BG passes: compositing supervisor portfolio (Maya passes → BG plate, Z-depth focal).
