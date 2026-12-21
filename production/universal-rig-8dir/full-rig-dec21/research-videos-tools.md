# Foster's Home / Gumball leaked rigs — people opening, turning, rotating, activating them
## Tools, workflows, frame picker / pose banks, 360 drawing substitution

Date: 2026-12-21
Method: browser.search / browser.open only. No live browser, no video playback verification beyond search-index summaries/transcripts/descriptions returned by tools.
Labels: **[SOURCED]** = directly in a cited source below. **[INFERRED]** = reasoned application to Cape Jones / general rig practice, not proven for that specific leaked file. **[NOT FOUND]** = searched, no direct evidence found — do not treat as fact.

> Honest limit up front: I did **not** find a clean, indexed, step-by-step video titled e.g. "opening the Foster's leaked rig and turning it 360 in Animate" with a transcript I could verify. What exists in search results is: (1) Oct 2026 CN gigaleak reporting, (2) social posts showing Animate open with leaked Gumball Anais views, (3) fan-made Gumball rig releases in Animate, (4) production histories proving both shows' 2D was Flash, and (5) official tool docs for the exact substitution mechanisms (Animate Frame Picker, Toon Boom Drawing Substitutions, Tahoma2D Plastic, JPEXS FFDec, Blender Grease Pencil). The workflow below is assembled from those, labeled per claim. Anyone claiming a one-click "activate 360" button in the leaked files is going beyond the sources found here.

---

## 1. What leaked, and what format that implies

- **[SOURCED]** Oct 2026 "Classic CN Gigaleak": >200GB reported, includes *The Amazing World of Gumball*, *Foster's Home for Imaginary Friends*, *Powerpuff Girls*, etc.; storyboards, animatics, model sheets, production guides, editable animation assets; some posts describe source files from early *Gumball* episodes. Origin/full size not independently verified.
  - https://www.cartoonbrew.com/series/cartoon-network-production-material-leak-267786.html
  - https://people.com/200gb-of-behind-the-scenes-content-from-cartoon-network-included-in-leak-12173750
  - https://www.gadgetreview.com/a-massive-cartoon-network-leak-exposes-decades-of-behind-the-scenes-animation-files
  - https://www.dexerto.com/tv-movies/cartoon-network-leak-exposes-years-of-secret-files-for-powerpuff-girls-robot-chicken-more-3418204/
- **[SOURCED]** Other reporting lists: Flash projects, editable character rigs, layered Photoshop, EPS vector character files; Gumball S1–S2 episode source projects + puppet rigs alleged.
  - https://threatcluster.io/article/more-than-200-gb-of-cartoon-network-animation-files-leak-onl-abedd0d9
  - https://www.teiss.co.uk/news/more-than-200-gb-of-cartoon-network-animation-files-leak-online-source-unconfirmed-18316
  - https://cosmicbook.news/cartoon-network-gigaleak
- **[SOURCED]** Video explainers (descriptions indexed, not watched frame-by-frame here):
  - "The 300GB Cartoon Network Gigaleak Explained" — claims 2,255+ source files, raw .fla, puppet rigs, EPS, PSD; Gumball S1/S2 .fla + rigs. Treat counts as video claim, not verified.
    https://www.youtube.com/watch?v=mupNfk0BJjY
  - "They Leaked EVERYTHING..." — animatics, rigs, storyboards, pitch bibles for Gumball, Foster's, etc.
    https://www.youtube.com/watch?v=jLqyrobTrKY
- **[SOURCED]** Direct visual evidence of someone opening a leak in Animate: Instagram post 2026-11-26, caption "Looking/editing some leaks," screenshot of Adobe Animate with Anais Watterson in front / three-quarter / side / rear views, Library panel listing e.g. `GB200_ANAIS_FRONTVIEW`, `BACKVIEW`, `FLOPPED`, Timeline, SAFE/FULL guides.
  - https://www.instagram.com/p/DgOI0SEPLHg/
  - **[INFERRED]** That naming (`FRONTVIEW/BACKVIEW/FLOPPED`) is the key tell: the "360" is not a 3D rotation. It is separate drawn view symbols in the Library, swapped/flopped. That matches Flash puppet practice below.
- **[NOT FOUND]** A verified Foster's-specific leaked-rig activation video with tool UI visible. Foster's appears in leak lists and production history, not in a rig-opening video I could source.

## 2. Why Animate / Flash is the native tool for both shows

### Foster's Home
- **[SOURCED]** First CN series primarily animated in Adobe Flash; process = Illustrator cleanup (vector) → Flash (characters broken up) → After Effects compositing. Hand-drawn on paper first, per Craig McCracken interview.
  - https://en.wikipedia.org/wiki/Foster's_Home_for_Imaginary_Friends
  - https://daryltheprof.blogspot.com/2008/11/behind-scenes-of-fosters-home-for.html
  - https://www.awn.com/animationworld/flash-animation-production-flash-growing
