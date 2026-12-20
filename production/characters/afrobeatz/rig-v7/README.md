# AfroBeatz rig v7 APPROVED (owner Dec 20 2026 12:56 CST)

Everything perfect in v6 except hands/wrist attachment. Face v5 approved
form exact unchanged; chain+blade unchanged present every frame.

Root cause measured: wrist landmark (36,1096) sat 11 src px off forearm
art centerline (sensed distal centroid 24.5,1096, width 31; left 261,1096
width 30), and hand prox anchors were guessed fractions (grab centroid
35px off axis). Hands anchored offset: stub peeking, clipping, not flush.

Fix = universal wrist attachment standard (WRIST-STANDARD.md): sensed
forearm distal centroid/width, sensed hand proximal centroid/width
(iterated alpha sensing), centroid anchored on forearm centerline with
overlap 0.45*forearm width under forearm, axis collinear + wrist bend,
native hands pivot at sensed centroid.

Gate PASS proof/gate-v7.json: junction band background 0/119 samples
every pose both sides, overlap 13.5-14 src px, border alpha 0, white
fringe 0, nose diff 0, eye/mouth covered 1.0, chain/blade gold gated.
APPROVED highest version Dec 20 12:56 CST (intro v5 verdict: rigs look
good, no crop window, hand scaling good). v1-v6 SUPERSEDED; use v7 only.
