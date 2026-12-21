# What model makes our images, art style, and the Roxie/Sable block — Dec 21, 2026 15:23 CST

Owner questions: generation blocked again; what model / generative thing is
being used for these; which one made the images we have; how is the art style
explained; is it explained every time; what to do moving forward to get these
generations done on a service that will do them.

## 1. What we have actually been using

- The character sheets, turnaround cells and concept images made in these
  chats were made with **Muse's built-in image generation/editing tool**
  (the agent calls it as `media.image_gen`). You give it a text prompt plus
  reference images; it returns one finished image file.
- **The underlying model's name and weights are not disclosed to the agent.**
  There is no weights file on this machine, no model name in the tool, and
  nothing to download or copy. So there is no other service running "the same
  model weights" that we can switch to. Anyone claiming to run the exact same
  weights elsewhere would be guessing.
- It is **not** Google Flow/Veo (that is the video route; free Mars FMMG
  account, 50 credits/day, used for Cape Jones video takes Dec 16), **not**
  Higgsfield (10 welcome credits, untouched), and **not** a local Stable
  Diffusion/ComfyUI install (this VM has no GPU, no torch/diffusers, no
  ComfyUI — verified in the Dec 20 route audit).
- The original Velvet/Roxie/Sable exploded sheets were **supplied by the
  owner**. Later sheets (Velvet 40/40 default, catsuit 40s, other characters'
  40s) were generated here identity-locked to those approved fronts.

## 2. How the art style is explained — yes, every single time

The image model receives **only the prompt, the reference images, and the
size**. It does not see this conversation, the repo, character names' history,
or previous generations. So yes: every generation restates the style and the
character identity in words, and passes the approved front/sheet as a
reference image. The reference image carries most of the style; the words
lock what must not drift.

Style descriptor used (from `spec-40cell.json`, landed main a89f0c0a2e1f):

> retro TV-cartoon thin ink flat color, canonical height 1400 similarity
> only, clean alpha border 0, no square crop

Expanded plain meaning: thin black ink outlines, flat cel colour with simple
cel shadow, big hair shapes, retro TV-cartoon proportions, clean shaped
alpha edges, no square crop window, same height/scale in every cell.

Identity locks restated per character, e.g.:

- Roxie: fair skin, long red hair, blunt bangs covering eyes always, red
  lips, orange tiger two-piece with center ring and side ties, gold pendant,
  pink platform heels.
- Sable: tan skin, brown wavy hair, white snow-leopard top/bottoms, exact
  thin black straps with silver rings, crossed midriff straps as approved
  front, pink platform heels.
- Velvet (the one that passed 40/40): deep brown skin, big dark-brunette
  curls, yellow cheetah one-piece, pink platforms.

## 3. Why Roxie/Sable keep blocking

- The tool returned `integrity_check_failed`: "The image request was blocked
  by a safety check." It does not give a detailed reason, so the exact
  trigger is not known and should not be stated as fact.
- What is known from results: Velvet's default one-piece 40/40 passed;
  Roxie/Sable catsuit 40/40 passed; Roxie/Sable default two-piece multi-figure
  sheets blocked (Dec 20 and again Dec 21 15:11, one attempt, Sable not
  attempted after the Roxie block). The approved default fronts already exist
  as single images.
- After a block in that lane the request was not retried, reworded, or routed
  elsewhere. That is why the count honestly stayed 1/40 each.

## 4. Moving forward: services that can do this, honestly ranked

No service has the same undisclosed weights. Style match comes from
reference-image editing + the exact prompt locks above, and optionally a
small LoRA trained on our own approved sheets. Closest real options:

1. **Open-weights reference-edit model in ComfyUI on a free GPU (Kaggle).**
   FLUX.2 [klein] 4B is Apache 2.0 (commercial use allowed), edits from
   reference images, ~13GB VRAM; FLUX 3 Image Klein (Oct 2026) takes up to
   10 reference images, INT8 build runs on 8GB GPUs, Kommunity licence allows
   commercial output under $5M revenue. Qwen-Image edit models are strong
   but research-licence restricted, so they are not first choice for a show
   meant to earn. This VM cannot run them (no GPU); Kaggle free GPU is the
   standing fallback already in AGENTS.md. Test one Roxie sheet first,
   eye-check against Velvet's sheet, then batch.
2. **Owner generates on a service he picks, agents finish.** The spec pack
   is ready (`production/universal-rig-8dir/roxie-sable-default40-dec21/`:
   grid, sheet plan 15+10 figures, identity locks, gate). Owner uploads the
   two sheets per character; agents slice cells, gate clean alpha/scale,
   extract FLA pieces, land. Zero style drift risk beyond the sheet itself.
3. **Hand-authored Grease Pencil turnaround** from approved fronts
   (drawing-substitution, the Foster's/Gumball way), then clean-alpha FLA.
   Slowest, fully in our control, no service involved.
4. **A new/changed request here in a later turn** — the built-in tool decides
   on its own; no guarantee.

Ready-to-use prompt shape for any service (one sheet at a time, approved
front + Velvet 40-chart as references):

> Character turnaround model sheet, 15 full-body figures in a 5x3 grid:
> columns front, three-quarter front, side, three-quarter back, back;
> rows top-down, high angle, level. Same adult woman as the first reference
> image in every figure: [identity lock]. Retro TV-cartoon style, thin black
> ink outlines, flat cel colour, simple cel shadow, big hair shapes, same
> proportions and height in every figure, neutral standing pose, plain white
> background, no text, no labels.

## Exact state

Roxie/Sable default outfit still 1/40 each, 39 missing each. Velvet default
40/40. Catsuit 40/40 is separate swap only. Nothing faked. NOT APPROVED
pending owner verdict on this answer and route choice.

Sources (open-model claims, checked Dec 21):
- https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/
- https://explainx.ai/blog/flux-3-image-klein-open-weights-5-6b-guide-2026
- https://www.iadecider.com/articles/open-weight-image-generation-local
