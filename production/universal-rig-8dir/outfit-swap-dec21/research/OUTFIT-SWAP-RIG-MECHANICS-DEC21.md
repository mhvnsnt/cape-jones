# Interchangeable outfits on a real Gumball/Foster's-style 2D rig — mechanics
## Same rig change clothes, or different rigs per outfit?

Date: 2026-12-21 (owner order 23:04 CST). Research only, NOT APPROVED,
not landed to GitHub (parent lands combined).
Study-only absolute: mechanics / structure / naming only from held study
files. No leaked art, names, logos or dialogue into production; studied
characters are genericized as CHAR below. Cape Jones design in §9 is built
on Cape Jones' own approved material and registry.

Labels on every claim:
- **[SOURCED-HELD]** = measured/read in a held file named in §2.
- **[SOURCED-WEB]** = public source, URL given.
- **[INFERRED]** = mechanical consequence of sourced facts, not directly
  observed. This is where outfit logic mostly lives, because neither held
  rig was parsed in a costume-change state (see NOT FOUND, §10).
- **[NOT FOUND]** = searched/parsed, no direct evidence. Do not treat as fact.

---

## 1. The direct answer, plain

**Same master rig. Same library. Different part banks per outfit — not a
different rig per outfit, and not one drawing recolored.**

Mechanically, a high-standard 2D puppet is not a body you dress. It is a
fixed stack of slots (front arm, headcomp, body, behind arm, legs…), and
every slot holds a bank of pre-drawn poses the animator scrubs by frame
number [SOURCED-HELD]. An outfit change means: **for every slot the garment
touches, swap in a different bank (or a different labeled range/layer set
inside the bank) whose drawings wear the new clothes, drawn on the exact
same pivots, same scale, same z-slot, same pose numbering.** Slots the
garment doesn't touch (mouth, eyes, hands usually) keep the identical bank,
so lip-sync, expressions and hand poses carry over untouched [INFERRED
from the bank architecture, §3–§4; same principle stated outright in
Spine's skins system, SOURCED-WEB §5].

Three consequences that decide everything else:

1. **Clothes are not a layer you put over a finished body, except for small
   add-ons.** A jacket/sleeve/skirt changes the silhouette and coverage of
   the torso, pelvis and limb drawings themselves, so the garment is baked
   into those parts' drawings [SOURCED-HELD: garment pieces are named body
   parts — jacket front/back, hood front/back/top, skirt, dress — §4].
   Only badge/accessory-class items ride as an extra layer inside a part
   bank [SOURCED-HELD: `Badge`/`Body_Skirt` layers inside a scene bodycomp,
   `ACCESSORIES`/`PROPS` layers inside arm banks, §4].
2. **The cost of an outfit is per-slot × per-pose × per-angle.** Every pose
   in every touched bank needs a clothed twin, and every drawn view
   (fv/34/sv/34bv/bv; for Cape Jones 8 yaw × 5 pitch = 40 cells) needs its
   own set. There is no shortcut where one outfit drawing rotates into the
   other angles — turning is drawing substitution, so clothes must be
   substituted too [SOURCED-HELD §3; INFERRED cost math §7].
3. **A whole separate puppet/version is justified only when the body under
   the clothes changes** — proportion, age, form, or a state that breaks
   the slot stack (the held stock file's separate FLOPPED state puppet is
   the precedent [SOURCED-HELD]). Garment-only change on the same body =
   outfit banks on the same rig. A one-scene outfit that will never recur
   = scene-variant banks, kept out of stock [SOURCED-HELD stock/scene
   split, §4]. Decision table in §8.

So the honest one-liner for the owner: **one rig per character per body;
one outfit bank-set per outfit; scene copies diverge for one-off clothes;
new puppet only for a new body/state.**

---

## 2. Evidence base actually read

Held (primary, read in full this session):
- `~/workspace/cape-clean-fla-giga-dec20/study/GIGA-STUDY-FINDINGS.md`
  (254 lines) + its `fla-names-unique.txt` / `fla-utf16-strings.txt`
  (garment-name greps) + Chowder `cn-gigaleak-chowder-RESEARCH.md`.
- `~/workspace/cape-studio-giga-actual-dec21/findings/GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md`
  (271 lines) + `structural.json` (per-symbol/layer structure, 3 parsed
  FLAs — re-queried this session for COSTUME/garment layers),
  `foster-taxonomy.json`.
- `~/workspace/cape-production-study-dec21/report/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md` (284 lines).
- `~/workspace/cape-full-rig-dec21/giga-reverse-engineering.md` (417 lines)
  + `research-videos-tools.md` (160 lines) + `character-rig-inventory.md/.json`
  (outfit-bank status lines).