- **[SOURCED]** Reuse library was the point: "libraries of walk cycles, character poses, hands, arms, legs, and endless gobs of uncategorized old scenes" — animator who worked on Foster's (Pink & Ain't blog).
  - https://blog.pinkandaint.com/category/animation/fosters-home-for-imaginary-friends/
- **[SOURCED]** Illustrator art-brush workflow: copy vector art Flash ↔ Illustrator for art brushes / texture, feature removed in Flash 8.
  - https://blog.pinkandaint.com/category/rant/

### Gumball
- **[SOURCED]** Mixed-media show; 2D portions in Flash, CG in Maya, backgrounds Photoshop, composite After Effects (Animation Magazine, 2011, contemporary).
  - https://www.animationmagazine.net/2011/05/gumball-begins-reign-of-color/
- **[SOURCED]** Animator reel comments confirm Adobe Flash CS4 for Gumball 2D work (search-index summary of reel + replies).
  - https://www.instagram.com/reel/DFZmn-Bvn-q/
- **[SOURCED]** Fan rigs replicate this exactly in Animate: e.g. "Gumball (Season 3 Rig) Full Release (Adobe Animate)" cycling expressions / front / walk / run / rear; Patreon FLA rig: "character divided into parts, each part has many variations, several preset poses in workspace, ready-made walking animation."
  - https://www.instagram.com/reel/DN2oFUlZHkV/
  - https://www.patreon.com/kemianimation/shop/amazing-world-of-gumball-in-adobe-115903
  - **[INFERRED]** "Each part has many variations + preset poses" = pose bank per part, not a 3D model. Same architecture as leaked Anais front/back/flopped symbols.

**Conclusion [INFERRED from above]:** Opening a leaked Foster's/Gumball rig = opening a .fla (or .xfl) in Adobe Animate (successor to Flash Professional, renamed 2016: https://blog.adobe.com/en/publish/2015/11/30/welcome-adobe-animate-cc-a-new-era-for-flash-professional ). If you only have .swf, see JPEXS §5. EPS/PSD are design/background assets, not animatable rigs by themselves.

## 3. Exact tool: Adobe Animate — frame picker / pose banks / turning

This is the core mechanism people use to "turn/rotate/activate" these rigs.

- **[SOURCED]** Graphic Symbol contains its own timeline; each keyframe inside = one drawing/pose (mouth, hand, head angle, whole-body pose). On main timeline: Properties → Single Frame (not Loop) → pick First Frame; insert keyframe where pose changes; open Frame Picker, click thumbnail for desired frame; Pin current symbol keeps panel locked.
  - https://www.adobe.com/learn/animate/web/graphic-symbol-frame-picker
- **[SOURCED]** Frame Picker only displays existing frames of selected graphic symbol; to add poses you edit inside symbol, add keyframes; they then appear in picker automatically. Graphic only, not Movie Clip/Button.
  - https://community.adobe.com/questions-540/frame-picker-144294
  - https://community.adobe.com/questions-540/why-doesn-t-frame-picker-stay-open-while-i-am-going-through-frames-104726 (pin tip)
- **[SOURCED]** Reusable pose workflow: standing/down/opposing/talking poses swapped non-linearly via Frame Picker or Library; duplicate symbol vs multi-frame symbol tradeoff.
  - https://www.skillshare.com/en/classes/creating-reusable-character-poses-in-adobe-animate/182728495
  - https://schoolofmotion.com/blog/symbols-adobe-animate (frame picker creates keyframe on click; symbols = library of poses)
  - http://afadecal.weebly.com/12-2d-puppet-rig-lab.html (pivot points, parenting, frame picker for faces/hands)
- **[SOURCED]** Swap Symbol alternative: select keyframe, Swap Symbol, choose another library symbol — whole-symbol substitution vs frame-inside-symbol substitution.
  - https://teachmecone.com/multimedia-production-adobe-animate/mm-class-07/

