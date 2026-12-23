# EXPRESSION MEASUREMENT + GENERATION STANDARD — Dec 22, 2026

Owner law (Dec 22): generate every FLA piece going forward like the clean
original sleepy-mouth piece — clean pixels, proper key preserving colors.
Measure EVERYTHING: full units/scale/width/height, eye shape/scale per
expression (eyes get bigger/smaller per expression — that IS the expression),
placement — per character individually. Nothing guessed, ever.

## 1. Units + reference geometry (Cape Jones)
- Head canvas 450×222px. **Face units: 100 units = 96px eye-pair socket
  width; 1 unit = 0.96px.** Units survive resolution changes; px are per-canvas.
- Eye sockets (white): L [193,90,224,102], R [253,90,283,102],
  pair [190,87,286,105], centre (238,96).
- Tan face bbox [194,121,288,203]. Mouth centre (239,154), stern width 52px
  (54.2 units). Brow centre (238,80).
- Defaults: eyes `default-blank` (all-white, NO pupils — pupils expression-only),
  mouths `stern-default`, brows `neutral` (empty/none; scale reference `stern`).
- Full machine table: `assets/banks/expression-measurements.json`
  (per label: canvas, alpha bbox, W×H px+units, aspect, alpha area, fill
  ratio, dark-line px, white bbox, centre, scale vs default, shape notes,
  provenance, placement). Regenerate: `build_expression_measurements.py`.
- Note: mouth pieces are stored placed on 450×222 canvas (bbox = placed size);
  eye/brow pieces native-size (placement scale in bank.json/placement.json).

## 2. What the measurements say (expression = measured size change)
- Eyes (37): width scale 0.98–1.15× default, height 0.63× (heavy-lid, flatter)
  to 1.81× (determined, taller/open). Width stays near socket; HEIGHT carries
  the expression. New eye variants must state target W×H in units before generation.
- Mouths (144): width 0.50–1.12× stern (52px), height 0.40–7.3× (closed line
  to full shout). Open visemes grow down from centre (239,154), not wider past face.
- Brows (16): reference stern 96×10px; raised/surprised sit higher (centre y
  shifts up), angry/furrowed lower+flatter. Record centre-y per label in JSON.
- Sleepy-mouth exemplar: 44×18px = 45.8×18.8 units, 0.85×1.8 vs stern,
  centre exactly (239,154), solid interior, 0 holes.

## 3. Generation spec (every FLA piece, all characters)
1. Identity lock: approved head/figure reference; lock skin tone, line weight,
   CN puppet look; piece-only, no face/head surround for in-face pieces.
2. Sheet: strict grid, one piece/cell, solid magenta #FF00FF, large centred,
   no text/shadow/halo. State target size in face-units in the prompt/spec.
3. Quality gate: drawn dimension (teeth/tongue/interior), not flat procedural;
   regenerate with fix notes; owner verdict on sheets.
4. **Keying: magenta-DOMINANCE key** (key where magenta channel dominates,
   preserve salmon/pink/tan interior colors — the sleepy-mouth lesson: a
   fringe-threshold key ate the tongue and left a skin patch). Edge-only
   decontamination; never recolour interior; NO hand fill/patch painting —
   if keying damages a piece, re-key or regenerate, never paint over.