- `~/workspace/cape-source-rig-room-dec21/REPORT-SOURCE-RIGS-SETTINGS-DEC21.md`
  + `rig-360-manifest.json` (40-cell dial, sandwich z-order, outfit slot spec).
- `~/workspace/cape-studio-dec21/studio/STUDIO-PIPELINE.md`,
  `studio/library/characters/README.md`, `studio/library/library-index.json`
  (28 entries; dancers outfit/pattern entries read verbatim).

Web (this session, §5): Adobe Animate symbols/Frame Picker/Swap Symbol,
Toon Boom Harmony drawing substitutions + pegs, Tahoma2D levels/Xsheet,
Spine skins (the one system that documents outfit-swap as a first-class
feature), plus the URLs already verified in `research-videos-tools.md`.

Known measured facts from the tasking were verified against the held
files, not assumed: graphic-symbol banks scrubbed by parent
(Single Frame/firstFrame), ~0 tweens, 15-layer sandwich, mouth 280f/133
labels, eyes 445f mask-over-pupils, headcomp 309f, arm ~90f, pivots at
joint, Foster's `st-` taxonomy 397 names / view tokens fv/34/sv/34bv/bv /
hand bank 59 numbers, Gumball stock puppet vs scene files, stock/scene
hard split — all confirmed in the two Giga findings files [SOURCED-HELD].

---

## 3. The machine an outfit has to fit into [SOURCED-HELD]

This is the fixed frame; outfit banks are parts that plug into it.

- **No tweens, keyframed swaps.** Stock puppet 1,760 keyframes, 0 motion
  tweens, 0 shape tweens; two scene files 2,082 / 3,562 keyframes, only
  10 two-frame pupil shape tweens total. Easing is hand spacing.
  (GIGA-ACTUAL §1; reverse-engineering §1.)
- **100% graphic symbols = pose banks.** Stock 61/61 graphic, scenes
  36/36 and 49+1. A graphic symbol's timeline is scrubbed by the parent:
  parent keyframe sets loop mode + `firstFrame` to pick the pose.
  Single-frame instances 72–92%; swap targets reach firstFrame 230.
  Nesting depth ≤5: puppet > headcomp > part bank > drawn shape.
  (GIGA-ACTUAL §2.)
- **15-layer sandwich puppet (stock 3/4, 95f, 13 pose labels):**
  POSES_LABELS / overlay (OL) / ROUGH_POSES guide / R_LEG_FRONT /
  L_LEG_FRONT / L_ARM_FRONT / HIDE_NECK patch / HEADCOMP / BODYCOMP /
  L_ARM_BEHIND / L_LEG / L_LEG / R_LEG / R_ARM / TAIL.
  Same limb symbol instanced FRONT (above body) and BEHIND (below body);
  animator keys which shows. Layer order IS the occlusion system.
  Front/back view puppets are shallower single-frame assemblies
  (10/1f, 9/1f, 8/1f) in the same sandwich order. (GIGA-ACTUAL §3.)
- **Headcomp expression machine:** 309f, mouth/eyes/head/ears as separate
  swap layers. Mouth bank 280f/133 labels (10 category spans + 123
  per-frame labels; cheek/muzzle/mouth drawn layers co-keyframed per
  pose). Eyes bank 445f, pupils masked by eye-white layer above them,
  brows/lines separate. Arm bank ~90f (24 standard shapes first, then
  labeled specials). Body 11f, leg 10f, tail 7f step banks. Every bank
  carries its own label index inside the symbol. (GIGA-ACTUAL §4.)
- **Pivots at the joint, never center.** Part origin = joint/top-left,
  art in the positive quadrant (body median origin (0.002, 0.000), legs
  y=0.000, arm origin at shoulder). FRONT_PART segment variants keep the
  pivot above the art (normalized y −0.625/−0.679): registration is
  joint-true, not bbox-true — cropping a part must never move its pivot.
  Explicit transformationPoint on 100% of instances (1,658/1,658).
  Rotation common (39–57% of instances), skew rare (run cycle only),
  median scale 1.0, character scaled 0.5×–3.2× per shot.
  (GIGA-ACTUAL §5.)
- **Every angle is its own drawn part set.** Foster's five views
  fv/34/sv/34bv/bv (view-token totals 34:172, bv:82, sv:67, fv:63 — 3/4
  dominant); Gumball stock folders per view incl. FRONTVIEW / BACKVIEW /
  FLOPPED. A turn is sequencing substitutions across view sets on shared
  pivots, never a flip of a front piece called 3/4, never 3D rotation.
  (GIGA-STUDY §4; production study §1.3; rig-room report.)
