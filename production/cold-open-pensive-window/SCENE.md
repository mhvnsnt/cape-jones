# Cold open: "The Pensive Window" (Cape Jones)

Status: in production. Scene written, sets and rigs drawn; animatic and cut next.
Owner: Marq. Built by Claude in the cape-jones channel, thread "Make the pensive window cold open".

## Marq's words (verbatim, 2026-12-18, relayed from the channel)

The coordinator relayed these two messages to this thread. The relay cut each one off where
`[...]` appears; the full text is in the channel timeline.

**Marq, 2026-12-18 17:00 UTC:**
> Also, another thing that really heavily inspires this is three things, or actually four things. Metalocalypse, Aqua Teen Hunger Force, Gumball, JoJo's Bizarre Adventure, and then that other show called Super Ego that's been blown up on YouTube. Those, document that in the repo and in the work, and study and research those and pull in all the industry standard stuff to get us towards their levels or better, and pull it in and wire it up into the repo and make sure we're aiming towards that. Because I got another idea, right? Aqua Teen Hunger Force is on right now, and that show is so great, and like I just didn't live some experiences, right? And like, so it's like we can have Cape Jones. It starts on an episode, right? This is an episode idea or a scene or a cut idea where it's Cape Jones. He's just sitting in his chair. It starts outside his house. It starts zooming in. It goes to his window, zooms into his window. He sits with his back. His chair sits kind of next to the window, so you don't see him, but you see through his window. You see like the silhouettes of some strippers dancing or whatever, like 2 or 3. You see 2 of them through the window, but there's actually 3 of them in there. You partially see the 3rd one, and they're just in his house dancing. It's [...]

**Marq, 2026-12-18 17:03 UTC:**
> And the strippers, they like need to be like kind of like the like how the Powerpuff Girls mayor assistant is, kind of with the long red hair. One of them need to have long red hair. One of them need to have long black hair, kind of curly like that. Kind of like Powerpuff Girls or Josie and the Pussycats animations or something. Kind of one of them dressed like a cheetah, one of them dressed like a tiger, one of them dressed like a snow leopard. Kind of with print like bikinis or one pieces. Like they all have different various looks, but then, you know, it's three of them. One of them's black with the big curly hair, dark hair, brunette. One of them's white with red lipstick and the red hair and like the hair covering her eyes, how the like mayor chick would be or whatever. And then one of them's like kind of like a tanner and with like brown with like brown hair, maybe straight, maybe curly like the other one. But pretty much they like almost look like the same girl, a little reskinned and different race and different like mo [...]

The rest of the scene as the coordinator passed it on: the camera pushes in on him in his
signature pensive pose (steepled "triangle fingers"; "I put it in the repo"); the dancers dance
around him and toward him and party; he says nothing, his eye twitches, he grunts a little; a
near record-scratch moment, then nothing happens (anticlimax); the music and dancing start
again, the camera pulls back out of the window, the dancers go back to silhouettes, scene over.

## Influences (style targets, nods only)

Metalocalypse, Aqua Teen Hunger Force, The Amazing World of Gumball, JoJo's Bizarre Adventure,
$UPEREGO. The study of these shows and the standards and gates drawn from them live in the
separate influences-study thread (task "influences study"). This scene takes from them only
the comedy rhythm: deadpan hold, long silence, the cut that refuses the payoff. No characters,
art or designs are copied.

## Where the pensive pose comes from

Searched before building (labelled: established fact):
- Found: `cape-jones-rig/canonical-room-20261101.jpg` + `canonical-room-20261101/CANONICAL-ROOM-20261101.md`.
  Cape Jones sits in the pink wingback right beside the 4-pane window, hands together in a
  finger triangle in front of his chin/chest. This is the pose used here.
- Also looked at: `3d-assets/cape-jones-rig/SITTING-POSE-LIBRARY.md` (3D only, not used for 2D),
  `docs/environments/HOUSE-DESIGN.md` (ranch house exterior), the hand library under
  `cape-jones-rig/fight-and-sheets-20261031/hand-library/` (no steepled hand exists, so two flat
  palms, sheet-08 Row5_19, meet at the fingertips), and a GitHub code search across his repos
  for "pensive", "steeple" and "triangle fingers" (nothing else).

## Beat sheet (30 s, 24 fps, 720 frames)

