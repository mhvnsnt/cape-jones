# Production study: Gumball / Foster's / Smiling Friends
## How they organize rigs, storyboards, backgrounds, production files and code — and the Cape Jones system built from it

Date: 2026-12-21. Owner order 13:27 CST: finish the research into production
files/code, how rigs/storyboards/backgrounds are organized and stored, from the
Giga repos and the internet, and bring back the list. Follow-up same session:
study last night's documented missing parts now.

Study-only absolute: technique, structure, naming method only. No art, names,
logos, dialogue or characters from any studied show go into Cape Jones
production. Cape Jones material is built from Cape Jones' own approved
material, organized by the method below.

Status: NOT APPROVED pending owner verdict.

---

## 1. The list, plain

1. **All three shows are Flash/Animate symbol shows at the core, not Toon Boom
   Harmony shows.** Gumball: Flash symbol puppets + frame-by-frame departures.
   Foster's: Illustrator-cleaned elementalized parts animated in Flash.
   Smiling Friends: Adobe Animate frame-by-frame drawing, Photoshop
   backgrounds, After Effects comp. No credible source shows Harmony on any
   of the three; the Harmony claims online are unsourced.
2. **The rig is a library, not a drawing.** Standard puppet per character,
   parts segmented at real joints, numbered hand/mouth/pose libraries, comps
   as swap points. Special poses/expressions get designed once, added to the
   library, and reused forever. Walk cycles are library assets.
3. **Every angle is its own drawn part set.** Foster's file evidence: five
   views (front / 3-4 / side / 3-4-back / back), each its own parts, cut from
   a dated turnaround master. Gumball puppet evidence: separate FRONTVIEW,
   BACKVIEW and even FLOPPED puppet folders inside one puppet file. Nobody
   flips a front piece and calls it a three-quarter.
4. **Stock vs scene is a hard split.** Foster's naming: `st-` stock parts vs
   scene-coded variants. Gumball naming: `GB200_ORIGINAL_PUPPET_<char>_VERSION_NNN`
   stock puppets vs `GB202REMOTE_Sc094_Clean_V023_STN` scene files. Scene
   fixes never overwrite stock.
5. **File naming carries the production state.** Episode code + character/
   scene + stage (KeyAnim / Clean / FINAL) + version + animator initials.
   Anyone can tell what a file is, where it belongs, and how finished it is
   from the name alone.
6. **Storyboard order differs, timing lock does not.** Foster's: script ->
   voice record -> boards drawn to the recording. Smiling Friends: improv
   recorded first, boards indicated from it. Gumball mature pipeline: script
   -> boards -> pre-technical breakdown -> layout. All three lock performance/
   timing before final animation.
7. **Layout is the contract.** Gumball's own words: detailed layout was "the
   key to our success" — framing, camera, background plate, 2D/3D fit locked
   before departments split, so separately-made pieces "come back and fit
   exactly right."
8. **Backgrounds are a department with a library, not per-shot improvisation.**
   Gumball: photographic plates sourced at breakdown, matte-painted, often
   projected onto 3D geometry for camera moves; final look/lighting owned by
   BG department. Foster's: backgrounds hand-drawn, Illustrator-cleaned in
   sections like characters, zoomable vector. Smiling Friends: separate
   Photoshop BG department, style guides, layout assignment/review, bid-time
   tracking.
9. **Final color before animation.** Foster's rule: Flash animators need final
   color up front or work gets re-animated; pre-production is one step with
   all elements completed at once.
10. **Compositing is its own stage with its own rules.** All three: After
    Effects. Gumball comp guide: exposure halfway to plate, ambient tint,
    hard rim-light only with a real light source, ambient-colored cast
    shadows, fog layer, "characters always look the same" gate. Foster's:
    AE comp specifically to escape the default Flash look.
11. **Reuse is tracked or it rots.** Foster's library grew every episode and
    sped production up, but "endless gobs of uncategorized old scenes" needed
    the animation director as human search engine. The index is the system.
12. **Mixed media is a specialty lane.** Smiling Friends: Zam Studios /
    per-episode specialists own CG, stop-motion, live-action, rotoscope and
    composite into the 2D show. Gumball: media kept itself, 2D faces checked
    present on 3D bodies, never disguised as each other. Same law as Cape
    Jones 2D-is-2D / 3D-is-3D.

## 2. Giga repos: what was studied, missing parts now filled

