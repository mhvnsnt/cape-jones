# GigaLeak Study Findings — rig / puppet / comp technique only

Date: 2026-12-20 (owner order 23:33 CST). Study-only absolute: technique,
layer structure and naming method only. No art, names, logos, dialogue or
characters from any source below go into Cape Jones production. Cape Jones
pieces are built from Cape Jones' own approved material, organised by the
method rules in §6.

## 1. What is actually held and was actually read

Downloaded this session from `mhvnsnt/cn-gigaleak-gumball` tree via
`gh api -H "Accept: application/vnd.github.raw"`, sizes matching the tree
exactly, text extracted with `pdftotext -layout`:

| File | Bytes | Pages | Extracted text | What it really is |
|---|---|---|---|---|
| `Gumball_Bible_text.pdf` | 11,392,220 | 30 | 353 lines / 20,891 chars | Pitch/show bible: premise, cast, town. OCR-derived text, heavily garbled on image pages. |
| `GUMBALL_GUIDE_2012_HR_text.pdf` | 5,493,889 | 78 | 1,041 lines / 59,052 chars | Licensing/style guide: logo, colour, core poses, patterns, packaging, trademark rules. |
| `COMPGUIDE_CHARACTERS.PDF` | 2,242,511 | 16 | 162 lines / 5,310 chars | The one real production document: character compositing/integration guide (Illustrator CS4, 2010-09-29). |
| `AWG_Colour_Palettes_001.pdf` | 237,673 | 2 | 56 lines / 1,948 chars | Print colour palettes (CMYK/PMS percentages, neon groupings). |

SHA-256: Bible `2626326d…1d9aa8d`, Guide `5bc51cb3…7bcea8`,
CompGuide `1043bf89…8d935`, Palettes `12cdeb7e…488f8c`.

Also read in full: `cn-gigaleak-chowder` `RESEARCH.md`, `KIT-INDEX.md`,
`README.md`, `HANDOFF.md` (downloaded alongside), and the already-held
Gumball/Foster's README + HANDOFF docs in this folder.

Already held before this session: `pds3hx.fla`, 18,385,408 bytes in the
`frankie-rig-fla-v1` release of `mhvnsnt/cn-gigaleak-fosters-home`
(local SHA-256 `2cb5f107…2e31`). Examined here by format ID and string
extraction only (see §4).

NOT downloaded, per order: Gumball S2 rigs release
(`untagged-1676e192ae8c72e95791`) — asset listing only, verified by
`gh release view`: `Gumball_S2_Rigs.zip` 685,983,662 bytes and
`CN-Leaks-001-gumball.zip` 1,709,550,213 bytes. The full 43.52 GB
`gumball-leak-v1` release was not touched. No other Foster's release
(8 more exist) was downloaded.

Smiling Friends: `gh repo list mhvnsnt --limit 500` returns 207 repos;
none matches `smiling` in name or description, and none has `friend` in
the name. **No Smiling Friends repo or material is held. Nothing about
that show's rigs was studied here and nothing below claims otherwise.**

## 2. Headline honest finding

The Gumball PDFs are **not rig-construction documents**. Keyword counts
across all four extracted texts: `rig` (as a word) 0, `puppet` 0,
`turnaround` 0, `model sheet` 0, `naming` 0, `layer` 1 (fog layer, comp
guide), `symbol` 2 (both trademark ©/™, licensing guide), `Flash` 1
("animated flash faces" on 3D characters, comp guide). Anyone expecting
FLA layer/symbol instructions in the Bible or Guide will not find them:
the Bible sells the show, the Guide licenses it, the palettes print it.

The actual rig-construction evidence held is (a) the Foster's `.fla`
symbol/layer naming taxonomy, readable in UTF-16 (§4), and (b) the
Gumball comp guide's integration rules (§3). Chowder contributes a
compositing system, not rigs (§5).

## 3. Gumball comp guide — what it actually says (short exact quotes)

Structure: Part 1 Characters — I 2D, II 3D, III Specific environments,
IV Cast shadows.

- Volume first: "The goal is to connect the characters to their
  environment without altering our perception of their designed volume."
  "It's unfortunately very easy to give them a cardboard or cylindrical
  shape and we want to avoid it."
- Exposure: characters are "designed with pure white and vivid colours";
  "lower their exposure to match the photo"; "the best looking exposure
  was halfway between fully integrated and pure white. It's easy to
  achieve using levels."
- Ambient colour: "this colour will tint the characters depending on
  their environment. Its hue and saturation depend on the background and
  should be tweaked while observing both" — via the same levels, lowering
  channel outputs, lesser gamma changes.
- Feet gradients: help ground contact but give "a cardboard panel look";
  "It shouldn't darken the character too much, and can be used to fake a
  colour bounce from the ground"; under strong sun, do not darken feet.
- Rim-lights: "only be used if there is a strong indication of a
  directional light in the background"; "only affect the colour fills and
  not the black outlines"; "Rim-lights should never be soft otherwise
  they take away from the graphic quality of the characters"; round them
  with "a Gaussian blur then levels" to avoid unexpected details; cut
  them where nearby objects block.
