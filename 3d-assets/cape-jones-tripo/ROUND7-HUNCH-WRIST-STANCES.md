# Cape Jones round 7 Lane A — non-hunched defaults, stance options, wrist gesture fix (Dec 18, 2026)

User verdict driving this lane (Dec 18 21:55 CST): both current walks
(default + campy) look hunched / sitting / abs crunched; keep them as
hunched options, make non-hunched actual defaults, source-check why, then
stance options (JoJo lean-back + hunch-forward arms folded, hand-on-hip,
several variants). Wrist gesture clips after, same GLB. Nothing pushed;
coordinator lands.

## Deliverables

- `cape-jones-tripo-rigged-round7.glb` (24,661,748 B, sha256
  `99ff034d99c5d7ce0d4ec667432a6599a8f7085b65e6a6fa024e18953442e1ae`) —
  round6-final (61 clips) + 15 appended clips = 76. Append-only: original binary chunk is an exact
  prefix, all 61 pre-existing animations JSON-identical (asserted in
  build), so talking/mouth/blink/morphs cannot regress. Same file copied
  to `../wrist/`.
- `proof/cape-jones-round7-proof.mp4` (21.5 s, 1440×550, 15 fps) — 4 walks
  side-by-side front 3/4 + side, 5 stances front + side, wrist
  before/after talk/wave/laugh/run. Eye-checked contact sheets.
  Contact sheets `proof/contact_walks.png`, `contact_stances.png`,
  `contact_wrist.png`; audit sheet `proof/audit_before_sheet.png`,
  prototype `proof/proto_AB.png`.
- `scripts/build_round7.py` + `scripts/hunch_core.py` +
  `scripts/render_proof_r7.py`; numbers `reports/round7_metrics.json`.

## Clips added

Hunched options preserved exact (deep copies, shared accessors):
`walk_default_r6_hunched_option`, `campy walk_hunched_option`,
`idle_default_r6_hunched_option`. Originals also untouched.

Non-hunched defaults: **`walk_default_r7`** (from walk_default_r6),
**`campy walk_r7`** (from campy walk, campy flat hands/arms kept, torso
upright), **`idle_default_r7`** (from idle_default_r6).

Stance options (4 s, from upright idle base, breathing/sway kept):
`stance_jojo_leanback_armsfolded_r7`,
`stance_hunchforward_armsfolded_r7`, `stance_hand_on_hip_r7`,
`stance_heroic_hands_on_hips_r7`, `stance_jojo_point_r7`.

Wrist-neutral: `talk_gesture_r7` (from talk_gesture_r6_clothsim),
`wave_r7` (wave_r5_capepush), `react_laugh_r7`
(react_laugh_r5_capepush), `run_r7` (run_r6_clothsim).

## Source check — why he was hunched (measured)

Rest/bind pose is upright as authored (audit sheet: long abs, chest up,
belt level). The joint-centre line in the walks is also near-straight
(torso lean +0.7° mean walk_default_r6, neck–hips dy 0.387 m), which is
why a joint-line audit missed it. The crunch is in the **bone surface
orientations vs bind**: each torso band weighted to a spine bone is
pitched against its neighbours by the retarget offsets. Pitch vs rest
(+ = top tipped back, − = top tipped forward/hunch), mean over clip:

| bone | rest | walk_default_r6 | campy walk | idle_default_r6 | talk |
|---|---|---|---|---|---|
| Hips | 0 | **+44.1°** | +44.1° | +36.1° | +35.4° |
| Spine | 0 | −3.6° | −3.6° | −4.9° | −4.9° |
| Spine1 | 0 | **−17.9°** | −16.3° | −17.1° | −17.2° |
| Spine2 (chest) | 0 | **−33.4°** | −30.3° | −31.6° | −32.1° |
| Neck | 0 | −1.5° | −1.5° | −4.8° | ~0° |

So pelvis counter-pitched +44°, abs near bind, upper abs −18°, chest
pitched forward −33°, neck back near bind: relative pitch steps of
~48° / 14° / 16° / 32° between adjacent torso bands fold the abs
between pelvis and chest exactly as the user described. Same signature
in idle/talk/wave/laugh/run (all retargeted clips). Secondary: hips sit
81 mm below rest height in the walk (0.98 vs 1.061 m) with mean knee
flex 31°, adding the sitting read; leg cycle left untouched (see
remainders). Bind joint-centre segment leans are a zigzag
(+39/−6/−15/−28°) from bone-axis conventions — that is bind geometry,
not a hunch; surface pitch vs rest is the correct measure.

## Fix