### 2.1 Already studied last night (2026-12-20)
- Gumball Bible / Guide / palettes: pitch + licensing, NOT rig manuals
  (keyword counts: rig 0, puppet 0, turnaround 0). The one real production
  doc is the character comp guide, rules in section 1.10 above.
- Foster's Frankie `.fla` naming taxonomy (UTF-16 strings): stock/scene
  split, five drawn views, joint segmentation, numbered hand library
  (hnd-004..070), mouth/teeth sets, emotion baked into comps, front/back
  occlusion pairs, line/color/fill separate, masked pupils, named joint
  patches, numbered pose banks. Anti-patterns in the same file: generic
  Layer/Symbol names, copy duplicates, personal paths — do not copy.
- Chowder: research notes only, no archive. Locked pattern fill, character
  as moving matte — already Cape Jones dancer law.

### 2.2 Missing part filled today: Gumball S2 rigs release
Downloaded `Gumball_S2_Rigs.zip` (685,983,662 B) from
`mhvnsnt/cn-gigaleak-gumball` release `untagged-1676e192ae8c72e95791`,
listing + two files' internal structure examined (names/structure only),
local copies swept after; the release is the home.

- Contents: 132 files — 62 `.fla`, 53 `.swf` previews, 8 `.jpg`, 8 `.db`,
  1 `.png`. Episode codes GB200-GB222 (GB200 = puppet/test batch).
- Two file classes, exactly the stock/scene split:
  - Stock puppets: `GB200_ORIGINAL_PUPPET_<CHARACTER>_VERSION_NNN.fla`
    (14 puppet FLAs, versions 001-008, some `_CS3`/`_CS5` tool variants,
    duplicate `(8)`/`(9)`/`(10)` copies — anti-pattern, do not copy).
  - Scene files: `GB<ep><TITLE>_Sc<NNN>_<stage>_V<NNN>_<initials>.fla`
    (71 scene-coded files; stages KeyAnim 17, Clean 24, FINAL 18).
    Every scene FLA ships with a same-name `.swf` preview — the playable
    proof travels with the source.
- Inside one stock puppet FLA (XFL zip structure, names only): `LIBRARY/`
  folders per view — `..._PUPPET_V001/` (3-4), `..._FRONTVIEW_v001/`,
  `..._BACKVIEW_v001/`, `..._FLOPPED_v001/` (special state puppet) — each
  view its own part set: BODY/BODYCOMP, HEADCOMP containing HEAD / EYES /
  EYESCOMP / MOUTH / EARS, L_ARM / R_ARM (+ ARMFRONT front-layer variants),
  L_LEG / R_LEG, TAIL. Plus `LIBRARY/PROPS/`, `LIBRARY/REF/TEMPLATE/`
  (asset container + lines template), `EXTRAS/TWEEN_FOR_BLINK...` cycle
  libraries. Head comp and mouth/eyes comps are huge symbol libraries —
  expression is a swap library, not redraws.
- Inside one scene FLA: `LIBRARY/Scene/` (33 symbols), character puppet
  folder pulled in, `LIBRARY/bg` background symbol, `Field&Framecounter`
  (field guide + frame counter burned into the scene template), and a
  template file `GB2XXNAMEOFTHESHOW_ScXXX_KeyAnim_V000.xfl` — scenes start
  from a named template, never from blank.
- Still not studied: the 43.52 GB full pull and 1.71 GB CN-Leaks-001 zip
  (not downloaded; listing verified only), Gumball flash-sources parts,
  Foster's other 8 releases, Foster's FLA geometry/pivots/timeline (naming
  evidence only; stacking inferred). Smiling Friends: no repo/material
  held — internet sources only, section 4.

### 2.3 Gap-fill manifest (organization evidence)
`gumball-gap-fill-v1` manifest (56 files) shows the asset-pack side:
`GUMBALL_ASSET_PACK/` with ADS AND PROMOTIONAL / LOGOS, style guide split
`AWG CHARACTER ART / 4C | BW | PMS / 3_GROUPS / <group>/AWG_GandD_4C_001.ai`
— same art delivered in color, black-and-white and spot-color variants,
numbered, grouped. Character art folders per character with 4C/B&W/PMS
subfolders. Variant discipline: one master, named variants, never
eyeballed recolors.

## 3. Internet-verified production facts

