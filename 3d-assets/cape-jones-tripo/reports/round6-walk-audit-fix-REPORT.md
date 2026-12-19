# Cape Jones walk pose audit + fix — Round 6 lane D (Dec 18, 2026)

User verdict driving this lane (Dec 18 20:39 CST, substance): talking is
really good; save the current walk as the campy walk (it is not the main
walk he wants); the problem is the pose the body/bones are in — arms bent
up and backwards/folded, wrists hitting an unnatural backward bend instead
of hanging down to his sides or front, torso crumpled; bring in an
industry-standard fix for arms/torso, audit first, then bring back a new
default walk with the fix on it.

## Deliverables (this folder, nothing pushed)

- `cape-jones-tripo-rigged-round6-walkfix-proof.glb` (20,383,780 B,
  sha256 `8d11a7bd4153d5d0fc16d5a0d7799c03db891d7273b365feb8b3e5f889cf3f25`)
  — round5 GLB + 3 appended clips: **`campy walk`**, **`walk_default_r6`**,
  **`idle_default_r6`**. 46 → 49 clips.
- `scripts/apply_fix.py` + `scripts/walk_pose.py` — the fix as a reusable
  script for the coordinator/lane A to apply to the final round-6 GLB
  (see "Coordinator merge instructions").
- `scripts/verify_fix.py`, `reports/verify.json`,
  `reports/walk_fix_report.json` (full before/after metrics),
  `reports/audit_before.txt`.
- `proof/cape-jones-walk-fix-round6-proof.mp4` (11.1 s, 800×554, 15 fps
  half-speed playback: campy vs new default side-by-side front 3/4 ×2
  cycles, side ×2 cycles, idle before/after), `proof/contact_sheet.png`,
  before/after still sheets in `proof/`.

Source clip choice: the current default walk in the round5 GLB is
`walk_clean_r5_capepush` (latest clean walk, cape-push variant; arm pose
identical to `walk_clean_r4`/`walk_clean`). That exact clip is what was
saved as `campy walk` and what the new default was derived from, so the
cape-push channels carry into the new default. Existing
`bended up comedic arms and walk`, `... - fixed campy` (and `_r4` /
`_r5_capepush` variants) are untouched.

## 1) Campy walk saved exactly

`campy walk` is a deep copy of `walk_clean_r5_capepush` sharing the same
samplers/accessors. Verified: channels equal, samplers equal, key times
equal, **max joint-position difference over all 148 nodes × 34 frames =
0.0 m**. It is the current walk, byte-equivalent, under the exact name the
user asked for.

## 2) Audit — what was actually wrong (measured, per frame)

Conventions: character faces −Z, left = −X, swing + = arm forward of
straight-down, abduction + = away from torso. Full tables in
`reports/audit_before.txt` / `reports/walk_fix_report.json`.

### Reference ranges used