- **Stock vs scene hard split.** Foster's: 397 unique `st-` stock names
  vs 145 scene-coded (`cNNNsNNN`) strings across 13 scene codes, same
  file. Gumball: stock puppet FLAs (versioned) vs scene FLAs
  (episode/scene/stage/version/initials); scene files pull the character
  folder in whole and scene copies then diverge (puppet copies
  249/184/160f vs stock 95f). Scene fixes never overwrite stock.
  (GIGA-ACTUAL §6/§8; production study §2.2.)
- **Scene file is a rack:** audio stream / framecounter / fieldguide /
  one puppet instance per character (acting keyframed inside the puppet)
  / BG plate / hidden layout. The outfit therefore lives inside the
  puppet copy in the scene file, not on the main timeline.
  (GIGA-ACTUAL §6.)

---

## 4. Costume-specific evidence actually in the held files [SOURCED-HELD]

No held file shows a character mid-costume-change with both outfits
parsed side by side (§10). What is directly observed:

1. **A `COSTUME` library folder exists in one parsed scene file** —
   `Scene atributes/COSTUME`, sibling of CHARACTERS / BACKGROUNDS / FX /
   PROPS / VIDEO AND SOUNDS (structural.json, scene Clean small;
   GIGA-ACTUAL §6). Re-queried this session: **zero symbols live under it
   in the parsed file** — the folder is part of the scene template
   taxonomy, empty in this scene. Reading: costume material has a named
   home in the scene library, separate from the character folder
   [SOURCED-HELD folder; INFERRED purpose].
2. **Garment layers baked inside part banks in a scene copy.** Scene
   v023 bodycomp (11f) layers: `Badge` / `Body_Skirt` / `NOTES` — where
   stock bodycomp is just `BODY` / `NOTES`. Run-cycle comps carry
   `Skirt over` / `Skirt` / `rough skirt` layers and a badge layer.
   Small-scene arm bank carries an `ACCESSORIES` layer; stock arm banks
   carry `PROPS` layers. (structural.json, re-queried this session.)
   Reading: in scene copies, the worn garment is drawn as layers inside
   the body/arm banks, co-keyframed with the part poses — the same
   co-keyframed-sub-layer pattern as the mouth bank's
   cheek/muzzle/mouth layers [INFERRED from the two observations].
3. **Garments are named body parts in the Foster's taxonomy**, segmented
   exactly like anatomy: jacket 35 names / hood 36, split
   front/back/top (jacket-front, jacket-back, hood-front, hood-back,
   hood-top, left/right jacket); dress/skirt 20 (skirt-front, skirt);
   shoe 21 incl. shoe tongue; hair 101–102, the biggest family, split
   front/back/crown/spikes/strands/bangs; neck 19 incl. pose variants;
   pelvis/torso/tummy/belly separate. Both stock (`STCK-…-RIGHTJACKET`,
   `STCK-…-hood-front`, `STCK-…-HAIRCLIP`) and scene-coded
   (`cNNNsNNN-CHAR-34-SKIRT`, `…-jacket-hood-front-34`, `…-dress`)
   garment pieces exist. (GIGA-STUDY §4; GIGA-ACTUAL §8; fla-names greps
   this session, genericized here.) Reading: the default outfit's
   jacket/hood/skirt ARE stock parts of the puppet — there is no naked
   base body underneath in the stock set; a different outfit means
   different jacket/skirt/arm/leg part drawings in the same slots
   [INFERRED, strongly supported].