### How a "360 turn" actually works in Animate [INFERRED, built from sourced parts]
1. Head/body symbol timeline holds drawn angles in order, e.g. frame 1 front, 2 three-quarter L, 3 profile L, 4 back three-quarter, 5 back, then flop (scale X = -100%) for opposite side — hence `FLOPPED` in leaked Anais library.
2. Animator keys Single Frame number stepping through those frames over time (held 2s/3s), or scrubs Frame Picker. No interpolation creates the in-between angles; if angle wasn't drawn, it doesn't exist. Tweening only moves/rotates/scales the flat drawing in plane.
3. Limbs/mouth/eyes are nested graphic symbols with their own pose banks, swapped independently — so head can turn while mouth bank continues lip-sync.
4. Walk/run cycles are separate symbols reused (Foster's library practice, sourced above), placed/flopped for direction.

**No shortcut claim:** There is no sourced evidence of auto-360, AI turn, or a master rotation dial in Foster's/Gumball Flash rigs. Turning = stepping through pre-drawn substitutions + flop + in-plane rotation. Missing angle = draw it.

### EDAP Tools (pro Animate extension, not native, not in leak)
- **[SOURCED]** EDAP / Flanimate Power Tools: Smart Magnet Rigs, FK/IK KineFlex, Symbol Scrub (Alt+Shift+click/drag scrubs symbol internal timeline to choose First Frame — fast hand/foot/head pose picking), TransPoser for head/facial rigging + pose reuse, RC Sliders.
  - https://flash-powertools.com/kineflex/
  - http://flash-powertools.com/whats-new-in-edap-tools-v-7-0-0/
  - https://community.adobe.com/questions-540/recommendations-for-animate-rigging-tool-extensions-142369?postid=1256029
- **[INFERRED]** If someone in a video appears to "rotate" a head smoothly with a slider, they may be using EDAP TransPoser/RC Slider driving frame substitution — still substitution underneath, slider just scrubs frame number. Not evidence leaked rigs shipped with EDAP metadata; EDAP rigs need Smart Magnet metadata built in.

## 4. Exact tool: Toon Boom Harmony — drawing substitution (the industry 360 standard, NOT Foster's/Gumball native)

- **[SOURCED]** Each layer has pool of drawings = element; which drawing shows at a frame = exposure. Swap via Drawing Picker thumbnails, Library Drawing Substitution slider/name, or Timeline Parameters; `[` / `]` cycle prev/next. Swapping mid-exposure splits exposure.
  - https://docs.toonboom.com/help/harmony-24/premium/cut-out-animation/about-swap-drawing.html
  - https://docs.toonboom.com/help/harmony-21/premium/cut-out-animation/swap-drawing-picker-view.html
  - https://docs.toonboom.com/help/harmony-24/premium/cut-out-animation/swap-draw-library-view.html
  - https://helpcentre.toonboom.com/hc/en-ca/articles/44835394414995-How-do-I-add-a-substitution-drawing-while-animating-a-rig
- **[SOURCED]** Typical banks: mouths, hands (quick hand rotations without finger rigging). 360 rigs: envelope deformer can make full turnaround on one substitution per face part for smooth transitions + master controllers; otherwise multiple substitutions per angle.
  - https://www.toonboom.com/juhas-documents-his-character-rigging-process-in-harmony-premium
  - https://stepheniosun.gumroad.com/l/tewzhj (example commercial 360 Harmony rig, IK/FK substitution swap)
- **[INFERRED]** Harmony is where a true "master controller turn" (slider drives all parts' substitutions + deformers together) is standard. Porting a Flash rig to Harmony means rebuilding: import drawings per part/angle, rebuild peg hierarchy, deformers, master controller. It does not open .fla rigs natively as working rigs.

## 5. Exact tool: JPEXS FFDec — only if you have SWF, not FLA

- **[SOURCED]** JPEXS Free Flash Decompiler opens .swf, browse shapes/images/sounds/scripts, export selection/all, export to FLA/XFL for Animate; complex files need manual fixes, code loses names/comments. Needs Java.
  - https://allowflash.net/swf-decompiler/
  - https://softfolders.com/jpexs-free-flash-decompiler/
  - https://tabgamer.com/articles/convert-old-flash-swf-to-html5-canvas-video/
- **[INFERRED]** Use case: Foster's/Gumball web games / compiled episode SWFs, not leaked source FLA. Decompiled FLA symbol structure is flattened/renamed vs original rig — pose banks may survive as nested sprites, but library organization, pivot intent, and naming often degrade. Budget cleanup; do not expect clean activation.
- **[NOT FOUND]** Sourced case of someone JPEXS-decompiling a Foster's/Gumball leaked rig specifically and animating it. General SWF workflow only.

## 6. Exact tool: Tahoma2D / OpenToonz — free rebuild target, not an opener

- **[SOURCED]** Fork of OpenToonz; cutout hierarchy + Plastic tool (mesh + skeleton deforming single drawing), skeleton posing, function editor curves, drawing swap inside rigged part for mouth/hand.
  - https://tahoma2d.readthedocs.io/en/latest/create_animations_using_plastic_tool.html
  - https://www.opentoonz.net/opentoonz-plastic-tool-rigging/
  - https://fossforthat.com/tools/tahoma2d/
- **[SOURCED]** Proprietary project files not read; rebuild rigs/timelines (stated for Moho/TVPaint; same practical issue for FLA).
  - https://fossforthat.com/tools/tahoma2d/
- **[INFERRED]** Workflow if rebuilding Cape Jones there: import part drawings per angle as levels/columns, peg hierarchy, expose correct drawing per frame (xsheet = pose bank timing), Plastic only for soft bend (cape, arm), never as substitute for missing turn angles — mesh warp of front view ≠ drawn profile/back.

## 7. Exact tool: Blender Grease Pencil — free rebuild target, art-switching caveat

- **[SOURCED]** GP rigging: armature bones parented to GP object, weight paint per stroke; art switching = draw new art on new frame, reassign weights; problem: weights calculated in rest pose, so new angle art must be drawn as if bones at frame 1.
  - https://blenderartists.org/t/grease-pencil-rigging-and-art-switching/1131090/2
- **[SOURCED]** GP layers/frames: each layer frame holds one drawing; add frame per pose.
  - https://github.com/jablonkai/skills/blob/HEAD/skills/blender/references/grease-pencil.md
- **[INFERRED]** Practical Cape Jones equivalent of Frame Picker in Blender: separate GP objects/collections per part, each with keyframed drawings per angle, driven by custom property / driver stepping frame offset, parented to bones for in-plane rotation. That is a build, not opening a FLA. Rotating GP object in 3D space is 2.5D, not 2D turn — violates 2D-is-2D if presented as drawn turn.

## 8. Workflow summary — opening/activating a leaked-style rig, step by step

**[INFERRED synthesis of sourced steps; no single source shows all steps for a leaked Foster's file]**

1. Identify file: .fla/.xfl → Animate. .swf → JPEXS export FLA first, expect cleanup. .eps/.psd → design reference only.
2. Open Library, find character folder: view symbols (front/back/flopped), part symbols, cycle symbols. Anais example proves this organization exists in leak.
3. Drag character symbol to stage, check type: Graphic (frame-pickable) vs Movie Clip (independent timeline, picker disabled).
4. Double-click into symbol: inspect layers (head, torso, arms, legs, mouth, eyes), nested symbols, pivot/registration points.
5. For each part: Properties → Single Frame, open Frame Picker, pin it, scrub bank to see all poses/angles available. Inventory missing angles — those must be drawn, not generated by rotation.
6. Pose keyframes on main timeline; step frame numbers for turn; flop whole character (scale X -100%) for opposite facing; rotate parts in plane around pivots for gesture.
7. Reuse cycles (walk/run) from library; swap mouth bank per dialogue; composite in After Effects if following original Foster's/Gumball pipeline.
8. Export video from Animate/AE. SWF export is legacy.

## 9. What this means for Cape Jones full rig [INFERRED recommendations]

- Build pose banks, not a fake 360 dial: head angles (front, 3/4 L/R, profile L/R, back 3/4, back), torso angles, hand bank, mouth bank, eye bank — each a graphic-symbol-style bank with consistent pivots/registration, whether implemented in Animate, Harmony, Tahoma2D, or Blender GP.
- Flop is legitimate and studio-used (`FLOPPED` symbol in leak) — draw one side well, flop for other, fix asymmetric details (cape clasp, hair part, pattern) with variant frames where flop would break identity.
- Master turn control, if wanted, is just a controller stepping all part banks in sync (Harmony master controller / EDAP TransPoser / Blender driver). It creates no new angles.
- Existing Cape Jones boards/rig drawings are the bank source material; missing angles are new drawings in same style, cleaned up — not mesh-warped front views, not 3D rotation.
- Tool choice: Animate = closest to Foster's/Gumball native, fastest to study leaked structure; Harmony = best master-controller 360 system, paid, rebuild; Tahoma2D/Blender = free, rebuild, more manual bank management. No tool opens a FLA rig and auto-activates a turn that wasn't drawn.

## 10. Sources index (all URLs used)

Leak: cartoonbrew, people, gadgetreview, dexerto, threatcluster, teiss, cosmicbook, youtube mupNfk0BJjY, youtube jLqyrobTrKY, instagram DgOI0SEPLHg (Anais leak in Animate)
Foster's production: wikipedia Foster's, daryltheprof blogspot, awn.com, blog.pinkandaint.com (2)
Gumball production/fan rigs: animationmagazine.net, instagram DFZmn-Bvn-q, instagram DN2oFUlZHkV, patreon kemianimation
Animate: adobe.com/learn frame picker, community.adobe.com frame picker (2), skillshare poses, schoolofmotion symbols, teachmecone, afadecal weebly, blog.adobe.com Animate rename
EDAP: flash-powertools.com/kineflex, flash-powertools v7, community.adobe EDAP recommendation
Harmony: docs.toonboom.com swap (3), helpcentre.toonboom.com, toonboom.com juhas, gumroad Zoe rig
JPEXS: allowflash.net, softfolders.com, tabgamer.com
Tahoma2D: tahoma2d.readthedocs.io, opentoonz.net, fossforthat.com
Blender: blenderartists.org GP rigging/art switching, github grease-pencil reference

Full URLs inline at each claim above — copy from there, do not reconstruct.