### Gumball
- London pre-production/storyboard, Studio Soi (Germany) CGI pipeline season
  1, then 2D inbetweening/rendering/compositing from season 2; Boulder Media
  Dublin season 1. Seasons = batches of 40 x 11 min.
- Mature departments: storyboard/revisionists, 2D/3D layout/previz, 2D Flash
  animators, 3D Maya animators, 2D/3D background artists, CG TD, AE
  compositors. London keys + rough assist, Germany clean-up/inbetween/
  lip-sync.
- Puppet method (senior key animator, first person): Flash symbols cut-out
  style combined with traditional frame-by-frame for shot-specific
  variations from the standard puppet.
- Backgrounds: photographic plates + matte painting + 3D projection in Maya,
  Photoshop predominant, final look/lighting owned by BG dept; plate
  sourcing decided at pre-technical breakdown after boards.
- Scene-build step documented: assets gathered from Layout + Background
  departments per scene before animation/comp.
- Not public: internal folder/naming/library structure (the Giga file
  evidence in 2.2 is the naming record; public sources do not document it).

### Foster's
- Paper -> Illustrator cleanup (vector, elementalized parts on separate
  levels: arm/body/head; models, props, effects AND backgrounds) -> Flash
  animation -> After Effects comp. First CN series primarily in Flash;
  Burbank in-house + Boulder Media Dublin.
- Symbol animation with nested animation inside pieces; skew, not just
  scale/rotate, for traditional looseness; Illustrator art brushes for
  variable line; per-character brushes.
- Script-driven: index cards -> outline -> 38-42pp script -> voice record
  (actors together) -> boards drawn to recording -> sluggers/sheet timers at
  24fps treated as film. Boards staged left/right, parallel to camera,
  designed for the Flash medium and for stock reuse.
- Library: walk cycles, poses, hands, arms, legs reused and tweaked (head
  direction, lip sync replaced), never raw; shared assets = on-model.
- Final color before animation; tracking every element through completion,
  feature-animation style.

### Smiling Friends
- Adobe Animate frame-by-frame 2D (not a puppet-rig show), Photoshop
  backgrounds, After Effects comp, specialty 3D/stop-motion/live-action
  inserts. Pilot: Animate CC + AE, 32 animators remote.
- Improv/voice recorded before animation; storyboards indicated from the
  recording; shared ideas document mined for gags.
- BG department with pipeline/style-guide docs, layout assignment/review,
  bid-time tracking; creators red-line every background and shot.
- Hybrid remote multi-studio production; season 3 hub Williams Street +
  Zam Studios specialty unit (specialty animation, live-action integration,
  compositing, VFX).
- Not public: folder structure, naming, asset library, storage. The
  "switched to Harmony" claim is unsourced and contradicted by crew
  evidence; treat as unconfirmed.

## 4. The Cape Jones system (built from the above, our design)

### 4.1 Folder taxonomy (repo = the studio server)
```
timeline-projects/            saved edit projects (CapCut/FL style), registry first
  projects.json               every project, actual filename + role + status
  projects/<project>/         project.json truth + timeline.blend editors
library/                      STOCK — locked, versioned, never scene-edited
  characters/<char>/          turnaround master, rig per view, pose/hand/mouth
                              libraries, outfit swaps, approval status
  backgrounds/<location>/     BG cards by angle/time, source + clearance +
                              episodes used
  props/  effects/  cycles/   elementalized, final color, named variants
episodes/<ep>/                SCENE side — instances library, never copies it
  script/ boards/ animatic/   timing lock before animation
  layout/<scene>/             layout pack: board panel, BG card, scale/positions,
                              camera, prop list — the contract
  scenes/<scene>/             scene build gathered from layout+BG+library
  comp/  renders/             AE-equivalent comp templates, proof renders
docs/                         conventions, registries, gates, verbatim log
```
Current repo already has timeline-projects/ (18 labeled projects, official
Ep1 working cut `EP01-PARTIAL-scenes-V18-full.mp4`), rig registries, approval
registry, pre-render gate. The library/ + episodes/ split is the naming
discipline to apply as material lands, not a big-bang move.

### 4.2 Naming (from Gumball/Foster's evidence, our codes)
- Stock: `stock-<char>-<view>-<part>-<side>-vNNN` (views fv/34/sv/34bv/bv
  plus spherical pitch rows where built).