4. **A special outfit lived as its own external reuse file.** The
   Foster's FLA references a `Reuse\…\c023s174-CHAR BENDY ARMS dinner
   outfit.fla` (fla-utf16-strings.txt, 4 occurrences) — a scene-coded
   outfit variant file, in a Reuse folder, pulled into scenes by
   reference, alongside separate library FLAs for mouths/teeth/hands/
   shoes. (GIGA-STUDY §4: libraries are separate files the scene pulls
   from.) Reading: a one-episode outfit = a scene-coded variant pack,
   not a stock change and not a new character rig [INFERRED].
5. **State change = separate puppet folder, same file.** Stock puppet
   contains a FLOPPED state puppet (9 layers/1f, own headcomp/body/limb
   set) beside the 3/4, front and back puppets. (GIGA-ACTUAL §3;
   production study §2.2.) Reading: when the body's state breaks the
   normal slot stack, the studio answer is a sibling puppet assembly in
   the same library — still not a separate character [INFERRED
   generalization].
6. **Alternate builds kept in-comp, switched off.** Headcomp contains a
   separated-eyes alternate build as a hidden guide folder (48–54 kf per
   layer, never renders). (GIGA-ACTUAL §4.) Reading: the file format's
   native way to hold "the other version of this part" is a parallel
   layer set inside the same comp [INFERRED application to outfits].
7. **Front/back occlusion pairs for clothing**, same as limbs: arm
   front/back, leg front/back, hair back, hood back, jacket back —
   far-side garment pieces behind torso, near-side in front.
   (GIGA-STUDY §4.) Joint gaps covered by named patches: arm line patch,
   knee patch, **sleeve fold patch**, arm crease; HIDE_NECK patch layer
   in the puppet. Line/color/fill are separate named pieces; pupils
   masked. (GIGA-STUDY §4; GIGA-ACTUAL §3.)
8. **Final color before animation** (Foster's rule): animators need final
   color up front or work gets re-animated. An outfit is therefore
   designed, colored and locked as library material before scenes use
   it, not improvised per shot. (Production study §1.9/§3.)
9. **Pose banks with colour/outline variants** in the licensing guide
   (core poses in colour / black & white / spot colors) — the publishing
   echo of one master, named variants, never eyeballed recolors.
   (GIGA-STUDY §3; production study §2.3.) A pure recolor outfit is the
   one case that needs no new drawings — variant of the same bank
   [INFERRED].

Cape Jones' own registry already states the same architecture:
"outfits are swap comps on the golden/only rigs, per view"
(`stock-dancers-outfit-rigs-v001`, APPROVED), "outfit swaps into approved
slots same scale/peg/z; Chowder pattern screen-space separate layer"
(rig-360-manifest.json), outfit bank index as a registry dial beside
view/eye/mouth/hand (rig-room report) — but outfit banks are **OWED as
files for all 8 characters** in checked packs; spec only, dancers'
approved outfit rigs excepted (character-rig-inventory.md).
[SOURCED-HELD]

---

## 5. Public-web corroboration (tool mechanics)

- **Adobe Animate (the native tool):** graphic symbol = own timeline,
  each keyframe a drawing/pose; parent sets Single Frame + First Frame;
  Frame Picker shows existing frames, clicking creates the keyframe.
  Swap Symbol replaces a whole symbol instance with another library
  symbol at a keyframe — whole-symbol substitution vs frame-inside-symbol
  substitution are the two outfit mechanisms (swap the arm bank symbol,
  or scrub to the outfit's frame range inside it).
  https://www.adobe.com/learn/animate/web/graphic-symbol-frame-picker
  https://helpx.adobe.com/animate/desktop/multimedia-and-video/symbols.html
  https://teachmecone.com/multimedia-production-adobe-animate/mm-class-07/
  (first two via research-videos-tools.md §3; helpx/teachmecone this session)
- **Animate outfit practice, stated plainly** (Adobe community): "make a
  symbol for the body with different parts on separate layers. Each
  outfit could be in a different symbol, so you could swap it out."
  https://community.adobe.com/questions-652/reusing-a-character-with-different-clothes-821564
  [SOURCED-WEB, practitioner answer, low authority but exactly on point]
- **Toon Boom Harmony (not Gumball/Foster's native — production study
  §1.1):** each layer has a pool of drawings (element); which drawing
  shows = exposure; swap via Drawing Picker / Library slider / Timeline
  parameter; `[`/`]` cycle. Pegs carry transform/pivot separately from
  drawings, so swapping the drawing under a peg keeps the animation and
  pivot — the cleanest formal version of "same rig, new clothes."
  https://docs.toonboom.com/help/harmony-24/premium/cut-out-animation/about-swap-drawing.html
  https://docs.toonboom.com/help/harmony-22/premium/getting-started/character-building.html
  https://helpcentre.toonboom.com/hc/en-ca/articles/44835394414995-How-do-I-add-a-substitution-drawing-while-animating-a-rig
  [SOURCED-WEB]
- **Tahoma2D/OpenToonz:** level = numbered drawing bank, Xsheet column =
  part slot, cell = which drawing shows; Skeleton tool = cutout
  hierarchy; sub-Xsheet = nested rig. An outfit = alternate drawings in
  the part levels (or alternate levels swapped into the same columns),
  same Xsheet timing.
  https://tahoma2d.readthedocs.io/en/stable/_sources/drawing_animation_levels.rst.txt
  https://tahoma2d.readthedocs.io/en/latest/create_animations_using_plastic_tool.html
  [SOURCED-WEB]
- **Spine skins — outfit swap as a designed feature** (game-standard
  statement of the principle): "Skins allow a skeleton's animations to be
  reused with different sets of attachments. Skins can be used for simple
  outfit swaps…" Animations key skin *placeholders* in slots, not
  specific attachments, so any skin fills the same slots and every
  animation works in every outfit. A skin may also carry its own extra
  bones/constraints (e.g. a cape only one outfit has), active only when
  worn. https://esotericsoftware.com/spine-skins [SOURCED-WEB]
  Limit stated by practitioners: skin swaps images; bones, timing and
  overall body shape are shared — same-size knight/mage share a rig,
  knight/spider cannot. Joints must sit in the same place in every skin
  or the limb bends in the wrong spot; same layer names in every skin
  are how parts land in the right slot.
  http://digiclawstudio.com/blog/spine-skins-one-rig-many-characters/
  [SOURCED-WEB, practitioner]
- **Character Animator swap sets** (same idea, trigger-based): each
  outfit a layer inside each body-part group (torso group opens into
  outfit torso art, right-leg group into outfit right-leg art), rigged
  once, triggered. https://community.adobe.com/questions-571/can-someone-help-guide-me-towards-how-to-set-my-puppets-up-think-i-ve-over-complicated-things-253359
  [SOURCED-WEB, practitioner]

No public source found describing Gumball/Foster's costume-change
procedure specifically [NOT FOUND]; the held-file evidence in §4 is the
primary record, and the tool docs above supply the named mechanisms.

---

## 6. What actually changes, slot by slot [INFERRED mechanics on SOURCED-HELD structure]

Rule: **a slot needs an outfit bank iff the garment changes that slot's
silhouette, coverage, or occlusion. Otherwise the bank is shared.**

| Slot (sandwich position) | Garment touches it when… | What is redrawn |
|---|---|---|
| Torso/bodycomp | always (top, dress, jacket, bare chest) | whole body bank: torso shape, neckline, hem, belly/pelvis split; badge/logo as extra layer inside bank (§4.2) |
| Pelvis/hips | skirt, pants waist, dress, belt | pelvis piece + hem overlap order (pelvis/belt over hem in Cape z-order) |
| Upper arm L/R (front + behind) | sleeve length/coverage changes | arm bank drawings: sleeved vs bare arm are different drawings, same shoulder pivot; sleeve fold patch at elbow |
| Forearm L/R | long sleeve, cuff, glove, bare | forearm drawings; wrist pivot unchanged so hand bank still fits |
| Hands | gloves only | otherwise SHARED — hand bank (59-number library) untouched |
| Thigh/shin L/R (front + base) | pants vs shorts vs skirt vs bare legs | leg bank drawings; knee patch; skirt needs its own front/back pieces over thighs |
| Feet/shoes | footwear change | shoe pieces (own library in Foster's), ankle pivot unchanged |
| Neck + HIDE_NECK patch | collar, hood, scarf, neckline height | patch shape redrawn per outfit — the patch is garment-specific, it covers the head/body join the collar now frames |
| Headcomp (head/eyes/mouth/ears) | almost never | SHARED — expression machine carries over; this is the payoff of the architecture |
| Hair front/back/crown | hat, hood up, hairstyle change | hair comp variant; hood is a garment piece (front/back/top), hair under it reduced/hidden; hat = new piece in hair slot, same head pivot |
| Cape/cloth remainder (bottom layer; top layer on back angles) | cape on/off, coat tails, dress train | cloth comp per outfit; on back views it must still cover the back (GIGA-STUDY §6.6) |
| Overlay (OL) layer | shot-specific | scene fixes only, never stock outfit art |

Coverage/silhouette cases, mechanically:
- **Sleeves/pants vs bare limbs:** not an overlay. The limb drawing
  itself is the clothed limb (jacket arm, pants leg). Bare-limb bank and
  sleeved bank are parallel banks, frame-aligned (§7). Skin showing
  below a short sleeve is drawn in the arm piece, with the sleeve hem
  line in the drawing. [INFERRED from §4.3]
- **Skirt/dress:** adds pieces that don't exist in pants outfit — skirt
  front (over thighs, below pelvis), skirt back (behind legs), and in
  motion, skirt layers inside cycle comps (`Skirt over`/`Skirt` in run
  comps, §4.2). Legs under a skirt still animate from the leg banks;
  the skirt occludes the thigh tops. Sitting/laying poses need skirt
  variants per pose (laying-state is its own 53-name family, §4.3).
- **Open jacket / layers:** jacket front pieces left/right of an inner
  torso piece (LEFTjacket/RIGHTjacket names, §4.3) — three co-keyframed
  layers in bodycomp, like mouth's cheek/muzzle/mouth.
- **Hood up vs down:** hood-back piece always present behind head/neck;
  hood-up swaps hair-front for hood-front+top and shrinks hair. Two
  states of one outfit = two ranges in the hair/hood banks, not two rigs.
- **Patterned fabric:** pattern is NOT painted into each drawing.
  Chowder rule: fill layer locked, character shape is a moving matte
  over it; pattern identity/scale fixed per character, keyed per
  character/episode (chowder RESEARCH.md; GIGA-STUDY §5/§6.9). For Cape
  Jones dancers this is already law: pattern as separate screen-space
  layer, identity-locked, never texture glued to cloth
  (rig-360-manifest.json; library index `stock-chowder-pattern-effect-v001`).
  Mechanically: outfit bank drawings carry the garment *shape* (matte);
  the pattern layer sits in the same slot, masked by that shape, and
  does not deform with pose swaps. Note: the Velvet index entry's
  wording ("pattern moves with the body like a moving matte, never
  static fill") vs the Chowder entry ("locked to screen/identity") —
  same intent (identity-locked, not cloth-glued), opposite-sounding
  words; §9 fixes one definition so agents stop re-litigating it.
- **Recolor only:** same drawings, named colour variant (guide's
  colour/B&W/spot variants, §4.9). Cheapest outfit; still versioned.

---

## 7. How pivots, registration, z-order and angles stay locked

**Registration contract** [SOURCED-HELD pivots §3; INFERRED outfit terms]:
every outfit drawing in a slot is authored in the slot's own coordinate
frame — origin at the joint (shoulder/elbow/hip/knee/neck/ankle/wrist),
art in the positive quadrant, same px-per-head-height scale as the
turnaround master, explicit transformation point on every instance.
A sleeved arm may be *wider* than the bare arm (silhouette grows) but
the shoulder origin, elbow point and wrist point sit at identical
coordinates, so parent rotation, front/behind instancing and the shared
hand bank all still line up. Front-segment variants keep pivot-above-art.
Gate: |origin − joint| > ~0.03 normalized fails (reverse-engineering §5).

**Frame-aligned twin banks — the addressing answer** [INFERRED design,
precedents SOURCED]: pose and outfit are two independent axes, but a
bank is one-dimensional (frame number). Three real solutions, in order
of quality:
1. **Parallel banks, same frame numbers (recommended).** Outfit = a
   second symbol/level for the slot whose frame N is the same pose as
   frame N of the default bank. Animator keys are unchanged; changing
   outfit = Swap Symbol (Animate) / swap level (Tahoma) / change skin
   (Spine placeholder) at the slot. Animation authored once plays in
   every outfit. This is Spine's placeholder principle and the
   Character Animator swap-set principle (§5), and matches the held
   alternate-build-in-comp pattern (§4.6) moved to bank level.
2. **Labeled ranges inside one bank.** Outfit B poses appended after
   outfit A with category label spans (mouth bank already partitions
   280f into 10 labeled categories). Works, but every keyframe's
   firstFrame must be offset per outfit — animation does not transfer
   by swapping one value; error-prone. Acceptable for small banks
   (body 11f, leg 10f), bad for arm 90f.
3. **Garment layers inside the bank, co-keyframed** (observed in scene
   copies, §4.2): bodycomp gains Badge/Body_Skirt layers keyframed with
   the body poses. Right for add-ons and one-scene outfits; wrong as
   the stock system, because silhouette-changing garments can't be a
   layer over the wrong body shape, and every scene copy would carry
   its own divergent garment layers (exactly the divergence measured:
   scene puppets 249/184/160f vs stock 95f).

**Z-order:** outfit pieces inherit the slot's sandwich position; they do
not get new z values. Front arm (clothed) still above body, behind arm
still below; skirt-front above thighs but below front arms; cape/cloth
bottom layer except back angles where cape is top. If an outfit needs a
piece in a position the sandwich doesn't have (e.g. coat tails behind
legs but in front of cape), that is a sandwich change = rig version,
not an outfit (§8). [INFERRED on SOURCED-HELD sandwich]

**Angles — the multiplication nobody can shortcut:** each view is its
own part set, so an outfit bank-set exists per view. Foster's 5 views;
Cape Jones 8 yaw × 5 pitch = 40 cells, canonical height 1400, baseline
1460, similarity-only normalization, master dial swaps whole
body+head+shoulders+cape part-set per cell on locked pivots
(rig-360-manifest.json) [SOURCED-HELD]. Outfit dial is orthogonal to
view dial: cell (yaw, pitch) × outfit × pose must all exist for the
slots the garment touches. Honest cost shape [INFERRED arithmetic]:
touched slots (~6–10) × poses per bank (body 11, leg 10, arm up to 90
for a hero) × views actually used. A full 40-cell outfit for a hero
character is a bank-set comparable to building the character's body
again — which is why real productions (a) keep default outfits in stock,
(b) build special outfits scene-coded for the views/poses that episode
actually uses (§4.4 dinner-outfit file), and (c) promote to stock only
what recurs. Partial coverage is legitimate if labeled: outfit exists
for fv/34/sv only = scene variant, never silently flipped into bv.

**Turns in outfit:** sequencing view cells with the outfit banks loaded
reads as the clothed character turning — substitution all the way down,
2D is 2D. Head-only turn on a static clothed body still fails; whole
part-set swaps per cell (manifest law).

---

## 8. Naming, versioning, and when a separate puppet is justified

**Naming** [SOURCED-HELD grammars §3; INFERRED outfit extension]:
- Stock outfit banks: `stock-<char>-<view>-<part>-<side>-<outfit>-vNNN`
  (extends the studio gate grammar `stock-<thing>-<view/kind>-<part>-<side>-vNNN`;
  Foster's precedent: stock garment pieces named as parts, §4.3).
- Scene outfit: `CJ-EP##-SC###-<stage>-vNNN` on the scene side, or a
  scene-coded outfit pack folder (dinner-outfit precedent, §4.4) —
  never overwriting stock, promoted to stock only on owner approval as
  a new version, old version SUPERSEDED.
