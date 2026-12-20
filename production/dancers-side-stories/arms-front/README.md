# Dancers arms-front layer law (owner Dec 20 16:56 CST)

Owner: "you gotta do it like with their rigs just like I was saying with
Cape Jones when they move their arms in front of their torso it should
not phase to a lower layer beneath their torso it has to stay on the top
layer. Like their upper arms their biceps, their arms anytime they cross
their arms across the front of themselves. It needs to stay in front of
them. Unless they're putting them their arms behind themselves on purpose."

## Root cause
Upper arms were z20, under lower_torso z30 / upper_torso z40, so a bicep
crossing the torso phased beneath it. Sable forearms were z19 (behind
bicep, owner Dec 20 12:44) which also put them under the torso. Hands
were z46, over the torso but under nothing else.

## Fix, at rig source so every scene/clip inherits it
- SPEC z in all three rigs (`rigs-golden/{velvet,roxie,sable}/rig.py`):
  upper_arm 20 -> 48, forearm 45/19 -> 47. Forearm stays behind the
  bicep at the elbow (Sable standard) while the whole arm chain stays
  in front of the torso stack (max z44: straps/outfit overlay).
- `arm_zmap(pose)` in each rig: front default forearm 47 / upper_arm 48
  / hand 50. `Pose(arms_behind=True)` or `arms_behind_L/R=True` is the
  only way an arm goes behind her, on purpose: hand 16 / forearm 17 /
  upper_arm 18, under torso and legs.
- `render_character`, wardrobe `render_girl` and outfit-rigs
  `render_girl` all composite through `arm_zmap(pose)`. Chowder pattern
  stays inside outfit outlines behind linework/shadows/body: arms over
  the torso are never patterned, outfit overlay (z44) composites before
  front arms and after behind arms.

## Gate
`proof/gate-arms-front.json` PASS all three girls, forearms crossed over
torso: at 15,053-16,434 arm/torso overlap px, front render matches arm
art (MAD 0.09-0.58) not torso (58-77); arms_behind render matches torso
art (MAD 0.06-8.87, Sable straps over torso) not arm (58-65). Z asserted
front min 47 > torso max 41, behind max 18 < 30.

Proof: `proof/arms-front-contact.jpg` (crossed front row / behind-on-
purpose row), `proof/zoom-torso-arms-front.jpg`,
`proof/dancers-arms-front-sweep.mp4` (neutral to crossed, pattern on).

NOT APPROVED pending owner verdict. Approved outfit rigs (Dec 20 16:55)
unchanged except arm layer order.