- Anatomical ROM (AAOS reference values, via Physio-pedia "Range of Motion
  Normative Values", https://www.physio-pedia.com/Range_of_Motion_Normative_Values):
  shoulder flexion 180°, extension 40–60°, abduction 160–180°, internal
  rotation 70°, external 90°; elbow flexion 140–150°, extension 0°;
  forearm pronation/supination 80–90° each; wrist flexion 60–80°,
  extension 60–70°, radial deviation 20°, ulnar deviation 30°.
- Gait arm swing (adult 3D gait literature summary): shoulder
  flexion–extension excursion ~20–25° total at comfortable speed, elbow
  flexion–extension motion ~15–30° in flexion, wrist motion ~10°
  palmar/dorsiflexion and deviation. A heroic character can exceed these
  somewhat; a default walk should be in this neighbourhood, not at
  end-range.
- Humanoid-rig practice (Mixamo/Unity Humanoid/Maya HIK style): T-pose
  bind, arms hang to the sides with palm facing the thigh (neutral
  pronation), slight elbow bend forward, wrist neutral continuation of
  the forearm. This rig's bind is exactly that family: T-pose, arms
  horizontal (91° from down), elbows straight (0°), wrist deviation 4°
  (near-neutral), palms down in T-pose.

### Defects found in the current default walk (`walk_clean_r5_capepush`)

1. **Wrist bent 90.000° sideways on every frame** (both hands, min = mean
   = max = 90.000°). Hand direction is horizontal (94–115° from straight
   down) while the forearm points down/forward — fingers splayed flat
   out to the sides/front. That is ~3–4.5× the AAOS radial/ulnar
   deviation limit (20°/30°) and ~9× normal gait wrist motion (~10°).
   This is the "wrists hitting an unnatural bend" the user named. Same
   constant 90.000° in idle, talk and run clips.
2. **Palms facing down, not to the thigh**: palm-up component mean −0.79
   (palm-down), palm-inward ≈ 0. Combined with the flat horizontal
   hands this reads as a waiter/zombie tray pose. Anatomical neutral at
   the side is palm-to-thigh; palm-down at the side is near end-range
   pronation (AAOS 80–90°).
3. **Elbows folded too much for a walk**: flexion L 15–71° (mean 37°),
   R 10–54° (mean 29°), forearm swing reaching +70°/+68° (forearm
   pointing well forward at peak, hands rising to y≈1.03 m). Gait elbow
   motion is ~15–30°. Bend *direction* is actually correct (forearm
   deviation vector 0.90–0.94 forward — it folds forward, not backward);
   the fold amount + flat hands is what reads as "bent up/backwards".
4. **Arm swing biased backward, left arm never comes forward**: upper-arm
   swing L −20.8°…+0.7° (mean −8.5°), R −20.4°…+15.3° (mean −2.0°).
   Normal reciprocal swing crosses neutral both ways; the left arm
   swinging only behind him is a big part of the campy read.
5. **Arms pinned to the torso**: abduction mean 1.6° both sides, min
   −3.7°/−6.5° (upper arm crossing into the torso line). With his
   lats/cape the arms need ~8–12° clearance to hang visibly at his sides.
6. **Shoulder girdle rolled forward + asymmetric (the "crumple")**: arm
   joint forward of chest L +53 mm mean (bind pose: −19 mm, i.e. ~72 mm
   of protraction), R +10 mm; height above chest L +40 mm vs R +17 mm
   (bind +57/+55 mm) — left shoulder rolled forward and up relative to
   right. Idle is worse asymmetric the other way (L −22 mm fwd/−2 mm
   above, R +41/+50 mm: a one-sided shrug).
7. **Torso itself is NOT compressed**: trunk forward lean mean −0.6°
   (range −2.1…+1.4°), spine segment bends 2–5°, chest–hip distance
   0.269 m constant (bind 0.246 m — no compression; if anything the
   animated spine is straighter than bind). The crumpled read comes
   from defects 1–6 (rolled shoulders + pinned/folded arms + flat
   hands), not from the spine. Head: pitch mean +4.5° up, yaw mean
   −11.6° (looking to his left through the walk) — left as authored
   acting, not touched.
8. Idle (`idle_r5_capepush`) has the same pose defect: wrist 90.000°
   constant, hands 101–109° from down, palm-down (−0.90), elbows
   ~28–30° folded, abduction 0.3°/3.9°, asymmetric shoulders (above).

### Root cause (from the bone data, not guessed)

- **Hand bone axis / retarget offset**: in every "clean" clip the Hand
  local rotation sits ~92.5° (sd ≈1°) from its rest rotation about a
  near-constant local −Z axis, and the resulting wrist deviation is
  exactly 90.000° regardless of arm pose. A constant, pose-independent
  90° is the signature of animation copied from a source rig whose hand
  bone axis differs by 90° from this rig's (this rig: fingers along
  hand-bone +Y, wrist near-neutral at rest, 4° deviation). The walk
  timing is fine; the hand orientation offset was baked into every clip.