- 3D characters: same levels treatment for "exposure, contrast, white
  temperature (ambient colour) and saturation … to match their
  environment and the key character integration." Per-character exposure/
  colour drift is called out by name and corrected at comp, because
  renders "do not guarantee a good continuity."
- Consistency gate: adjust "to make sure the characters always look the
  same" shot to shot. Also: check 3D renders are not missing their
  animated 2D faces — a 2D-face-on-3D-body integration check.
- Night: lower character gamma to mimic lowered exposure.
- Fog/atmosphere: "apply layer on top of the characters on normal mode
  with varying levels of opacity and the atmosphere's colour."
- Grass: "The character's feet should be masked with a grass brush."
- Cast shadows/reflections: blur "just enough to mimic the shadows
  already present in the background"; horizontal blur fakes perspective;
  shadow gradient is occlusion — "wider for large characters and tighter
  for thin characters"; "shadows should always be coloured by the
  environment ambient colour"; displace shadows on grass; occlusion-only
  shadow gradient "in perspective and exponential towards the centre";
  "All characters should reflect on reflective grounds."

Bible/Guide/palettes, technique-relevant scraps only: the show premise is
2D + 3D animation in a live-action setting (mixed-media by design, each
medium kept itself); the Guide organises character art as named
"core POSES" sets, "also available in black & white and spot colors",
plus outline variants and pre-composed group lock-ups — i.e. a pose bank
with colour/outline variants, the licensing echo of a production pose
library; palettes define each colour with fixed percentage steps
(75%/50%) and grouped colourways, so tints are specified, never eyeballed.

## 4. Foster's `.fla` — what is readable, what the taxonomy proves

Format: `file` = "Composite Document File V2 Document" (OLE compound
file, magic `d0 cf 11 e0`), the pre-XFL binary FLA. ASCII strings are
mostly embedded Photoshop bitmap metadata (2004 dates) — that part is
unreadable noise. **Correction to the working assumption: UTF-16LE
strings are readable and rich.** `strings -e l` yields 7,988 strings;
600 unique generic `Symbol N` names; 912 unique filtered names saved in
`fla-names-unique.txt` beside this file. What strings cannot give:
geometry, pivots/registration points, timeline order, layer stacking
order, tweens. Those need a real FLA parser/Animate — not run here, so
stacking below is inferred from names only and labelled as such.

Naming taxonomy (pattern, character name generalised):
`st-<character>-<view>-<part>-<NNN>` for stock parts (395 of 912 names),
`c<NNN>s<NNN>-<character>-…` for scene-specific variants (145 names),
plus `STCK-…` stock and plain-English layer names. That is a two-tier
library: reusable stock puppet parts vs per-scene redraws, kept apart by
prefix so stock is never overwritten by a scene fix.

View system — every angle is its own drawn part set, never a flip:
`fv` front view (62 names), `34` three-quarter (197), `sv` side view
(67), `34bv` three-quarter back view (52), `bv` back view (81), plus
`3-4`/`3/4` spellings. A referenced source file is a dated turnaround
FLA — the turnaround is the master the part sets are cut from.

Part segmentation (name counts): hair 101 (front/back/crown/spikes/
strands/bangs as separate pieces), hands `hnd` 73 (numbered library
`hnd-004`…`hnd-070`, plus a "Generic Hands" set), arm 59 split
upper/forearm (`bi`/`foar`)/hand with L/R and front/back, body 60,
`comp` 59, leg 41 split top/low with L/R, jacket 35 / hood 36 split
front/back/top, mouth 36, head 27, chin 26, shoe 21 incl. shoe tongue,
neck 19 incl. "Pose A/B - neck", pelvis/torso/tummy/belly separate,
eye/pupil/brow/lash/cheek/nose/ear separate, teeth separate.

Comp (composite) symbols are the rig's joints of assembly: head comp,
mouth comp, eyebrow comp, hair comp, hairback comp, jacket comp, body
comp, chin comp — and emotion is baked into comps: mouth happy comp /
mouth sad comp, chin happy comp / chin sad comp, mouth big happy, mouth
mad. Swap the comp, keep the head. Mouths/teeth/hands/shoes also lived
in their own library FLAs referenced by path, as did a "Reuse" folder —
libraries are separate files the scene file pulls from.

Occlusion is structural, by front/back pairs: arm front/back, leg
front/back, hand front/back, foot front/back, hair back, hood back,
jacket back — far-side pieces sit behind torso, near-side in front
(inferred stacking; the standard sandwich the names exist for).
Line, colour and fill are separate named pieces (`line`, `flash lines`,
`color`, `fill`, `outlines`, `old outlines`), pupils get `Pupil Mask
L/R` + `White L/R` + `Line L/R` (masked eye construction), and joint
gaps are covered by named patches: arm line patch, knee patch lines/
skin, sleeve fold patch, arm crease. Pose banks are numbered series:
arms-crossed 00–17, dance 00–12, body-extra 00–55, laying-down 15–66.

