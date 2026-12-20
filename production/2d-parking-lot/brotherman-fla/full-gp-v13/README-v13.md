# BROTHERMAN rig v13 (Dec 19, 2026 22:38-22:39 CST owner)
- Old hand-tooled patches around straps removed, interior top-shoulder
  triangle fix from v12 kept exact.
- Torso piece: teal ticks/patches on lateral skin wedges removed (92px),
  flat procedural skin chest rectangles regraded (3,834px), scoop neckline
  tank restored below curve (889px), strap extended over trap shoulder
  teal with ink edges (1,585px) so no skin patch interrupts strap.
- Stretch layer: clipped hull AND (dilated body union OR interior
  triangle), subtracted torso/neck alpha (never over straps/text/torso
  skin), teal-ish stretch pixels recolored skin (stretch is skin only,
  never shirt colour). No procedural skin outside outline.
- Legs/hips: thigh top pink peg/dome removed (4,254/4,274px), thigh top
  ball-cap clipped circle r108 centred hip pivot, behind pelvis/torso,
  rotation-invariant, legs stay perfect spot. Hip sweep -40..40 pants
  outside pelvis delta vs rest = 0 (no pop).
Gate proof/gate-v13.json. Status NOT APPROVED pending owner verdict.
