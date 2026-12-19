# Dance library + dance cut scene (2026-12-19)

Owner direction Dec 19 05:02-05:03 CST: keep the V1/V2 dance movements
(moving good) — the scene needed scenery + rig upgrade, not movement
change. Save ALL dances/movements made as named different dances in a
library with approval status, upgrade/add more dances. Build the dance
cut scene: Cape Jones sitting in there (his rig already good, upgrade
later), room + girls upgraded, production/post upgraded.

## Library (`dances.py`, LIBRARY dict is the registry)
| Dance | Status | Source |
|---|---|---|
| original-party-dance | APPROVED | V1/V2 `dance_pose` (Dec 18): Velvet style 0 hip-sway arms-up, Roxie style 1 hand-on-hip shimmy, Sable style 2 bounce arm-waves, phases 0/0.5/1.0, record-scratch freeze beat 14-15 |
| golden-keyframe-dance | NOT APPROVED | Velvet golden keyframes (`../dance/dance.py` K table) |
| arms-up-sway | NOT APPROVED | original style 0 in unison (new library add) |
| hand-on-hip-shimmy | NOT APPROVED | original style 1 in unison (new) |
| bounce-arm-waves | NOT APPROVED | original style 2 in unison (new) |

Movements are joint-angle data retargeted onto the golden rigs (wrist IK
targets computed from the original angles, heels planted) — rig upgrades
never change a dance. New dances enter NOT APPROVED until owner verdict.

## Cut scene (`scene.py` -> `dance-cutscene.mp4`)
1920x1080, 24fps on twos, 8s (V2 length, 16 beats, freeze beat kept).
- Girls: golden rigs performing original-party-dance. Velvet + Roxie
  APPROVED PERFECT (Dec 19 05:00-05:01); Sable neck/head seated to their
  standard (neck_base 15.4px below shoulder line = Roxie's 15.0px; was
  29.7px above, head extended). Design heights Velvet 1.00 / Roxie 1.07
  tallest / Sable 0.94.
- Cape Jones: approved clean 2D rig (Duet sliced pieces), seated in a
  foreground booth watching, foot tapping, cape draped — rig unchanged.
- Room upgraded: Chowder unmoving-plaid curtains (screen-space pattern,
  fold shading + ink on top), scalloped valance, neon sign, paneled back
  wall with neon trim, reflective stage floor, sweeping spot cones,
  booth + table + drink.
- Post upgraded: bloom, vignette, film grain, purple club grade,
  contact shadows.