- Bank-internal: category label spans per outfit range if ranges are
  used; retired pose numbers stay empty (hand bank gaps 2,3,23,62–69 —
  never renumber, scene keys address poses by number).
- Banned, measured in their files: Layer N, Symbol N, copy, (N)
  duplicates, duplicate layer names, personal paths.

**Decision table** [INFERRED, precedents cited]:

| Change | Answer | Precedent |
|---|---|---|
| Recolor / pattern swap, same shapes | colour/pattern variant of same banks | guide variants §4.9; Chowder matte §6 |
| Garment-only, same body, recurring | outfit bank-set on same rig, stock | jacket/hood/skirt as stock parts §4.3; dancers outfit rigs APPROVED |
| Garment-only, one episode/scene | scene-coded outfit pack / garment layers in scene puppet copy | dinner-outfit reuse file §4.4; Badge/Body_Skirt §4.2; COSTUME folder §4.1 |
| Add-on (badge, hat, accessory, prop in hand) | extra layer/piece in existing slot | ACCESSORIES/PROPS layers §4.2; hairclip stock piece §4.3 |
| Hood up/down, jacket open/closed | state ranges in the touched banks | hood front/back/top pieces §4.3 [INFERRED] |
| Silhouette change that breaks sandwich (huge coat, wings, train needing new z) | rig version: sandwich extended, banks re-registered | sandwich is the occlusion system §3 [INFERRED] |
| Proportion/age/form change (child version, transformed, different body) | separate puppet assembly, same library | FLOPPED state puppet §4.5; Spine knight/spider limit §5 |
| Different character, same proportions | may share slot/pivot spec, own banks — never share drawings | hand/mouth libraries shared as *libraries*, bodies per character §3 [INFERRED] |