- **Forearm pronation offset**: palm-down at the side requires the
  forearm twist correction measured in the fix (mean +77° L / −58° R in
  walk, +48°/−67° in idle) to bring the palm to the thigh — i.e. the
  retarget also carried a large constant pronation. The elbow hinge
  itself is consistent: ForeArm local rotation axis is exactly constant
  across frames (sd 0.000; L [−0.899, 0, −0.439], R [0.899, 0, −0.437]),
  so the pole/hinge is not broken — flex amount and twist are.
- **Shoulder/arm pose offsets**: Arm local rotation ~82–88° from rest
  (T-pose arm brought down, expected) but with the swing centred behind
  neutral and abduction ~0, plus Shoulder local ~24° from rest rolling
  the girdle forward asymmetrically. These are pose/retarget-centring
  errors, not rig breakage: rest pose, bone lengths and hinge axes are
  clean, which is why a pose-level correction (not a re-rig) is the
  right fix.

## 3) Fix — new default walk + corrected idle

Deterministic per-frame pose correction (`scripts/apply_fix.py`, PARAMS
documented in-file). Only 13 rotation channels are rewritten (Spine1,
Spine2, Neck, and per side Shoulder/Arm/ShoulderHelper/ForeArm/Hand);
hips, legs, feet, root motion, cape bones, fingers, jaw, head, morph
weights and all key times are the original channels verbatim. Remaps are
monotonic in the source angles, so swing/elbow phase and timing are the
source clip's own. Steps per frame: small trunk-lean correction with
neck counter-rotation (head world orientation preserved exactly);
shoulder girdle retracted/levelled about the clavicle; upper-arm swing
re-centred about neutral (L amplitude scaled ×1.55 since it was stunted
and back-only, R ×1.05) with abduction centred at 10°; elbow flex damped
to centre 22°; forearm twist so palm faces thigh; wrist to neutral
continuation of the forearm (+2° slight flexion, coupled to elbow
phase); residual hand twist. Idle uses the same correction with idle
targets (swing centre −1°, abduction 8°, elbow centre 18°).

### Before → after (walk, min / mean / max)

| measure | before | after (`walk_default_r6`) |
|---|---|---|
| wrist deviation | 90.0 / 90.0 / 90.0° | 1.3 / **2.3** / 4.0° |
| hand direction from down | 89–115° (horizontal) | mean 25.8° (hangs down/forward) |
| palm inward (1 = to thigh) | −0.04 / −0.03 mean | **0.96 / 0.96 mean** |
| palm up (−1 = palm down) | −0.79 mean | +0.01 mean |
| upper-arm swing L | −20.8 / −8.5 / +0.7° | −19.0 / **0.0** / +14.3° |
| upper-arm swing R | −20.4 / −2.0 / +15.3° | −19.3 / **0.0** / +18.2° |
| abduction L / R | mean 1.6° / 1.6° | mean **10.0° / 10.0°** |
| elbow flex L | 15 / 37 / 71° | 15 / **22** / 34° |
| elbow flex R | 10 / 29 / 54° | 15 / **22** / 31° |
| forearm swing peak | +70° / +68° | +48° / +49° |
| arm joint fwd of chest L | +53 mm mean | **+6 mm mean** |
| arm joint fwd of chest R | +10 mm mean | **+2 mm mean** |
| shoulder height above chest | L +40 / R +17 mm | L +36 / R +33 mm (level) |
| trunk forward lean | −0.6° mean | +0.7° mean (upright) |
| head pitch/yaw | +4.5° / −11.6° mean | unchanged (max diff 2e-6°) |

Idle after: wrist 90.0° → 3.2° mean, palm-inward 0.95, elbow 28–30° →
18° mean, abduction 8°, shoulders levelled (fwd ≈0 mm both, above
+30/+33 mm), trunk lean 2.6° → 2.1°, head orientation unchanged.

### Non-regression verification (`reports/verify.json`)