| # | Time | Frames | Shot | What happens | Sound |
|---|------|--------|------|--------------|-------|
| 1 | 0:00-0:04 | 0-95 | EXT wide, night | His ranch house. Slow push in. Only one window is lit, pink. | Party beat, muffled through the wall |
| 2 | 0:04-0:08 | 96-191 | EXT window | Push to the lit window. Two dancer silhouettes on the pink shade, a third half cut off at the edge. No sign of him: his chair is against the wall beside the window. | Muffled beat |
| 3 | 0:08-0:11 | 192-263 | Through the window to INT wide | Dissolve through the glass to the reverse angle inside: the room from the canonical picture, pink wingback beside the window, Cape Jones in it, three dancers in colour. | Beat opens up, full and clear |
| 4 | 0:11-0:17 | 264-407 | INT push in to medium close-up | Triangle fingers, still as a statue except breathing and one fingertip tap. The dancers circle and dance toward him; one leans in close. He doesn't look. | Beat |
| 5 | 0:17-0:19 | 408-455 | INSERT eye close-up | One eye twitches twice. Small grunt. | Beat, "hmph" |
| 6 | 0:19-0:20.5 | 456-491 | INT medium | Record scratch. Music cuts. Dancers freeze mid-move and all look at him. Lights stop moving. | Scratch, then silence |
| 7 | 0:20.5-0:22 | 492-527 | INT medium, held | Nothing happens. He doesn't move. One blink. | Room tone only |
| 8 | 0:22-0:24 | 528-575 | INT medium | The music drops back in, the dancers shrug it off and dance again. He never reacts. | Beat |
| 9 | 0:24-0:30 | 576-719 | Pull back out | Pull back to the wide, back through the window, silhouettes on the shade again, out to the house, fade to black. | Beat goes muffled, fades |

## How it is made (process)

1. Cape Jones: the owner-approved locked 3/4 SITTING 2D rig (`cape-jones-rig/rig-34-locked-default-sitting-20261101`),
   read-only. `tools/cj_sit_rig.py` reads its pieces and rest numbers and adds joint-parented
   posing (FK) plus a small 2D IK solve for the arms. The sitting rig files are never edited.
   Arms are posed through the joint chain (upper arm, forearm, hand), never an H-pose.
2. Layer order follows `docs/2D-RIG-LAYER-ORDER.md`: cape back first, collar behind the
   torso, arm lowers after the torso; for the steeple, forearms and hands come in front of the
   chest (`STEEPLE_ORDER`).
3. Dancers: original 2D vector rigs (`tools/dancers.py`, design sheet `DANCERS.md`), one base
   body reskinned three ways, drawn in colour or as silhouettes.
4. Sets: 2D vector plates (`tools/sets.py`) following the canonical room and HOUSE-DESIGN.md.
5. Face acting (eye twitch, grunt) is a vector face pass drawn in the head's own ink line on
   top of the head piece, plus a vector eye insert.
6. Sound is synthesized in code (beat, scratch, grunt), no outside audio.
7. 2D only. No 3D file is loaded anywhere in this folder.

## Build and check

```
python3 tools/render_cold_open.py             # cut: cold-open-pensive-window.mp4 (1920x1080, 24 fps, 30 s, sound)
python3 tools/render_cold_open.py --animatic  # animatic/cold-open-animatic.mp4 (960x540, shot labels, same timing)
python3 tools/check_cold_open.py              # gate: must PASS before any merge
```

Needs Python 3 with numpy, pillow, opencv-python-headless, pycairo, and ffmpeg.
The gate (`tools/check_cold_open.py`) fails the build if: a 3D file is opened; the rig stops
coming from cape-jones-rig/ or gets written to; the layer order breaks (cape first, arm
lowers after the torso, neck before head); the fingertips stop meeting in the triangle; the
arms go dead; the window shot stops showing two dancers fully and the third partly; the
exterior dancers stop being silhouettes; the suits stop covering the torso; or the beat
timing drifts from this sheet. When Marq approves a level, its checks get added here so the
work can't drop below it.

## Round log

- Round 1 (2026-12-18): scene, beat sheet, dancer sheet, steeple pose, dancer rigs, sets. Merged.
- Round 2 (2026-12-18): animatic with shot labels and sound; first full 1080p cut; gate 15/15.
  Known gaps (labelled honestly): forearms in the steeple still read stiff and the left wrist
  doesn't join cleanly; rig pieces soften in the tightest push-in (native piece size is small);
  dancers' flat vector style is plainer than the rig's shaded style; during the freeze the
  dancers only look over with their eyes, heads don't turn yet.
- Round 3 (2026-12-18): Marq's note on the round 2 cut (17:32 UTC, verbatim in TEAM-CONVERSATION.md):
  hands "floating a little loosely", "sitting a little low in the chair", dancers and house need
  more concept and detail, the window/silhouette colours approved ("Bruh, that was great").
  Done this round:
  - Hands: the steeple now uses the sitting rig's clean forearm pieces (`forearm_hand_L/R`, cut
    at the cuff in memory, stood upright) instead of `forearm_no_fist`, which carried a loose
    elbow ball and a rough matte edge. Arms are solved with analytic two-bone IK
    (shoulder-elbow-wrist, pole vector elbows-down, bone lengths measured from the pieces) and
    the hand is a real child joint: its pivot is its own wrist and it is attached to the forearm
    cuff, so it can only rotate about the wrist (joint limit +-40 deg). Wrist gap: 0.00 px on
    every frame; fingertip taps rotate about the wrist.
  - Seat: pelvis bottom now rests in the cushion (seat top 1400 + 50 px sink), 70 px higher.
  - Dancers: continuous shaded limbs (Catmull-Rom centreline, anatomical radius profile, one
    outline, cel shade side), shaded suits, hair shine, jaw-shaped heads; heads turn to him on
    the scratch.
  - Eye insert: traced from his own head piece (`head_cowl.png` contours), cowl shading, lid
    clipped to his eye shape, twitch accent lines.
  - Gate 25/25, new: wrist joints, wrist limit, clean forearms, IK elbows, seat contact, dancer
    limbs, head turn, insert from the rig, and the approved window look (`APPROVED-FLOOR.json`).
  Next (round 4): dancer concept sheets and three outfits (Velvet one-piece, Roxie bandeau top
  with bikini bottoms, Sable strappy villain two-piece), dancer line/identity work up to the
  Cape Jones / Brotherman level, house exterior and interior art upgrade.