---

## 9. Concrete design for Cape Jones studio/ + timeline-projects/

Maps onto the existing system (STUDIO-PIPELINE.md stock/scene law,
library-index.json, rig-360-manifest.json dials). Design only — nothing
here approves or replaces an approved rig; outfit banks are currently
OWED as files (§4), dancers' approved outfit rigs are the working model.

**9.1 Library layout** (stock side, `studio/library/characters/<char>/`):
```
turnaround master (locked scale, px-per-head labeled)
rig/            view puppets fv/34/sv/34bv/bv (+ spherical-40 cells)
banks/default/  body, pelvis, arm-l/r, forearm-l/r, leg-l/r, shoe-l/r,
                neck-hide, hair-front/back, cape/cloth   <- frame-aligned
banks/shared/   headcomp, mouth, eyes, hands-l/r   <- outfit-independent
outfits/<outfit-id>/
                ONLY the touched slots, same filenames/frame numbers
                as banks/default/  (missing slot = fall back to default)
                pattern/  matte shapes + identity-locked pattern layer
                outfit.json  slots touched, views/cells covered,
                             status APPROVED/NOT APPROVED/SUPERSEDED
```
Index entry per outfit in library-index.json beside
`stock-dancers-outfit-rigs-v001`; layout packs call
`stock-<char>-outfit-<id>-vNNN` + view, exactly as the Ep1 layout pack
already calls the dancers outfit entry.