- Append-only: original binary chunk is an exact prefix; all 46
  pre-existing animations JSON-identical; meshes/nodes/materials
  identical. Talk/viseme/blink/smile clips and the 10 lip/cheek morphs +
  blink morphs are therefore unchanged by construction — the talking the
  user praised cannot regress from this lane.
- `walk_default_r6`/`idle_default_r6`: only the 13 intended rotation
  channels changed; key times identical to source; **hips+legs max
  position difference vs source = 0.0 m** (leg cycle, foot timing and
  root motion untouched); head orientation max difference 2e-6°.

### Eye check (stills + video frames read by this lane)

Front/side/back stills (`proof/after_*.png`, contact sheet): new default
hands hang at his sides/front, fingers pointing down, palms to thigh,
elbows with a slight forward bend, arms swing forward and back, shoulders
level and back, torso upright, cape undisturbed from the back. Campy
walk stills match the pre-fix walk exactly (flat splayed hands preserved
as the saved campy variant). Idle default stands with hands at sides
instead of flat tray hands.

## Coordinator merge instructions (lane A round-6 GLB)

Do not merge this proof GLB's binary into lane A's file. Instead run, on
lane A's final round-6 GLB:

```
python3 scripts/apply_fix.py --in <laneA_round6.glb> \
    --out <laneA_round6_walkfix.glb> --report walk_fix_report.json
```

It appends the same 3 clips and touches nothing else, so brow morphs,
cape work and any new clips survive. It auto-falls-back through
`walk_clean_r5_capepush → walk_clean_r4 → walk_clean → walk` and
`idle_r5_capepush → idle_r4 → idle` (override with `--source-walk` /
`--source-idle` if lane A renamed the default walk). If the target GLB
already contains `campy walk`/`walk_default_r6`/`idle_default_r6` it
refuses to overwrite unless `--replace-existing` is passed. Because the
correction re-centres from measured source means, it stays correct if
lane A changed walk timing; if lane A already fixed the wrist, the remap
still lands in the same target ranges (wrist ≈2–3°, palm to thigh).
Runtime here: ~7 s CPU.

## Honest remainders / defects not fixed in this lane

- **Talk/wave/laugh/run clips still carry the constant 90° wrist +
  pronation offset** (measured: talk and run also exactly 90.000°).
  Scope here was walk + idle and not regressing the praised talking;
  the same correction should be applied to those clips as a follow-up
  wave with its own video proof, since gesturing hands will change
  orientation (palm-to-thigh targets only suit arms-at-sides clips;
  gesture clips need wrist-neutral-only correction, preserving gesture
  palm direction).
- Fingers keep their source curl (~18° mean) and look fairly straight/
  splayed at rest; no finger re-pose was in scope.
- Head yaw −11.6° through the walk (looking left) kept as authored.
- Trunk lean after is +0.7° mean — upright, not an athletic forward
  lean; if the user wants more drive, `trunk_lean_delta_deg` is the one
  knob (currently 3.1, of which ~1.3° reaches the neck–hip line).
- Proof render is the lane-A software painter (no Blender/Godot import
  check on this VM, same caveat as round 5); clips are standard glTF
  rotation channels on existing nodes.
- Cape attachment drape penetration (round-5 known remainder) unchanged;
  shoulder retraction moves the arm joints ~47 mm back on the left, cape
  channels untouched, back-view stills show no new detachment.

## Suggested percentages (proof-backed, this lane only)

Cape Tripo rig 92 → **93** (wrist/pronation/shoulder pose defect root-
caused and corrected at pose level on walk+idle, campy variant preserved
exactly; talk/run/wave still carry the offset), motion 95 → **96**
(default walk now swings reciprocal with neutral wrists/palms in gait
ranges, legs/root byte-identical, idle corrected; gesture clips pending
the same treatment), cloth/cape 91 unchanged, mouth/blinks 96 unchanged
(verified byte-identical). User verdict on the new default walk pending —
that, not these numbers, decides whether it becomes his main walk.
