# Cape Jones articulated 8-direction rig — pupils + no-pupils (Dec 20 2026)

Owner Dec 20 20:23 CST: measured turntable "Perfect. Now save this one as the
with pupils version. And then we'll make one without pupils and then show me
that." Asked: is this an actual rig, can it move/fight/walk from every angle?

Honest answer: the measured turntable he approved was whole-figure normalized
directions (not yet articulated). This pack makes it an actual rig:
- PUPILS version: APPROVED PERFECT (owner Dec 20 20:23 CST), expression /
  universe-language variant only. Saved in pupils-approved/ (turntable +
  corrected sheet from measured pipeline).
- NO-PUPILS version: default face, 90% white Batman/Robin mask eyes, solid
  white no pupils (Cape Eyes Law Dec 20 20:11 CST). NOT APPROVED pending verdict.
- Articulated FK rig all 8 directions: pieces from cape-jones 8-dir v2
  (approved front + generated whole-figure refs, clean alpha), pivots sensed
  from piece alpha proximal/distal centroids (rig-pivots.json), arm/leg FK
  chains (child follows parent distal), arms-front layer law, cape TOP layer
  on back/3Q-back, whole-body direction swaps (never head-only).
- Proof video: idle + walk cycle + fight punch/kick in EVERY direction,
  480 frames 24fps. Contact sheet + eye zoom pupils vs no-pupils in proof/.
- Pupil removal: dark pupil px between white-eye extremes per row filled
  white; counts in proof/gate-nopupils-rig.json. Cape-black fill stripped
  from limb pieces (dark px far from light px) so rotating legs reveal no
  black ghost cape.
- Known limits, named: band-slice pieces, joint caps not authored FLA caps;
  forearm deviation from measured pipeline still owed canonical rebuild;
  walk is FK cycle proof, not source mocap retarget.
Reproduce: python3 build_rig.py