**9.2 Slot/bank contract** (the gate an outfit must pass):
- Same origin/pivot/scale/z as default slot; origin-at-joint check
  (|origin−joint| ≤ ~0.03, front-segment negative-y excepted).
- Frame N = same pose as default frame N, every touched bank; label
  spans copied; retired numbers stay empty.
- Front + behind instances both clothed (near arm sleeved, far arm
  sleeved); neck-hide patch redrawn for the collar; hair/hood/hat
  resolved per view (back view = hood-back/cape top layer).
- Clean shaped alphas only; line/color/fill separate; pattern = matte
  shape + separate screen/identity-locked pattern layer, scale fixed
  per character. **One definition, locked:** pattern does not travel
  with cloth deformation and is not glued texture; the garment shape
  moves as a matte over the identity-locked pattern (Chowder rule).
  Index wording to be aligned to this sentence when parent lands.
- Coverage declared in outfit.json: which of 40 cells / 5 views exist.
  Missing cell = outfit not callable for that angle; no flip-fill.

**9.3 Scene/timeline use:** scene build (episodes/<ep>/scenes) instances
the stock puppet with outfit bank-set selected per character — in
registry terms one more dial: `outfit: <id>` beside view 0–7 + pitch,
eye/mouth/hand bank index, pivot/scale/z per part (rig-room report
dial list). Timeline-projects edit projects reference scene renders;
an outfit change mid-episode is a new scene build with a different
outfit dial, not an edit to stock. One-off clothes stay scene-side
(COSTUME-folder equivalent: `episodes/<ep>/costume/`), promoted to
`library/…/outfits/` only on owner approval, versioned, superseding
nothing silently.