Per frame, spine-chain pitch vs rest is re-targeted to upright
(Hips 0°, Spine 0°, Spine1 +1.5°, Spine2 +3° slight chest lift),
preserving each bone's source pitch variation around its mean (bob/sway
kept), yaw/roll untouched. Legs (UpLeg), Neck (head world orientation
preserved exactly, max diff 0.0°) and Shoulders (arm world orientation
preserved; hands shift only with the upright shoulder joints) are
counter-rotated. Cape bones follow the chest. A constant hips
translation compensates the mean foot shift from re-pitching the pelvis
(walk: +6.8 mm up, −39.8 mm forward; idle +3.5/−33.2 mm), so mean foot
planting is unchanged (mean foot shift after compensation 0.0 m).
Only 9 rotation channels + Hips translation rewritten per de-hunched
clip; legs/feet timing, root bob, cape, fingers, jaw, morph weights and
all key times are original channels verbatim.

Before → after (mean pitch vs rest): walk_default_r7 Hips +44.1→0.0,
Spine1 −17.9→+1.5, Spine2 −33.4→+3.0; campy walk_r7 Spine2 −30.3→+3.0
(wrist stays 90° campy by design); idle_default_r7 Spine2 −31.6→+3.0.
Neck–hips vertical 0.387→0.348 m and neck 40 mm lower / 36 mm further
back is the rest-true torso geometry returning (bind neck–hips dy
0.350 m) — the hunched version was stretched tall at the joint line
while folded at the surface. Eye check (proto_AB + contact_walks):
abs long and visible, belt level, chest up, shoulders back, cape hangs
straight; spine-only variant (pelvis left +44°) was rejected — belt
still tilted, pelvis protruding.

## Stances (measured after)

- JoJo lean-back folded: Spine2 pitch +13.0°, arms folded across chest,
  head tilt 7°, one knee bent toe-point, toe min y 0.02 m.
- Hunch-forward folded: Spine2 −16.0° deliberate option, arms folded.
- Hand on hip: upright Spine2 +3.0°, right elbow ~88° hand on hip,
  left arm hanging, contrapposto hip shift.
- Heroic hands on hips: Spine2 +6.0° chest-up, elbows ~91–95° out.
- JoJo point: Spine2 +8.6° lean-back + torso twist, right arm pointing
  forward-up, left hand on hip, head tilt, toe-point leg.
Arm targets solved with two-bone IK per frame (targets ride chest/hips,
breathing ±1° on Spine1/2), hand finger/palm directions authored per
stance. Eye-checked front + side in proof.

## Wrist gesture clips

Root cause confirmed: wrist deviation exactly 90.000° both hands, every
frame, talk/wave/laugh/run; palm normal parallel to forearm direction
(dot 1.000). Literal palm-direction preservation is geometrically
impossible with a neutral wrist and unchanged forearm (neutral palm
must be perpendicular to the forearm; the defective palm is parallel to
it), so the correction restores the intended gesture palm: hand rotated
(shortest arc) so fingers continue the forearm line + 5° natural
flexion; palm ends facing opposite the old finger direction. Arms,
timing, mouth/blink/morphs byte-identical — only LeftHand/RightHand
rotation channels rewritten, everything else shares original accessors.
Wrist deviation 90.0° → 5.0° mean both hands, all four clips.
Torso pitch in gesture clips deliberately unchanged (talk praised;
de-hunching talk is a separate verdict for the user — the same
correction applies cleanly if wanted).

## Honest remainders

- Walk hips height / knee cycle unchanged: hips still 81 mm below rest
  with mean knee flex 31° (source walk cycle). Torso is upright now;
  if he still reads sitting, next step is a leg-cycle/hips-height pass
  with foot-planting proof, not more spine.
- Campy walk_r7 keeps the 90° flat hands (campy identity); only its
  torso is upright. Hunched options keep everything.
- Gesture clips (talk/wave/laugh/run) still carry hunched torso pitch
  (Spine2 −26…−37°) — wrist-only per scope; stance/walk/idle upright.
- Proof render is the existing software skinning + a C z-buffer
  rasterizer (full triangle count); Blender import of the 76-clip GLB
  timed out on this VM under other lanes' load, so no Blender/Godot
  import claim.
- Stance clips inherit the idle capepush cape, which wraps in front of
  the legs in front view (pre-existing idle behaviour; side view shows
  legs/lean cleanly). Re-basing stances on the clothsim idle cape is
  the fix if he wants legs visible front-on.
- Folded-arm stances: arm total length 0.40 m vs 0.62 m shoulder width
  on this rig, so a classic elbow-grip fold is out of reach; forearms
  cross the chest with hands meeting centre (reads folded in proof,
  elbow flex ~20° by joint angle because upper arms angle inward).
- Stance feet: JoJo toe-point leg is posed, toe min y 0.02–0.03 m;
  stance clips are held poses with breathing, not transitions.

## Suggested percentages (proof-backed, this lane only)

Cape Tripo rig 93 → **94** (spine retarget pitch offsets root-caused
from source/bind and corrected on walk/campy/idle, hunched variants
preserved exact), motion 96 → **97** (non-hunched defaults + 5 stance
options + wrist-neutral talk/wave/laugh/run, all measured + video;
gesture torso pitch and walk hips height remain). Cloth/cape and
mouth/blinks unchanged (byte-identical channels). User verdict on
walk_default_r7 / campy walk_r7 and stances decides.
