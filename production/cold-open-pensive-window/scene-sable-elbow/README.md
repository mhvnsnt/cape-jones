# Sable elbow/forearm upgrade (Dec 20, 2026)
Owner Dec 20 12:31 CST: eye fix good; cleanly attach elbow upper arm to
forearm/lower arm, forearm layer BEHIND bicep/upper arm, fit cleaner in
every scene/clip, upgraded rig arms move cleaner. Also push all work
(cold open, storyboard, Episode 1, Immortal Kombat) to repo main and
ping other agents to pick up from here, no new-direction drafts.

## Measured root cause
Upper-arm elbow joints were off the distal centerline: L joint (37.0,159)
vs sensed distal-30px centroid (27.5,159.1) = 9.5px off; R joint
(82.0,162.8) vs sensed (92.1,159.7) = 10.1px off. Forearm pivots also
off prox centroid x (72.7 vs 75.5; 28.0 vs 25.2), and forearm z=45 drew
IN FRONT of bicep z=20.

## Fix at rig source (every scene/clip picks it up)
production/cold-open-pensive-window/rigs-golden/sable/rig.py:
- elbow joints = sensed distal centroids L (27.5,159.1) R (92.1,159.7)
- forearm pivots x = sensed prox centroids L 75.5 R 25.2 (y kept for
  socket overlap under bicep)
- forearm z 45 -> 19: BEHIND bicep/upper arm (z20), elbow underlap
  socket behind both. Hands stay front (z46).
- Eye fix from 7c679c8b58 retained exact (joints 96,126 / 159,126).
Proof: poses-elbow.jpg neutral/arms_up/flex/dance eye-checked flush,
forearm behind bicep in flex, no gap/kink; sweep video sable-elbow-sweep.mp4.
Status: NOT APPROVED pending owner verdict (Sable neck-fix verdict also pending).
