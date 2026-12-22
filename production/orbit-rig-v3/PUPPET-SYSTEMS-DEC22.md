# Cape Jones Puppet Systems — Research, Gap, Build (Dec 22)
Owner directive: research how Gumball/Foster's/CN do theirs from gigaleak + internet + all research, no shooting in dark/shortcuts/guessing; build Cape Jones first, cast after. Laws: default all-white eyes NO PUPILS (pupils expression-only swappable clean FLA), clean alpha no black halo, measured placement, draw every angle + skew where necessary, 178 standard/266/354, no hostage work.

## 1. Sourced method per system
### Nested symbols
Flash/Animate: instance nested inside another symbol; editing symbol updates all instances; each symbol own timeline/layers (Adobe https://helpx.adobe.com/animate/desktop/multimedia-and-video/symbols.html). Foster's: all aspects on separate layers inside character symbol (hand-drawn→Illustrator→Flash→AE; CN first Flash series). Gumball: Flash symbol puppet + traditional variations, standard puppet 80-90%, redraw extremes (Studio Soi key animator S3-5, https://www.hannesstummvoll.com/the-amazing-world-of-gumball). Gigaleak vault in cape-jones docs: GB200 61 symbols, 4 views, separate L/R arms, anatomical pivots, no joint caps (9,291 symbols searched).
**Ours:** flat layers + FK chains in index.html. **Built now:** nested tree spec in assets/puppet/puppet.json (CharacterRoot>BodyRig/HeadRoot>FaceMask>swaps).

### Frame labels / swap libraries
GB200 measured: Mouth 280 frames/133 labels, Eyes 445 frames/37 labels. Animate Frame Picker swaps frames inside graphic/movieclip symbol; auto-lipsync requires graphic symbol frame picker (teachmecone MM07). Foster's libraries: walk cycles, poses, hands/arms/legs, old scenes, reuse+tweak (Foster's animator, https://blog.pinkandaint.com/category/animation/fosters-home-for-imaginary-friends/).
**Ours:** eyes 10, mouths 32, brows 1 labels. **Built now:** puppet.json frame_labels generated from bank.json with frame numbers+provenance. Gap: eyes +27, mouths +101 to Gumball depth, brows bank owed.

### Registration points
Animate symbol creation sets registration point; puppet parts anchor at anatomical joints (wrist/elbow/head/chest/hips) for natural rotation. GB200 permanent anatomical pivots.
**Ours:** placement.json measured (eye sockets L[193,90,224,102] R[253,90,283,102], centre 238,96, mouth 239,154/52px) + front joints. **Built:** copied into puppet.json registration_points. Gap: pivots all 354 cells/directions, permanent in FLA master.

### Masking/clipping
Animate mask layer: below art visible only where mask present; puppet use: contain face elements during head turn, keep pupil inside eye (teachmecone; Udemy Animate masking). Foster's dynamic mask trick for alpha (pinkandaint).
**Ours:** overlay only. **Built:** puppet.js clipFace() + mask spec (tan face bbox [194,121,288,203], pupil clip). Gap: wire into index/Godot render, hood-opening shaped mask not rect.

### Graphic-symbol frame-sync cycles
Graphic symbols operate in sync with main timeline (Adobe); movieclips independent. Cycles scrub-locked, loop/single-frame modes.
**Built:** puppet.js cycleFrame(t,fps,frames), blink cycle spec 25fps, mouth lipsync by label. Gap: cape flap/idle/walk/fight cycle frames authored + wired.

### Easing/spacing + skew
Foster's director Eric Pringle: don't forget skew; scale+rotation only reads cheap Flash, skew emulates traditional looseness (https://blog.pinkandaint.com/what-is-flash/). Tween easing per-property/custom curves in Animate.
**Built:** puppet.js EASE curves (easeOut/easeInOut/overshoot/snap) + skew(). Rule: never linear character motion. Gap: apply in orbit/FK animation, spacing charts.

### Comp pass
Foster's Illustrator/Flash/After Effects. Gumball Flash+AE comp, Maya CG, photo bgs; Studio Soi compositing/inbetweening/rendering; AE blends styles, lighting/shadow/DOF.
**Ours:** none. Spec in puppet.json: shadow>rim>grain>DOF>color, free Natron/Blender/Godot. Gap: comp template build.

### Library organization
Foster's reuse libraries (above); Animate Library panel symbols/folders, swap symbol.
**Built:** library folder taxonomy in puppet.json (01-head..07-comp). Gap: physical reorg additive, naming law enforcement, JSFL builder.

## 2. What else is missing — complete inventory
Beyond the 8: (1) redraw-extremes/smear library, (2) hand library depth all angles, (3) cape cycle/parts (unique, CN chars mostly lack), (4) IK/FK switch + deformers (envelope/asset warp), (5) onion-skin/pose-to-pose workflow + timing charts, (6) lip-sync phoneme mapping/audio sync, (7) outfit/skin swaps same pivot/scale/z, (8) turn thresholds/angle buckets + interpolation (Harmony Master Controller model), (9) contact shadow/grounding, (10) scene/shot reuse library + versioning/gate per piece, (11) export interchange (FLA master, Godot, Spine), (12) animator controls (sliders/dials, label picker UI).

## 3. Build plan (Cape first, cast after)
1. ✅ puppet.json/puppet.js: nested tree, labels, registration, mask spec, cycles, easing, library, comp spec.
2. Wire mask+easing+cycles into index.html + Godot (clip_children, AnimationPlayer labels).
3. Face banks to depth: eyes 37, mouths 133, brows bank; generated-drawn clean FLA pipeline.
4. Pivots/FK/IK/deformers all directions; cape cycle; hand library.
5. FLA master (JSFL builder) + Godot orbit dial; comp template.
6. Gate + owner verdict per cell/system; then cast rollout BROTHERMAN>AfroBeatz>Sable/Velvet/Roxie>Pantera>Jerome.
Sources also: ~/workspace/cape-jones-rig-research.md, cape-jones docs/RIGS-AND-FLA.md, FLA-INVENTORY.md, TRIPPEDD FLA-PRODUCTION-STANDARD/WG-RIG-TEMPLATE (derived gigaleak method; CN art study-only, no CN art into show files).
