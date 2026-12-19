# AI rigging research — 2026-12-19 (Velvet golden test)

Verdict: **no shipping AI auto-rigger exists** that takes a 2D cutout sheet and
returns a production puppet (clean alpha parts, measured pivots, hierarchy,
swap slots, underlaps, gates). Every route below is either a human rigging
tool, a component (segmentation / pose / layer separation), or research code.
The top route for this studio is therefore **rig-as-data**: a versioned JSON
spec (parts, pivots measured on the art, parents, z-order, swaps, underlaps,
ROM) plus an automated gate script, rendered by our own FK/aim compositor
today and compilable to Blender Grease Pencil / Spine / Harmony later without
re-authoring. That is the Duet Rig Jones 3 method, and the Velvet golden
build in `production/cold-open-pensive-window/rigs-golden/velvet/` is its
reference implementation.

## What exists, honestly

### Human tools (industry standard, not AI)
- **Toon Boom Harmony** — the cutout-puppet standard (Gumball-class rigs):
  pegs, deformers, master controllers, swap libraries. Paid; rigging is
  manual artistry. Our spec maps 1:1 onto peg hierarchy + drawing swaps.
- **Moho (Anime Studio)** — bones + smart bones for 2D puppets; manual.
- **Spine** — mesh/bone 2D animation for games; manual rigging, excellent
  runtime. Our spec compiles to Spine JSON bones/slots/skins.
- **Blender Grease Pencil / cutout add-ons, OpenToonz, Tahoma2D** — free;
  manual rigging, scriptable (our compile target for the free route).

### AI components (useful parts, not a rigger)
- **Layer separation (See-through / AnimeDiffusion-style research, SAM 2)** —
  can segment a flat character into layers/parts. Output still needs alpha
  cleanup, pivot measurement, hierarchy and underlap authoring; segmentation
  of an already-exploded sheet is unnecessary — whole-component flood-key
  extraction is exact and free.
- **Pose estimation (DWPose / OpenPose / MediaPipe)** — landmarks on a posed
  figure; useful to *drive* a rig from reference video, not to build one.
  Landmarks are not pivots: cutout pivots must sit on the drawn joint caps.
- **Image-to-video generators (Flow/Veo, Kling, Wan, Higgsfield)** — 2D-route
  shot tools per studio law (start/end frames, cleanup after); they do not
  produce reusable rigs, swaps or editable timing.
- **Auto-rigging research (e.g. RigNet, Puppeteer, Make-It-Animatable)** —
  3D-mesh skeleton prediction; not 2D cutout puppets, not shipping product,
  and 3D is 3D / 2D is 2D under studio law.

## Ranked pipeline (adopted)

1. **Rig-as-data + gates (this build).** Sha-locked sheet → whole-component
   flood-key extraction (border-connected near-white, shaped alpha, fringe
   decontamination, native scale, tight bbox+offset, no crop boxes) →
   pivots measured on art (drawn joint dots / cap geometry) → named hidden
   underlaps → hierarchy + written z-order → swaps registered on pivots →
   FK local rotations + aim() world targets (2-bone IK for planted heels /
   hand targets) → full-canvas premultiplied bicubic affine layers, alpha
   composite in z-order, poses on twos at 24fps → Unmoving Plaid
   screen-space outfit pattern masked to the outfit → gate script (source
   sha, piece names/count, no cap pieces, parents, layer pairs, head last,
   pivots==joints, neutral coverage/grounding, ROM-end fragments/holes/dark,
   clean-alpha square-edge/fringe audit, no alpha touching frame edges).
   Free, deterministic, every defect measurable before showing.
2. **Compile the same spec to Blender Grease Pencil / Spine** when a shot
   needs deformers or a game runtime — no re-rigging, spec is the source.
3. **AI components around the rig, never instead of it:** SAM 2 / See-through
   only when a character arrives as one flat drawing (then flood-key +
   measured pivots still finish the job); DWPose only to retarget reference
   dance video onto the finished rig; generated video only as 2D-route
   start/end-frame shots with cleanup, ready-before-credits.

## Owner laws applied
Fix all defects before showing (gate + eye-check every pose range, defect
list empty or it does not ship); existing material first (sheet art only, no
redraw); clean alpha / no square crops; no invisible window; proof is the
assembled character performing in scene, never exploded pieces; bang raised
clear of the nose; free routes only.
