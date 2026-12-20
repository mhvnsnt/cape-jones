# Broadcast rig contract (owner Dec19 18:07+18:10 CST, all 2D rigs)

# BROTHERMAN rig v5 — locked swaps + armpit underlap (Dec 19, 2026)
Owner 18:05/18:07 CST: v4 closer; hands/head flipping orientation + changing
scale, armpit open gap. Broadcast contract for all 2D rigs.

## Fixes
- Locked swap registry (`rig5.py`): one scale/mirror/anchor per kind+side,
  computed once from measured alpha bboxes. Hand canonical ink width 86px
  (point 118), head canonical 188px chin-seated. Wristband cropped off swap
  art (forearm carries band). No per-pose handang/flip/scale overrides.
- Orientation locked to forearm (fingers continue forearm, wrist bend 0).
  Mirror baked into L/R art in registry; transforms positive scale only,
  single-axis (Z) Euler rotation + translation.
- Armpit ball-socket stretch underlap: skin/shade fan torso->inner upper
  arm behind arm+torso, auto-patch fills wedge. Sweep gate 0-150deg zero
  background samples inside wedge (`proof/contract-gate-v5.json` PASS).
- Dual GP overlays: skeleton overlay and full-linework overlay kept as
  separate layers/files, used together; combined toggle sheet
  `proof/dual-gp-overlays.jpg`. Standard for all characters.
- Gates: swap scale >3% from canonical FAIL, wrist bend >90 FAIL,
  armpit gap FAIL, pose suite idle/flex/laugh/grab-point renders.
  `gate_v5.py` + `contract_gate.py` PASS.

## Tool evaluation (agent-controllable)
Harmony/Moho/Spine: broadcast standard but proprietary GUI/licence, not
agent-scriptable here. OpenToonz: open, GUI-centric. Blender GP + coa_tools
concept + Rigby2D-style cutout: Blender is scriptable (GP overlays already
.blend in repo). Wired best route: Blender GP dual overlays + versioned
Python rig data/gates in repo (deterministic, agent-controllable), pieces
clean shaped alpha, pivots in rig data only. Status NOT APPROVED pending verdict.

## Skinning opt-in (owner Dec19 18:10 CST)
Mesh skinning armpit ONLY for BROTHERMAN / characters+areas owner specifies.
Some rigs different setup; skinning can stretch wrong area (e.g. chest
instead of armpit). Per-character opt-in registry, default = overlap
auto-patch underlap. Registry: `skinning-opt-in.json`.
