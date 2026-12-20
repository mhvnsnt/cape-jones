# AfroBeatz rig v6 CANDIDATE (owner Dec 20 2026 01:25 CST)

Face perfect in v5: approved face rigging form saved exact, unchanged in v6
(eyes anchor 146,687; mouth widths shout56/o44/grin58/rest56; nose diff 0).

Fixes:
- Hands scale/rotate: root defect was one ink-width canonical (62) for
  differently oriented swap pieces, shrinking point/open hands to half
  native length, rotation ignoring authored orientation. v6 per-type
  canonical proximal-to-distal length vs native hand 98 src px
  (point100/open98/grab86/fist72), authored distal vector rotated to
  forearm axis, wrist bend clamped +-35deg, proximal anchor at wrist
  under forearm. Universal hand standard in HAND-STANDARD.md, gated.
- Chain/blade: v5 chain piece was truncated, long gold blade up to the
  shoulder missing whole time, chain-off segment read as disappearing.
  v6 chain piece re-extracted full from approved concept front
  (chain links + crossguard + handle + long blade + scabbard), present
  every frame, blade and neck-chain gold gated per pose and swing sweep.
  Chain-off remains a scene-level toggle only (idle_nochain pose).

Gate PASS proof/gate-v6.json. NOT APPROVED pending owner verdict;
v5 approved face form remains approved, v6 candidate supersedes only
on owner approval.
