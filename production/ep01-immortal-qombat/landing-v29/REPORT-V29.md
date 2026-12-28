# Cape Ep1 V29 — Tekken fight systems audit + hit reactions — Muse Fringe
Dec 28 2026. V28 models/temple/HUD/cinematic/grapple kept exact. Cape Lars moves (show), Pantera King.

## Background honest answer
Temple background IS a flat plate image (`temple-plate-v24.jpg`) composited behind fighters, not an actual 3D arena. Next build: actual 3D arena geometry (floor, pillars, depth, parallax) keeping same look/grade. Not claimed done in V29.

## Everything a real Tekken fight has that V28 was missing
1. Hit reaction matching each attack (height/strength/direction: jab flinch, elbow stagger, knee fold, chop crumple, launch airborne) — V28 reused 3 generic clips
2. Contact timing: defender reacts only on impact frame, not from segment start
3. Hitbox/hurtbox collision: strike must reach body, no whiff-through/clip-through
4. Block reaction + blockstun (distinct from hit), low/mid/high block
5. Hit spark / block spark effects (Tekken style), counter-hit effect
6. Hitstop/freeze frames on contact
7. Pushback (defender) + pushback on block (attacker), spacing reset
8. Hitstun/blockstun duration per move, frame advantage, recovery/whiff recovery
9. Counter hit state (extra stun/damage, crumple/launch properties)
10. Juggle state: airborne opponent, juggle hits, screw/tornado, bound, wall carry
11. Wall splat / wall bounce / balcony break, stage hazards
12. Ground: knockdown types (face up/down, feet toward/away), ground hits, tech roll, wakeup kicks, getup options
13. Tracking/homing, sidestep/sidewalk, backdash, dash-in, spacing/footsies, whiff punish
14. Throw break window, throw escape animations, chain throw inputs/escapes
15. Low/mid/high crush, evasion, parry/reversal, power crush armor, Rage Art/Drive, Heat (T8)
16. Combo scaling, damage per hit, clean-hit ranges, CH properties
17. Sound: hit/block/whiff whoosh, voice grunts, announcer, music ducking
18. Camera: hit zoom, KO slow-mo, wall camera, throw camera (partial in V28)
19. Shadows/contact grounding, foot IK, floor collision, cloth/body collision
20. Round intro/outro, KO, win pose, timer timeout

## V29 wired
- Distinct reaction clip per attack (common_396/750/753/748/751/752/754/755/324 launch) from held Tekken hit bank
- Defender holds stance until impact frame, reaction starts at contact
- Hit/block/counter/launch spark effects at contact, hitstop freeze 2 frames
- Pushback spacing after contact (0.06–0.18m by move strength)
- Grapple chain unchanged (good, kept), Cape cloth, HUD, cinematic cameras

## Still owed (named, not faked)
True hitbox/hurtbox solver + limb contact verification, juggle/screw/wall system, tech/wakeup options, throw-break, crush/parry/armor, sound design, shadows/foot-IK, actual 3D arena, in-engine render.
— Muse Fringe