- Scene: `CJ-<ep>-<scene>-<stage>-vNNN` (stages board/layout/key/clean/final),
  proof render same name beside source, like FLA+SWF pairs.
- No Layer N, no Symbol N, no copy, no `(8)` duplicates, no personal paths.
  Gate fails them (pre-render gate already bans the method shortcuts;
  naming check is the next registry entry).

### 4.3 Pipeline order (all three shows agree on the spine)
Script/voice lock -> boards -> breakdown (BG sourcing, library gaps) ->
layout pack -> scene build from library -> key animation -> clean/inbetween/
lip-sync -> comp (exposure/ambient/rim/shadow/fog gate) -> proof render ->
owner verdict -> approved pieces lock into library, compounding.

### 4.4 Backgrounds
BG card library by location/angle/time; plate/card sourcing decided at
breakdown; final look owned at comp; feet/contact shadow ambient-colored;
character exposure halfway to plate; never cardboard flattening.

### 4.5 Rigs
Turnaround master first, five-plus drawn views, joint segmentation, comps as
swap points (head/mouth/eyes/hair/cape), front/back sandwich, line/color/
fill separate, numbered hand/mouth/pose libraries, special poses added to
library per episode. Clean shaped alphas only — segmentation-partition
triangle cuts are banned shortcut, gate-enforced.

## 5. Sources (internet, verbatim URLs)
Gumball:
- https://www.animationmagazine.net/2011/05/gumball-begins-reign-of-color/
- https://kidscreen.com/2016/06/22/cartoon-network-orders-more-gumball/
- https://www.studiosoi.de/gumball
- https://www.animationinsider.com/page/153/
- https://www.hannesstummvoll.com/the-amazing-world-of-gumball
- https://www.cartoonbrew.com/artist-of-the-day/benjamin-flouw-93213.html
- https://www.animationmagazine.net/2025/07/the-wonderfully-weird-world-of-gumball-creator-ben-bocquelet-dishes-on-his-critically-acclaimed-shows-comeback/
- https://www.awn.com/animationworld/wonderfully-weird-world-gumball-animation-without-rules
Foster's:
- https://www.awn.com/animationworld/flash-animation-production-flash-growing
- https://www.awn.com/news/mccrackens-imaginary-friends-premieres-aug-13
- https://www.thesbcommunity.com/interviews/mccracken.html
- https://animationobsessive.substack.com/p/writing-fosters-home-for-imaginary
- https://blog.pinkandaint.com/what-is-flash/
- https://blog.pinkandaint.com/category/software/flash/flash-process/
- https://www.animationmagazine.net/2004/08/cartoon-network-opens-fosters-home-for-imaginary-friends/
Smiling Friends:
- https://dev.animationmagazine.net/2022/01/michael-cusack-and-zach-hadel-discuss-making-smiling-friends-their-new-adult-swim-show/
- https://www.awn.com/animationworld/smiling-friends-provides-big-laughs-small-suspicious-looking-package
- http://www.awn.com/animationworld/open-portal-talks-smiling-friends-and-11-years-mixed-media
- https://comicbook.com/tv-shows/news/smiling-friends-creators-talk-returning-for-season-3-when-the-show-will-end-more/
- https://www.cartoonbrew.com/business/smiling-friends-creators-launch-indie-outfit-zam-studios-in-l-a-255320.html
- https://tinatomar.com/2020/07/07/smiling-friends/

Giga repos (study only): mhvnsnt/cn-gigaleak-gumball,
mhvnsnt/cn-gigaleak-fosters-home, mhvnsnt/cn-gigaleak-chowder.
Prior study: production/universal-rig-8dir/clean-fla-giga-dec20/ (pending
landing) and workspace cape-clean-fla-giga-dec20/study/GIGA-STUDY-FINDINGS.md.

## 6. Ranked next
1. Owner verdict on this system.
2. Naming gate entry in repeated-rules registry (no Layer N/Symbol N/copy/
   duplicate suffix) + stock/scene prefix check in pre-render gate.
3. Library index: one registry file listing every stock rig/BG/prop/cycle
   with version + approval, so reuse is findable without a human search
   engine.
4. Layout pack template for Ep1 V19/V20 scenes (board, BG card, scale,
   camera, library calls) inside timeline-projects.
5. Foster's model-turns release + Gumball flash-sources listing study if
   owner orders the next missing-parts pass; 43.52 GB full pull stays
   untouched unless ordered.