## Round 4 (Dec 18, 2026)

Marq (17:42 UTC): hands 60-75% of the right scale; forearms must angle toward each other in a
triangle like the hands, not parallel; "it's his left arm, but it's my right". Marq (17:45 UTC):
the face close-up showed one eye; show both and blink both. Keep all the sounds and music.

- Hands 124x200 (was 92x148): hand height = 1.02x his head piece.
- Steeple arms: animator-placed elbows (out and low) with two-bone IK and length-only
  foreshortening (`ik_arm_posed`); each forearm leans 44-57 deg inward off vertical so the
  forearms and the hands make one triangle. Forearm bone runs on the piece's own centre line.
- Sides: rig "L" = screen left = his RIGHT arm; rig "R" = screen right = his LEFT arm. Each
  forearm feeds the hand on its own side (joint gap 0 px).
- Face close-up: his whole mask traced from `head_cowl.png` into smoothed vector curves (even
  outer line, mask edge, both eyes); both eyes share one lid: a full blink, then two twitches.
- Sound: approved as is. The grunt is a slot: `audio/grunt_marq.wav` replaces the placeholder.
- Gate: `tools/check_cold_open.py` 37 checks (hand scale, forearm triangle, no crossing,
  sides, both eyes, smooth outline jitter < 0.05, sound locked), all pass.

## Round 5 (Dec 18): true steeple, fingertips only
- Review: r4 palms overlapped and a thumb crossed, so it read as crossed hands.
- Fix: the screen-left hand is mirrored (`flip={"handL"}`) so both thumbs point outward; the contact point is the inner fingertip edge (`hand_tip=(0.12, 0.15)`); wrists spread and lowered so the gap between the palms forms the triangle down to the wrists.
- New gate (check 20): no hand-piece overlap below the fingertip contact band (contact + 12% of hand height) on any steeple frame; palms at least 8 px apart at mid-hand; both thumbs on their outward side.
- Everything else from round 4 is unchanged (hand scale, forearm triangle, both-eye blink, sound).

## Round 5b (Dec 18): Velvet's curly bangs, house upgrade
- Velvet now has curly bangs that fall over both eyes (Marq, 17:43), drawn as a fringe of curls with curl swirls so it reads as curls, not a cap. Gate 21 holds it.
- House exterior: lap siding with board highlights and weathering, corner trim, foundation, eave shadow, shingle courses with staggered tabs and a moonlit rim, fascia, gutter, downspout, vent stack, six-panel door with a half-moon light, porch light with a warm pool, house numbers, shutters on the dark window, meter, AC unit, bush shadow and leaves, walkway, grass tufts. Still the plain 80s ranch from docs/environments/HOUSE-DESIGN.md. The approved window glow is unchanged (floor gate 14).
- Room: wallpaper stripe, crown moulding, baseboard, floorboards in perspective, oval rug, chair shadow and button tufting, poster frame, lamp glow, a small plant, outlet and switch. Gate 22 holds the exterior detail (edge density may only rise; round 4 was 6.9%, now 9.1%).

## Round 6 (Dec 19): dancer shoulders and necks
- The shoulder girdle no longer has boxy corners under the arms: the upper chest tapers into the armpits with curves, and the top edge dips toward the neck like a trapezius. Necks flare at the base; arms have a softer bicep-to-elbow-to-wrist taper. Gate 23 holds it. Concept sheets re-rendered from the same rig.

## Status after the Dec 19 golden rigs (registry: docs/APPROVAL-REGISTRY.md)
- The vector dancers in tools/dancers.py (rounds 1-6, incl. r6 shoulders and r6b finger hands) are SUPERSEDED by the golden rigs in rigs-golden/ (Velvet + Roxie APPROVED PERFECT Dec 19, Sable pending). They stay only because the original cut, which upgraded-cut/ copies beat for beat, was rendered from them. Never use them as a build base again.
- The vector concept sheets in concepts/sheets/ are SUPERSEDED by the painted concepts (velvet-concept-painted-v2, roxie/sable-concept-v2, group-lineup-v2) and the owner's exploded cutout sheets. The paid-GPU concept question is withdrawn: the concepts exist.
- The build base for the cold open is now upgraded-cut/render_upgrade.py on the golden rigs.
