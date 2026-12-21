# Cape Jones studio pipeline

How this studio runs, built from the Gumball / Foster's / Smiling Friends
production study (section 4 design) on Cape Jones' own approved material.
Method only - no studied show's art/names/characters enter production.
Status: NOT APPROVED pending owner verdict.

## 1. The spine (all three shows agree; so do we)
1. **Script / voice lock** - owner records first; boards draw TO the
   recording. Generated voice out, generated SFX kept. Timing locks here
   and never drifts (Ep1: vocal 27.0s, echo 2:02-end, fight 81.04s).
2. **Boards** - staged for stock reuse, each panel naming scene id, BG
   card, library calls.
3. **Breakdown** - pre-technical: BG card/plate sourcing decided, library
   gaps listed (new pose/prop/effect = new stock entry, designed once).
4. **Layout pack** - the contract: board, BG card, scale/positions,
   camera, library calls, timing lock. Departments split only after this.
5. **Scene build** - gathered from layout + BG + library; scenes instance
   stock ids, never copy stock.
6. **Key animation** - puppet/symbol animation + frame-by-frame departures
   for shot-specific beats; exact pairing from source animation.
7. **Clean / inbetween / lip-sync** - on approved material only, clean
   shaped alphas, final color already locked before animation started.
8. **Comp gate** - section 6 numbers; fail = fix, never show as progress.
9. **Proof** - video held long enough to judge, big in frame, named move,
   eye-checked front/side/back, side-by-side against the before plate.
10. **Owner verdict** - APPROVED / NOT APPROVED / SUPERSEDED, recorded.
11. **Library lock** - approved pieces lock into `library/` and compound
    (snowball/avalanche). Never remove a temporary piece before its
    better replacement is in hand.

Ready-before-credits sits across steps 1-4: script, sheets, start/end
frames, prompts, voice, timeline, credit math shown before any spend;
free top-level routes first; owner decides the take. Generated video is a
2D-route tool; for 3D it is previz/reference/inserts only, final 3D stays
real 3D rigs. 2D is 2D, 3D is 3D, separate unless owner merges them.

## 2. Departments (agent roles)
| Department | Owns | Gate it answers to |
|---|---|---|
| Story/voice | script, owner vocal lock, exact subtitles | timing lock |
| Boards | panels to locked recording, stock-aware staging | breakdown |
| Breakdown/layout | BG sourcing, library gaps, layout packs | layout contract |
| Library/rigs | stock rigs, turnarounds, swap libraries, approvals registry | approval gate |
| Backgrounds | BG cards by location/angle/time, final look at comp | comp gate |
| Animation | key + clean/inbetween/lip-sync on approved material | clean-model gate |
| Comp/post | exposure/ambient/rim/shadow/fog, grade, health bars | comp gate numbers |
| Edit/timeline | timeline-projects, strips/markers, vocal/echo placement | timing lock |
| Gate/QA | naming gate, pre-render gate, proof eye-check, hashes | PASS before showing |
One crew, one building: every lane posts what it is on / finished / holds
in the repo comms + handoff index the same session. Percentages move only
on proof. Reports lead with the finished/watchable thing or exactly what
blocks it, and end with ranked next steps.

## 3. Stock vs scene law
- STOCK (`library/`): locked, versioned, final color, named
  `stock-<thing>-<view/kind>-<part>-<side>-vNNN`. Indexed in
  `library/library-index.json` with status/version/views/repo path.
- SCENE (`episodes/<ep>/`): instances stock by id, named
  `CJ-EP##-SC###-<stage>-vNNN` (board/layout/key/clean/final), proof
  render same name beside source.
- Scene fixes NEVER overwrite stock. A scene variant becomes stock only
  after owner approval, as a new version; the old version is SUPERSEDED,
  never silently edited, never re-presented as current.
- Every angle its own drawn part set (fv/34/sv/34bv/bv + spherical rows).
  Expression is a numbered swap library, not redraws.
- No Layer N, Symbol N, copy, (N) duplicates, personal paths. Enforced by
  `tools/studio_naming_gate.py` (fixtures proven PASS and FAIL).

## 4. Rigs
Turnaround master first; joint segmentation at real joints; comps as swap
points (head/mouth/eyes/hair/cape/outfit/pattern); front/back sandwich;
line/color/fill separate; numbered hand/mouth/pose libraries; clean
shaped alphas only - triangle/band/square segmentation cuts are banned
shortcuts. Models stay clean through every animation: no crush/twist/
volume-loss/handcuff arms; facing == velocity; hands slide/push, never
phase through body/clothes. Canon rigs and statuses: library index.

## 5. Background department
Cards by location/angle/time, elementalized + final color like characters.
Sourcing at breakdown. Final look owned at comp (section 6). A flatter,
less colorful, more procedural plate than the before plate is regression:
restore before color/atmosphere/depth/lighting first, then upgrade above
it, gated side-by-side. Real assets over pictures/procedural stand-ins.

## 6. Comp gate (numbers)
- Frame 1280x720 @ 24fps (Ep1 standard) unless layout pack says otherwise.
- Character exposure halfway to plate: 0.5. Ambient tint from BG card.
- Hard rim light ONLY with a real light source in the plate.
- Cast/contact shadows ambient-colored, feet grounded, zero floating.
- Fog/atmosphere layer present where plate has depth; never cardboard.
- Characters always look the same: on-model, identity-locked patterns
  (Chowder moving matte), Cape white-eyes default (pupils variant only).
- Clean alpha: border alpha 0; piece coverage gate-pass band from Dec20
  extraction (character coverage mean 0.988-0.999; owed pieces named in
  index, never hidden). No square/triangle crops, no invisible clip rect.
- Facing dot velocity = 1 per frame on walks; zero penetration on
  self-collision gate; health bars on for Ep1 fight comp.
- Timing: markers exact to layout pack (Ep1 vocal 27.0 / fight 81.04 /
  echo 122.0 / title 130.04). A gate that passes a defect is itself a
  defect: fix the gate, re-prove, then show.

## 7. Finish-first operating rule
One locked-scope finished thing per project first (Ep1 V18 cut is that
thing), polish after, small rapid finished waves, gate per piece. No new
pipeline/inventory lane jumps ahead of the finishable deliverable - this
studio system exists to make the NEXT scene faster, and it is done when
the owner approves it and scenes start calling it.