**9.4 Build order per outfit** (finish-first, snowball): default outfit
banks complete first (they are the rig); then one outfit for the views/
poses the next finished scene actually uses; prove assembled performing
on video, front/side/back eye-check, turn sequence in outfit; owner
verdict; lock into library; next outfit compounds. Never build 40-cell
coverage for an outfit no locked scene calls.

**9.5 Tool doors** (same data, three doors — rig-room report):
Animate graphic symbol + Frame Picker / Swap Symbol; Tahoma2D level per
slot, Xsheet column per slot, outfit = alternate level set; Blender GP
object per slot, Time Offset = bank dial, outfit = alternate GP object
set on same pivots. Registry (project.json + manifest) stays source of
truth; no door owns the outfit definition.

---

## 10. NOT FOUND / honest limits

- No held file parses the same character in two outfits; the COSTUME
  folder in the one parsed scene is empty; Foster's geometry/pivots/
  layer order inside symbols not decoded (binary streams counted only).
  Outfit mechanics above are therefore [INFERRED] from bank/sandwich/
  taxonomy structure + observed garment pieces/layers, not observed
  costume-change keyframes.
- 59 of 62 Gumball rig-release FLAs unparsed; a parsed stock puppet in a
  non-default outfit may exist there. Not downloaded/parsed this session.
- No public production source found describing Gumball/Foster's
  wardrobe procedure; web sources are tool mechanics + practitioner
  practice, labeled as such. Harmony/Spine/Character Animator are
  corroborating systems, not those shows' native pipeline.
- Cape Jones outfit banks (except dancers' approved outfit rigs) are
  spec/owed, not built files; §9 is a design to build to, pending
  owner verdict, and changes no approved rig.

## 11. Sources

Held: GIGA-STUDY-FINDINGS.md; GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md +
structural.json + foster-taxonomy.json; PRODUCTION-STUDY-GUMBALL-FOSTERS-
SMILING-FRIENDS.md; giga-reverse-engineering.md; research-videos-tools.md;
character-rig-inventory.md/.json; REPORT-SOURCE-RIGS-SETTINGS-DEC21.md +
rig-360-manifest.json; STUDIO-PIPELINE.md; library-index.json;
cn-gigaleak-chowder-RESEARCH.md; fla-names-unique.txt /
fla-utf16-strings.txt (garment greps, genericized). Paths in §2.

Web (verbatim URLs inline in §5): adobe.com Frame Picker;
helpx.adobe.com symbols; teachmecone.com MM Class 07;
community.adobe.com outfit/swap-set threads (2);
docs.toonboom.com swap-drawing + character-building;
helpcentre.toonboom.com substitution drawing;
tahoma2d.readthedocs.io levels + Plastic;
esotericsoftware.com/spine-skins;
digiclawstudio.com Spine skins practitioner guide.