Anti-patterns in the same file, do not copy: hundreds of generic
`Layer 1…135` and `Symbol N` names, inconsistent spellings/case, `copy`
duplicates, personal desktop paths embedded. The taxonomy above is the
method; the mess around it is why clean labelling is a rule, not a hope.

## 5. Chowder repo — research notes only, no archive held

`cn-gigaleak-chowder` holds five markdown files, no releases, no show
files (its HANDOFF says so plainly). `RESEARCH.md` (published sources):
the signature device is static pattern fill — "the fill layer is locked;
the character is a moving matte over it"; "a compositing rule, not a
drawing rule." Plus: pattern/colour keyed per character, one colour
family per location, flat shapes + photographic/collage texture,
shop-window foreground framing. `KIT-INDEX.md` maps those four systems
to native rebuilds under the construction-kit rule. Transferable to Cape
Jones as comp method (§6.9); it contains no rig, layer or FLA evidence.

## 6. Method rules to apply to Cape Jones rigs

1. **Turnaround first, then cut parts.** One approved turnaround per
   character is the master; every FLA/Grease Pencil piece is cut from it
   at one locked scale (same px-per-head-height across all views), so
   pieces swap without rescaling. Label scale on the sheet itself.
2. **Five drawn views, no flips.** Front, three-quarter, side,
   three-quarter back, back — each its own part set (fv/34/sv/34bv/bv
   style codes in Cape Jones' own naming), baked per side; never runtime
   negative scale, never a front piece passed off as three-quarter.
3. **Name every piece** `stock/scene – character – view – part – side –
   variant number`. No `Layer N`, no `Symbol N`, no `copy`. Stock
   library and scene-specific variants in separate folders/prefixes;
   scene fixes never overwrite stock.
4. **Segment at real joints:** head / neck (pose variants) / torso /
   pelvis; upper arm / forearm / hand; thigh / shin / foot; hair front /
   back / crown / strands; clothing front / back / top. Hands and
   mouths are numbered libraries (dozens of hands, mouth set per view
   per emotion incl. teeth), pulled in, not redrawn per shot.
5. **Comps are the swap points:** head comp containing mouth comp,
   eyebrow comp, eye construction (white + masked pupil + line), chin
   variants for happy/sad; hair comp, jacket/cape comp, body comp.
   Emotion = swap comp, not redraw head. In Grease Pencil terms: comp =
   parent object/collection with its own layer stack, overlaid on the
   body rig, pivots at anatomical joints.
6. **Front/back sandwich for occlusion:** far arm/leg/hair/cape pieces
   behind torso, near pieces in front; arms crossing the torso stay on
   the top layer unless purposefully behind. Cape back piece is its own
   comp, top layer covering the back in both three-quarter-back angles.
7. **Line / colour / fill separate layers** in every piece, so comp
   treatments (rim, ambient tint, pattern fill) hit fills only and never
   the outlines. Joint gaps get named patch pieces (crease/patch), not
   stretched art.
8. **Comp integration per the Gumball guide:** match exposure halfway to
   the background plate with levels, ambient-colour tint from the plate,
   rim-light only with a real directional source, hard-edged (blur +
   levels to round), feet gradient only for ground bounce, cast shadow
   blurred to match plate shadows, ambient-coloured, occlusion width by
   character size, fog as a normal-mode opacity layer, feet masked into
   grass/ground. Gate: character looks the same across cuts; no
   cardboard/cylindrical flattening; 2D faces checked present wherever
   2D meets 3D, media never disguised as each other.
9. **Pattern/texture as locked fill:** where a Cape Jones surface uses
   pattern (dancer outfits), fill layer locked, character shape as
   moving matte; pattern scale/identity fixed per character, never
   randomised. One colour family per location; tints from fixed
   percentage steps, specified not eyeballed.
10. **Pose banks are numbered assets:** core poses per character per
    view, with outline/colour variants, catalogued like the Guide's
    core-pose sets — the library an animator picks from instead of
    re-posing from scratch.

## 7. What is NOT readable / NOT held (honest list)

- Gumball S2 rig FLAs: in the 686 MB release zip, **not downloaded**
  (owner order). No Gumball layer/symbol structure has been seen; §3 is
  comp method only. Same for the 43.52 GB full pull and the 1.71 GB
  CN-Leaks-001 zip in the same release.
- Foster's FLA geometry, pivots, timeline/stacking order, tweens: not
  parsed. §4 is naming-taxonomy evidence only; stacking is inference.
  Other Foster's releases (complete/Flash/CNleaks pulls) not downloaded.
- Smiling Friends: no repo, no files, not studied.
- Chowder: no archive, research notes only.
- Bible/Guide image pages: pose/model art is pictures; OCR text is
  garbled there and no proportions were measured from them.
- Nothing in any held document describes Grease Pencil, Blender, or
  Cape Jones' pipeline; §6's GP mapping is application of the method,
  not a quote from a source.
