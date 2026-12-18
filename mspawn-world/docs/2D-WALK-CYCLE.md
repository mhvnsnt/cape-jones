# The 2D walk: how it's built, and the standard it can't drop below

Marq, Dec 18 2026 (verbatim in DEVLOG.md): "His feet should point the way he's walking. If he's standing
there, I understand why his feet are both pointing a different direction if he's just standing in place and
looking towards us. But when he's walking a direction, both his feet need to point in that direction and
both his knees need to point in that direction."

## Two walks, by name

| clip | what it is | where it's used |
|---|---|---|
| `walk` (default) | the real walk, side view, from his own side sheet | everywhere unless a zone names another clip (the lot) |
| `weird_dance_shuffle_walk` | the front rig's coming-forward walk used for sideways travel: the knee-feet FootIn swap turns the toes away from each other while the knees swing in | only by its name: the house, as the gag ("He can do that weird shuffle walk until he gets to the parking lot. Then he needs to walk normal.") |

Set per zone in `world.yaml` → `walk_clip_2d`. The shuffle's video is kept as
`proof/clips/weird-dance-shuffle-walk-20261218.mp4`.

## The pieces

His own side sheet ("Mars side sheet", `side-pack-new-20261101/`, the BASE side pack), copied (never moved)
to `cape-jones-rig/side-walk-rig-20261218/pieces/`. The idle placement of record is
`side-rig-fixed-20261101/build_side_rig_fixed.py`. One derived piece: `side_pelvis_hip_walk.png`
(`cape-jones-rig/side-walk-rig-20261218/tools/make_walk_pelvis.py`) closes the pelvis's open hip socket,
which the idle hides behind the arms and a walk would show as a grey hole.

Layer order, back to front (`SIDE_LAYER_ORDER`, checked on every captured frame by `check_2d.mjs`):
cape, cape drape, far arm, far leg, near leg, pelvis, torso, cowl, head, near arm.

## The cycle (engine/rig2d_side.js)

The standard four keys per step (Richard Williams, *The Animator's Survival Kit*; Preston Blair):

1. **Contact**: front heel hits the floor, toe up 15°, back foot rolling off its ball. Legs spread, the
   hip sits lowest it has to.
2. **Down**: weight drops onto the front leg, knee bends, foot goes flat (heel roll done at 10% of the cycle).
3. **Passing**: the back leg swings past the planted leg, foot lifted 64 rig px, toe clearing the floor.
4. **Up**: the planted leg pushes; heel lifts at 42% and the boot rolls over its ball (to 35° heel-up at 62%).

Then the same with the other leg (half a cycle later). How each part is made:

- **Feet point where he goes.** The whole figure is drawn facing screen-right from one set of side pieces;
  walking left mirrors the whole figure. Head, chest, hips, knees and both boots always share one facing.
- **The planted foot never slides.** The world moves him exactly stride x cadence
  (`WALK.cycle` x `WALK.rate`, scaled to his height), and the planted boot's heel (then ball) is held at a
  fixed floor point while the body passes over it. The rigid boot rolls on its real sole outline, so its
  lowest point stays on the floor and never dips through.
- **Knees bend forward.** Each leg is two-bone IK hip to ankle; the knee is always the solution in front of
  the hip-ankle line.
- **The bob comes from the legs.** At each moment the hip sits as high as the lower of the two reaching
  legs allows (minus 10 px so the knees never lock): it drops at contact/down and rises at passing/up.
- **Arms swing opposite the legs**, trailing them a little, elbows bending more on the forward swing.
  The cape trails behind, the head counters the 4° lean so his gaze stays level.

## Feet on the floor (the float fix)

He used to float 6 in to 1 ft above the floor in the house (Marq, Dec 18): the old code put the rig
canvas's fixed `FIG_FEET` row on his feet point, but his real soles sit well above that row, and the shadow
was drawn a few px below it. Now `world2d.js` measures his lowest opaque row every frame (in the same pass
as the color key) and puts that row on his feet point; the contact shadow is centred on his soles. In the
room his feet also stay on the floor in front of the wall lines measured from the approved plate.

## The gate: tools/check_walk2d.mjs (in .mspawn/still_works.txt, lines locked in APPROVED-FLOOR.json)

Fails if, at any of 772 poses right and left: a foot points less than 0.7 along travel (about 45°), a knee
isn't bent forward or locks, the planted foot slides more than 1.5 rig px or leaves the floor, no foot is
down, a foot goes through the floor, or head/chest/feet don't share one facing; if the lot doesn't use the
default walk or the front walk is reached by any name but its clip; or if, in the world, his soles are more
than 2.5 plate px off his feet point, his shadow isn't under him, his feet are up on the wall, he faces away
from where he walks, or his planted foot drifts in the world. Self-tests: the front-rig walk used as the
default walk must fail, and the old feet placement must be caught floating.

## Still to build (honest)

- A toward-camera / away-from-camera walk (front and back views with feet pointing at or away from us).
  Today travel with any sideways part uses the side walk; straight toward the camera isn't in the take.
- The turn between front idle and side walk is a snap (one frame), cut-out style; an in-between 3/4 turn
  from the turnaround rig would smooth it.
