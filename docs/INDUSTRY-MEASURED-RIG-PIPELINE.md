# Industry measured rig pipeline
# Industry measured rig pipeline — Dec 20 2026 (owner 20:08 CST)
Status: NOT APPROVED pending owner verdict. Approved front/side rigs unchanged.

Answer to "how measure perfectly, no manual, no AI shots in the dark":
1. Whole-figure reference per direction first (Toon Boom Harmony 360 turnaround
   standard: peg hierarchy, permanent pivots on pegs at anatomical joints,
   drawing swaps per angle, overlap at joints).
2. Landmarks COMPUTED, never eyeballed: DWPose RTMW-x-l whole-body 133pt
   (rtmlib/onnxruntime, Apache-2.0) on every direction. MediaPipe Pose Heavy
   is the documented alternate (needs libEGL, absent on this VM — DWPose used).
3. Grease Pencil overlays COMPUTED from pixels, separate + combined:
   skeleton = landmark bones; full = ink mask (lum<70) + shadow mask
   (70<=lum<140) + medial-axis silhouette skeleton (scikit-image skeletonize).
4. Canonical normalization similarity-only (uniform scale + translation):
   height 1400, baseline 1460, center aligned. No distortion, ever.
5. View-aware consistency gate: limb segment lengths normalized by height
   must agree across all 8 directions; shoulder/hip WIDTH foreshortens in
   side views by design and is not gated as error. Landmarks outside the
   silhouette bbox or visibility<0.3 are REJECTED, never used as pivots.
6. Spine/Harmony rig rules wired as law: root at ground, hierarchy
   pelvis>spine>chest>neck>head, shoulder>upper>fore>hand, hip>thigh>shin>foot;
   IK chains legs/arms with bend direction; mesh weights sum 1.0, smooth
   gradient at joints; draw-order keys for arm front/behind (arms-front law).

Measured results (proof/gate-measured.json, measurements/measurements.json):
- BROTHERMAN 8/8 pose found; torso segment deviation 3.5-5.8%, thigh/shin
  7.6-11.2%, upper arm 8.2-12.6%, forearm 18.8-20.2% (worst = forearm,
  the small-off the owner sees; next rebuild targets forearm canonical length).
- Cape Jones 8/8 pose found; limb deviation 5.7-19.5%; foot landmarks
  rejected in both 3Q-front dirs (cape occludes feet) — audit in
  proof/landmark-validity-audit.json, feet placed from silhouette baseline.
- Corrected normalized directions in corrected/, GP sheets + turntables proof/.

CAPE EYES LAW (owner Dec 20 20:11 CST): Cape pupils only sometimes, for
expression / universe-language beats. Default 90% white eyes, Batman/Robin
mask-eye style: solid white eye shapes, no pupils/irises. Pupil variant is
an expression swap only, never the default rig face.

Reproduce: venv with rtmlib onnxruntime opencv-python-headless scikit-image;
python measure_rig.py && python proof_build.py && python make_proof.py