5. Clean alpha: no black outline/halo around alpha edges of in-face pieces
   (black only where it is the character's actual linework/outer edge);
   alpha-bbox crop, no square crop; audit 0 enclosed transparent holes,
   0 magenta residue.
6. Measured registration: place at documented centre/scale only
   (placement.json); verify placed bbox vs socket/centre; record in bank.json
   with provenance (actual-source / generated-drawn / original-generated).
7. Measure the new piece (build_expression_measurements.py) and add its row
   BEFORE it is used; scale vs default must match the intended expression.

## 4. Per-character template (cast rollout)
For BROTHERMAN, AfroBeatz, Sable, Velvet, Roxie, Pantera, Jerome (+any cast):
measure individually — never copy Cape numbers. Per character record:
head canvas px, eye socket L/R/pair bbox + centre, face bbox, mouth centre +
default width, brow centre, face-unit definition (100 units = that character's
eye-pair socket width), defaults per bank, then full label tables same schema
as expression-measurements.json. Template-derived values labelled derived,
re-measure owed — never passed off as measured (pivot-grid law).

## 5. Measurement tables (Cape Jones, Dec 22)
### eyes (37 labels, default `default-blank`)
| Label | W×H px | W×H units | Scale vs default | Area× | Aspect | Shape notes |
|---|---|---|---|---|---|---|
| default-blank | 98×16 | 102.1×16.7 | 1.0×1.0 | 1.0 | 6.12 | near default size |
| pupils-center | 98×16 | 102.1×16.7 | 1.0×1.0 | 1.0 | 6.12 | PUPILS expression-only |
| pupils-audience | 98×17 | 102.1×17.7 | 1.0×1.062 | 1.003 | 5.76 | PUPILS expression-only |
| look-left | 98×16 | 102.1×16.7 | 1.0×1.0 | 1.006 | 6.12 | near default size |
| look-down | 104×16 | 108.3×16.7 | 1.061×1.0 | 1.036 | 6.5 | wider |
| look-up | 96×16 | 100.0×16.7 | 0.98×1.0 | 1.027 | 6.0 | near default size |
| angry | 99×16 | 103.1×16.7 | 1.01×1.0 | 1.029 | 6.19 | near default size |
| closed | 97×16 | 101.0×16.7 | 0.99×1.0 | 0.852 | 6.06 | near default size |
| sideeye | 101×16 | 105.2×16.7 | 1.031×1.0 | 1.022 | 6.31 | near default size |
| smug-sideeye | 113×15 | 117.7×15.6 | 1.153×0.938 | 0.832 | 7.53 | much wider than default |
| deadpan | 96×17 | 100.0×17.7 | 0.98×1.062 | 1.232 | 5.65 | near default size |
| determined | 96×29 | 100.0×30.2 | 0.98×1.812 | 1.688 | 3.31 | much taller/open |
| focused | 96×16 | 100.0×16.7 | 0.98×1.0 | 0.855 | 6.0 | near default size |
| half-lid | 96×16 | 100.0×16.7 | 0.98×1.0 | 1.057 | 6.0 | near default size |
| happy-arc | 96×18 | 100.0×18.8 | 0.98×1.125 | 0.951 | 5.33 | near default size |
| heavy-lid | 96×10 | 100.0×10.4 | 0.98×0.625 | 0.558 | 9.6 | flatter |
| intrigued | 96×24 | 100.0×25.0 | 0.98×1.5 | 1.36 | 4.0 | much taller/open |
| look-down-left | 96×16 | 100.0×16.7 | 0.98×1.0 | 0.962 | 6.0 | near default size |
| look-down-right | 96×16 | 100.0×16.7 | 0.98×1.0 | 0.953 | 6.0 | near default size |
| look-right | 96×22 | 100.0×22.9 | 0.98×1.375 | 1.199 | 4.36 | taller/open |
| look-up-left | 96×24 | 100.0×25.0 | 0.98×1.5 | 1.39 | 4.0 | much taller/open |
| look-up-right | 96×24 | 100.0×25.0 | 0.98×1.5 | 1.498 | 4.0 | much taller/open |
| pupils-down | 96×19 | 100.0×19.8 | 0.98×1.188 | 1.233 | 5.05 | taller/open; PUPILS expression-only |
| pupils-left | 96×19 | 100.0×19.8 | 0.98×1.188 | 1.233 | 5.05 | taller/open; PUPILS expression-only |
| pupils-right | 96×20 | 100.0×20.8 | 0.98×1.25 | 1.296 | 4.8 | taller/open; PUPILS expression-only |
| pupils-up | 96×20 | 100.0×20.8 | 0.98×1.25 | 1.292 | 4.8 | taller/open; PUPILS expression-only |
| questioning | 96×29 | 100.0×30.2 | 0.98×1.812 | 1.334 | 3.31 | much taller/open |
| sad-droop | 96×22 | 100.0×22.9 | 0.98×1.375 | 1.102 | 4.36 | taller/open |
| sideeye-right | 96×20 | 100.0×20.8 | 0.98×1.25 | 1.286 | 4.8 | taller/open |
| squint | 96×10 | 100.0×10.4 | 0.98×0.625 | 0.594 | 9.6 | flatter |
| straining | 96×17 | 100.0×17.7 | 0.98×1.062 | 0.732 | 5.65 | near default size |
| suspicious-narrow | 96×18 | 100.0×18.8 | 0.98×1.125 | 0.902 | 5.33 | near default size |
| tired | 96×13 | 100.0×13.5 | 0.98×0.812 | 0.928 | 7.38 | flatter |
| wide-fear | 96×25 | 100.0×26.0 | 0.98×1.562 | 1.397 | 3.84 | much taller/open |
| wide-surprised | 96×26 | 100.0×27.1 | 0.98×1.625 | 1.755 | 3.69 | much taller/open |
| wink-left | 96×19 | 100.0×19.8 | 0.98×1.188 | 0.917 | 5.05 | taller/open |
| wink-right | 96×19 | 100.0×19.8 | 0.98×1.188 | 0.912 | 5.05 | taller/open |

### mouths (144 labels, default `stern-default`)
| Label | W×H px | W×H units | Scale vs default | Area× | Aspect | Shape notes |
|---|---|---|---|---|---|---|
| stern-default | 52×10 | 54.2×10.4 | 1.0×1.0 | 1.0 | 5.2 | near default size |
| open | 46×44 | 47.9×45.8 | 0.885×4.4 | 11.568 | 1.05 | narrower; much taller/open |
| shout | 48×68 | 50.0×70.8 | 0.923×6.8 | 18.986 | 0.71 | narrower; much taller/open |
| smile | 56×22 | 58.3×22.9 | 1.077×2.2 | 4.445 | 2.55 | wider; much taller/open |
| teeth | 54×25 | 56.2×26.0 | 1.038×2.5 | 7.562 | 2.16 | much taller/open |
| halfsmile | 50×18 | 52.1×18.8 | 0.962×1.8 | 0.945 | 2.78 | much taller/open |
| viseme-ee | 56×29 | 58.3×30.2 | 1.077×2.9 | 6.719 | 1.93 | wider; much taller/open |
| viseme-eh | 54×25 | 56.2×26.0 | 1.038×2.5 | 7.288 | 2.16 | much taller/open |
| viseme-ah | 46×70 | 47.9×72.9 | 0.885×7.0 | 18.842 | 0.66 | narrower; much taller/open |
| viseme-oh | 32×34 | 33.3×35.4 | 0.615×3.4 | 6.192 | 0.94 | much narrower; much taller/open |
| viseme-oo | 26×33 | 27.1×34.4 | 0.5×3.3 | 1.74 | 0.79 | much narrower; much taller/open |
| viseme-mbp | 52×11 | 54.2×11.5 | 1.0×1.1 | 0.952 | 4.73 | near default size |
| viseme-fv | 50×24 | 52.1×25.0 | 0.962×2.4 | 3.822 | 2.08 | much taller/open |
| viseme-l | 52×34 | 54.2×35.4 | 1.0×3.4 | 7.082 | 1.53 | much taller/open |
| viseme-sz | 54×15 | 56.2×15.6 | 1.038×1.5 | 4.801 | 3.6 | much taller/open |
| viseme-th | 46×37 | 47.9×38.5 | 0.885×3.7 | 9.658 | 1.24 | narrower; much taller/open |
| viseme-r | 44×49 | 45.8×51.0 | 0.846×4.9 | 12.322 | 0.9 | much narrower; much taller/open |
| viseme-w | 26×32 | 27.1×33.3 | 0.5×3.2 | 3.233 | 0.81 | much narrower; much taller/open |
| viseme-gk | 46×65 | 47.9×67.7 | 0.885×6.5 | 17.219 | 0.71 | narrower; much taller/open |
| stern-drawn | 52×8 | 54.2×8.3 | 1.0×0.8 | 0.959 | 6.5 | flatter |
| open-drawn | 46×49 | 47.9×51.0 | 0.885×4.9 | 12.925 | 0.94 | narrower; much taller/open |
| shout-drawn | 46×71 | 47.9×74.0 | 0.885×7.1 | 19.267 | 0.65 | narrower; much taller/open |
| grin | 58×29 | 60.4×30.2 | 1.115×2.9 | 6.925 | 2.0 | wider; much taller/open |
| frown | 50×10 | 52.1×10.4 | 0.962×1.0 | 0.87 | 5.0 | near default size |
| laugh | 56×43 | 58.3×44.8 | 1.077×4.3 | 11.555 | 1.3 | wider; much taller/open |
| worried | 50×9 | 52.1×9.4 | 0.962×0.9 | 0.801 | 5.56 | near default size |
| snarl | 52×30 | 54.2×31.2 | 1.0×3.0 | 6.849 | 1.73 | much taller/open |
| surprised | 34×38 | 35.4×39.6 | 0.654×3.8 | 7.411 | 0.89 | much narrower; much taller/open |
| determined | 52×7 | 54.2×7.3 | 1.0×0.7 | 0.822 | 7.43 | flatter |
| smirk | 52×21 | 54.2×21.9 | 1.0×2.1 | 1.062 | 2.48 | much taller/open |
| yawn | 44×73 | 45.8×76.0 | 0.846×7.3 | 18.616 | 0.6 | much narrower; much taller/open |
| whisper | 46×20 | 47.9×20.8 | 0.885×2.0 | 5.164 | 2.3 | narrower; much taller/open |
| bite-lip | 44×23 | 45.8×24.0 | 0.846×2.3 | 4.212 | 1.91 | much narrower; much taller/open |
| chew | 46×11 | 47.9×11.5 | 0.885×1.1 | 1.726 | 4.18 | narrower |
| contempt | 48×13 | 50.0×13.5 | 0.923×1.3 | 1.233 | 3.69 | narrower; taller/open |
| determined-open | 50×21 | 52.1×21.9 | 0.962×2.1 | 6.342 | 2.38 | much taller/open |
| frown-deep | 52×11 | 54.2×11.5 | 1.0×1.1 | 0.74 | 4.73 | near default size |
| grimace | 56×27 | 58.3×28.1 | 1.077×2.7 | 7.39 | 2.07 | wider; much taller/open |
| grin-small | 48×14 | 50.0×14.6 | 0.923×1.4 | 2.973 | 3.43 | narrower; taller/open |
| grin-wide | 58×27 | 60.4×28.1 | 1.115×2.7 | 9.308 | 2.15 | wider; much taller/open |
| halfsmile-left | 48×14 | 50.0×14.6 | 0.923×1.4 | 0.63 | 3.43 | narrower; taller/open |
| halfsmile-right | 47×13 | 49.0×13.5 | 0.904×1.3 | 0.582 | 3.62 | narrower; taller/open |
| laugh-small | 50×28 | 52.1×29.2 | 0.962×2.8 | 7.377 | 1.79 | much taller/open |
| laugh-wide | 58×37 | 60.4×38.5 | 1.115×3.7 | 12.034 | 1.57 | wider; much taller/open |
| open-small | 38×31 | 39.6×32.3 | 0.731×3.1 | 6.719 | 1.23 | much narrower; much taller/open |
| open-wide | 52×46 | 54.2×47.9 | 1.0×4.6 | 13.39 | 1.13 | much taller/open |
| pout | 32×32 | 33.3×33.3 | 0.615×3.2 | 5.007 | 1.0 | much narrower; much taller/open |
| puff-cheeks | 40×35 | 41.7×36.5 | 0.769×3.5 | 3.384 | 1.14 | much narrower; much taller/open |
| shout-wide | 52×70 | 54.2×72.9 | 1.0×7.0 | 20.664 | 0.74 | much taller/open |
| smile-small | 44×7 | 45.8×7.3 | 0.846×0.7 | 0.658 | 6.29 | much narrower; flatter |
| smile-wide | 56×26 | 58.3×27.1 | 1.077×2.6 | 6.568 | 2.15 | wider; much taller/open |
| smirk-left | 50×10 | 52.1×10.4 | 0.962×1.0 | 0.712 | 5.0 | near default size |
| smirk-right | 50×10 | 52.1×10.4 | 0.962×1.0 | 0.733 | 5.0 | near default size |
| snarl-wide | 54×27 | 56.2×28.1 | 1.038×2.7 | 6.685 | 2.0 | much taller/open |
| stern-soft | 52×6 | 54.2×6.2 | 1.0×0.6 | 1.445 | 8.67 | much flatter/closed |
| stern-tight | 52×5 | 54.2×5.2 | 1.0×0.5 | 0.74 | 10.4 | much flatter/closed |
| surprised-small | 30×31 | 31.2×32.3 | 0.577×3.1 | 5.219 | 0.97 | much narrower; much taller/open |
| surprised-wide | 40×39 | 41.7×40.6 | 0.769×3.9 | 8.616 | 1.03 | much narrower; much taller/open |
| talk-1 | 44×14 | 45.8×14.6 | 0.846×1.4 | 2.966 | 3.14 | much narrower; taller/open |
| talk-2 | 48×40 | 50.0×41.7 | 0.923×4.0 | 11.164 | 1.2 | narrower; much taller/open |
| talk-3 | 54×25 | 56.2×26.0 | 1.038×2.5 | 6.726 | 2.16 | much taller/open |
| talk-4 | 36×35 | 37.5×36.5 | 0.692×3.5 | 7.281 | 1.03 | much narrower; much taller/open |
| talk-5 | 46×7 | 47.9×7.3 | 0.885×0.7 | 1.336 | 6.57 | narrower; flatter |
| talk-6 | 48×36 | 50.0×37.5 | 0.923×3.6 | 9.89 | 1.33 | narrower; much taller/open |
| teeth-clench | 54×19 | 56.2×19.8 | 1.038×1.9 | 6.555 | 2.84 | much taller/open |
| teeth-grit | 52×19 | 54.2×19.8 | 1.0×1.9 | 5.753 | 2.74 | much taller/open |
| tongue-out | 46×42 | 47.9×43.8 | 0.885×4.2 | 9.616 | 1.1 | narrower; much taller/open |
| viseme-ah-small | 36×41 | 37.5×42.7 | 0.692×4.1 | 8.274 | 0.88 | much narrower; much taller/open |
| viseme-ah-wide | 48×55 | 50.0×57.3 | 0.923×5.5 | 14.911 | 0.87 | narrower; much taller/open |
| viseme-ee-small | 44×15 | 45.8×15.6 | 0.846×1.5 | 3.404 | 2.93 | much narrower; much taller/open |
| viseme-ee-wide | 58×21 | 60.4×21.9 | 1.115×2.1 | 5.74 | 2.76 | wider; much taller/open |
| viseme-eh-small | 42×16 | 43.8×16.7 | 0.808×1.6 | 3.425 | 2.62 | much narrower; much taller/open |
| viseme-eh-wide | 56×27 | 58.3×28.1 | 1.077×2.7 | 7.712 | 2.07 | wider; much taller/open |
| viseme-fv-bite | 48×23 | 50.0×24.0 | 0.923×2.3 | 5.89 | 2.09 | narrower; much taller/open |
| viseme-fv-small | 40×23 | 41.7×24.0 | 0.769×2.3 | 4.315 | 1.74 | much narrower; much taller/open |
| viseme-gk-open | 48×50 | 50.0×52.1 | 0.923×5.0 | 13.925 | 0.96 | narrower; much taller/open |
| viseme-gk-small | 38×30 | 39.6×31.2 | 0.731×3.0 | 6.699 | 1.27 | much narrower; much taller/open |
| viseme-l-curl | 48×31 | 50.0×32.3 | 0.923×3.1 | 8.315 | 1.55 | narrower; much taller/open |
| viseme-l-small | 42×18 | 43.8×18.8 | 0.808×1.8 | 3.267 | 2.33 | much narrower; much taller/open |
| viseme-mbp-small | 40×6 | 41.7×6.2 | 0.769×0.6 | 0.596 | 6.67 | much narrower; much flatter/closed |
| viseme-mbp-tight | 48×9 | 50.0×9.4 | 0.923×0.9 | 1.089 | 5.33 | narrower |
| viseme-oh-small | 28×28 | 29.2×29.2 | 0.538×2.8 | 4.425 | 1.0 | much narrower; much taller/open |
| viseme-oh-wide | 40×38 | 41.7×39.6 | 0.769×3.8 | 8.753 | 1.05 | much narrower; much taller/open |
| viseme-oo-small | 26×23 | 27.1×24.0 | 0.5×2.3 | 2.842 | 1.13 | much narrower; much taller/open |
| viseme-oo-wide | 34×37 | 35.4×38.5 | 0.654×3.7 | 7.26 | 0.92 | much narrower; much taller/open |
| viseme-r-growl | 46×40 | 47.9×41.7 | 0.885×4.0 | 9.514 | 1.15 | narrower; much taller/open |
| viseme-r-small | 36×33 | 37.5×34.4 | 0.692×3.3 | 6.959 | 1.09 | much narrower; much taller/open |
| viseme-sz-clench | 54×26 | 56.2×27.1 | 1.038×2.6 | 8.637 | 2.08 | much taller/open |
| viseme-sz-small | 44×16 | 45.8×16.7 | 0.846×1.6 | 4.233 | 2.75 | much narrower; much taller/open |
| viseme-th-bite | 48×37 | 50.0×38.5 | 0.923×3.7 | 10.664 | 1.3 | narrower; much taller/open |
| viseme-th-small | 38×18 | 39.6×18.8 | 0.731×1.8 | 3.61 | 2.11 | much narrower; much taller/open |
| viseme-w-pucker | 30×31 | 31.2×32.3 | 0.577×3.1 | 5.089 | 0.97 | much narrower; much taller/open |
| viseme-w-small | 26×34 | 27.1×35.4 | 0.5×3.4 | 5.315 | 0.76 | much narrower; much taller/open |
| whisper-small | 36×19 | 37.5×19.8 | 0.692×1.9 | 2.63 | 1.89 | much narrower; much taller/open |
| worried-open | 46×19 | 47.9×19.8 | 0.885×1.9 | 4.568 | 2.42 | narrower; much taller/open |
| yawn-wide | 46×66 | 47.9×68.8 | 0.885×6.6 | 16.89 | 0.7 | narrower; much taller/open |
| angry-clench | 56×23 | 58.3×24.0 | 1.077×2.3 | 7.5 | 2.43 | wider; much taller/open |
| angry-open | 48×46 | 50.0×47.9 | 0.923×4.6 | 10.568 | 1.04 | narrower; much taller/open |
| awkward-grin | 56×18 | 58.3×18.8 | 1.077×1.8 | 6.486 | 3.11 | wider; much taller/open |
| battle-cry | 54×41 | 56.2×42.7 | 1.038×4.1 | 13.712 | 1.32 | much taller/open |
| blow | 30×34 | 31.2×35.4 | 0.577×3.4 | 2.315 | 0.88 | much narrower; much taller/open |
| breath-in | 30×32 | 31.2×33.3 | 0.577×3.2 | 5.459 | 0.94 | much narrower; much taller/open |
| breath-out | 40×25 | 41.7×26.0 | 0.769×2.5 | 2.918 | 1.6 | much narrower; much taller/open |
| charge-shout | 52×42 | 54.2×43.8 | 1.0×4.2 | 13.575 | 1.24 | much taller/open |
| confused-mouth | 52×7 | 54.2×7.3 | 1.0×0.7 | 0.788 | 7.43 | flatter |
| cry-open | 48×47 | 50.0×49.0 | 0.923×4.7 | 10.164 | 1.02 | narrower; much taller/open |
| determined-grin | 54×23 | 56.2×24.0 | 1.038×2.3 | 6.897 | 2.35 | much taller/open |
| determined-shout | 50×50 | 52.1×52.1 | 0.962×5.0 | 13.644 | 1.0 | much taller/open |
| dizzy-mouth | 52×39 | 54.2×40.6 | 1.0×3.9 | 9.562 | 1.33 | much taller/open |
| drink-mouth | 30×33 | 31.2×34.4 | 0.577×3.3 | 2.123 | 0.91 | much narrower; much taller/open |
| eat-mouth | 50×11 | 52.1×11.5 | 0.962×1.1 | 1.603 | 4.55 | near default size |
| effort-grit | 56×25 | 58.3×26.0 | 1.077×2.5 | 7.342 | 2.24 | wider; much taller/open |
| effort-shout | 48×47 | 50.0×49.0 | 0.923×4.7 | 13.829 | 1.02 | narrower; much taller/open |
| evil-grin | 58×28 | 60.4×29.2 | 1.115×2.8 | 5.171 | 2.07 | wider; much taller/open |
| gasp | 38×46 | 39.6×47.9 | 0.731×4.6 | 10.445 | 0.83 | much narrower; much taller/open |
| hero-grin | 58×31 | 60.4×32.3 | 1.115×3.1 | 6.397 | 1.87 | wider; much taller/open |
| hit-reaction | 48×43 | 50.0×44.8 | 0.923×4.3 | 11.925 | 1.12 | narrower; much taller/open |
| hmm | 52×14 | 54.2×14.6 | 1.0×1.4 | 0.788 | 3.71 | taller/open |
| impact-grimace | 56×24 | 58.3×25.0 | 1.077×2.4 | 7.021 | 2.33 | wider; much taller/open |
| knocked-out-mouth | 52×44 | 54.2×45.8 | 1.0×4.4 | 9.63 | 1.18 | much taller/open |
| laugh-tears | 58×45 | 60.4×46.9 | 1.115×4.5 | 9.555 | 1.29 | wider; much taller/open |
| nervous-grin | 54×23 | 56.2×24.0 | 1.038×2.3 | 7.048 | 2.35 | much taller/open |
| no-stern | 52×4 | 54.2×4.2 | 1.0×0.4 | 0.527 | 13.0 | much flatter/closed |
| oh-no | 52×25 | 54.2×26.0 | 1.0×2.5 | 6.315 | 2.08 | much taller/open |
| pain-grit | 56×25 | 58.3×26.0 | 1.077×2.5 | 8.486 | 2.24 | wider; much taller/open |
| pain-open | 50×38 | 52.1×39.6 | 0.962×3.8 | 10.959 | 1.32 | much taller/open |
| proud-smile | 54×13 | 56.2×13.5 | 1.038×1.3 | 0.856 | 4.15 | taller/open |
| question-mouth | 42×21 | 43.8×21.9 | 0.808×2.1 | 3.096 | 2.0 | much narrower; much taller/open |
| relieved-smile | 52×23 | 54.2×24.0 | 1.0×2.3 | 3.192 | 2.26 | much taller/open |
| sad-open | 50×27 | 52.1×28.1 | 0.962×2.7 | 5.836 | 1.85 | much taller/open |
| sad-tremble | 50×7 | 52.1×7.3 | 0.962×0.7 | 0.801 | 7.14 | flatter |
| sigh | 46×13 | 47.9×13.5 | 0.885×1.3 | 2.329 | 3.54 | narrower; taller/open |
| sing-open | 40×43 | 41.7×44.8 | 0.769×4.3 | 9.877 | 0.93 | much narrower; much taller/open |
| sing-wide | 52×44 | 54.2×45.8 | 1.0×4.4 | 13.315 | 1.18 | much taller/open |
| sleepy-mouth | 44×18 | 45.8×18.8 | 0.846×1.8 | 3.651 | 2.44 | much narrower; much taller/open |
| smug-grin | 54×14 | 56.2×14.6 | 1.038×1.4 | 3.034 | 3.86 | taller/open |
| spit-mouth | 48×33 | 50.0×34.4 | 0.923×3.3 | 8.034 | 1.45 | narrower; much taller/open |
| taunt-grin | 58×25 | 60.4×26.0 | 1.115×2.5 | 4.719 | 2.32 | wider; much taller/open |
| taunt-open | 56×32 | 58.3×33.3 | 1.077×3.2 | 8.493 | 1.75 | wider; much taller/open |
| thinking-mouth | 52×20 | 54.2×20.8 | 1.0×2.0 | 1.219 | 2.6 | much taller/open |
| uh-oh | 28×39 | 29.2×40.6 | 0.538×3.9 | 1.74 | 0.72 | much narrower; much taller/open |
| war-shout | 38×58 | 39.6×60.4 | 0.731×5.8 | 13.041 | 0.66 | much narrower; much taller/open |
| whistle | 28×29 | 29.2×30.2 | 0.538×2.9 | 1.644 | 0.97 | much narrower; much taller/open |
| yeah-grin | 58×30 | 60.4×31.2 | 1.115×3.0 | 7.836 | 1.93 | wider; much taller/open |

### brows (16 labels, default `stern`)
| Label | W×H px | W×H units | Scale vs default | Area× | Aspect | Shape notes |
|---|---|---|---|---|---|---|
| neutral | 0×0 | 0.0×0.0 | 0.0×0.0 | 0.0 | None | much narrower; much flatter/closed |
| angry | 96×25 | 100.0×26.0 | 1.0×2.5 | 1.249 | 3.84 | much taller/open |
| confused-asym | 96×27 | 100.0×28.1 | 1.0×2.7 | 1.011 | 3.56 | much taller/open |
| contempt | 96×18 | 100.0×18.8 | 1.0×1.8 | 0.867 | 5.33 | much taller/open |
| determined | 96×20 | 100.0×20.8 | 1.0×2.0 | 1.077 | 4.8 | much taller/open |
| fear | 96×25 | 100.0×26.0 | 1.0×2.5 | 0.835 | 3.84 | much taller/open |
| focused | 96×19 | 100.0×19.8 | 1.0×1.9 | 1.077 | 5.05 | much taller/open |
| furrowed | 96×21 | 100.0×21.9 | 1.0×2.1 | 1.275 | 4.57 | much taller/open |
| questioning-one | 96×29 | 100.0×30.2 | 1.0×2.9 | 1.0 | 3.31 | much taller/open |
| raised | 96×16 | 100.0×16.7 | 1.0×1.6 | 0.935 | 6.0 | much taller/open |
| relaxed | 96×12 | 100.0×12.5 | 1.0×1.2 | 0.817 | 8.0 | taller/open |
| sad | 96×21 | 100.0×21.9 | 1.0×2.1 | 0.869 | 4.57 | much taller/open |
| smug | 96×22 | 100.0×22.9 | 1.0×2.2 | 0.914 | 4.36 | much taller/open |
| stern | 96×10 | 100.0×10.4 | 1.0×1.0 | 1.0 | 9.6 | near default size |
| surprised | 96×24 | 100.0×25.0 | 1.0×2.4 | 0.906 | 4.0 | much taller/open |
| worried | 96×25 | 100.0×26.0 | 1.0×2.5 | 1.157 | 3.84 | much taller/open |
## Lip color standard (owner-approved Dec 22, v2 verdict)
Outer lips for these expression types: pale tan-pink, 75% toward tan skin
(233,171,130) from original rose; measured outer-lip means RGB
224-229, 152-157, 120-126. Never pinker or paler. Future generated pieces
target this palette instead of old rose ~(217,105,110). Tongue/gums exempt;
owner-approved-color pieces exempt. Gate pink audit enforces too-pink pixels.
— Muse Cape
