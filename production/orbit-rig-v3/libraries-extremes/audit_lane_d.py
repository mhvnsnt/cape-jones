#!/usr/bin/env python3
"""Lane D audit: outfit/skin swap registry+validator, cast rollout audit.
Honest counts only; template-derived != measured; candidate != approved.
— Muse Cape (complete rig lane D)"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "libraries-extremes")

# ---- outfit/skin swap system: every swap MUST share slot pivot/scale/z ----
# Slots from Cape front piece set; z = layering-law order (cape back -> hands front)
SLOTS = [
    ("cape", "assets/drawn-pieces-front/cape.png", [0.50, 0.08], 1.0, 10),
    ("leg_L", "assets/drawn-pieces-front/leg_L.png", [0.50, 0.05], 1.0, 20),
    ("leg_R", "assets/drawn-pieces-front/leg_R.png", [0.50, 0.05], 1.0, 20),
    ("boots", "assets/drawn-pieces-front/boots.png", [0.50, 0.05], 1.0, 25),
    ("torso", "assets/drawn-pieces-front/torso.png", [0.50, 0.92], 1.0, 40),
    ("arm_L", "assets/drawn-pieces-front/arm_L.png", [0.50, 0.06], 1.0, 50),
    ("arm_R", "assets/drawn-pieces-front/arm_R.png", [0.50, 0.06], 1.0, 50),
    ("hand_L", "assets/drawn-pieces-front/hand_L.png", [0.50, 0.05], 1.0, 60),
    ("hand_R", "assets/drawn-pieces-front/hand_R.png", [0.50, 0.05], 1.0, 60),
    ("face", "assets/drawn-pieces-front/face.png", [0.50, 0.50], 1.0, 70),
    ("eyes", "assets/drawn-pieces-front/eyes.png", [0.50, 0.50], 1.0, 80),
    ("mouth", "assets/drawn-pieces-front/mouth.png", [0.50, 0.50], 1.0, 85),
]
registry = {
    "system": "outfit/skin swap: same slot => identical pivot(normalized), scale, z; "
              "validator FAILS any swap that drifts. Clean alpha only, no square "
              "crop/window, no crossfade, UNUSED blocklist enforced at gate.",
    "character": "cape-jones", "angle": "front",
    "missing_slots": ["pelvis", "head_cowl (not in current drawn-pieces-front set; genuinely missing, other lane)"],
    "base_status": "drawn-pieces-front = CANDIDATE (drawn pieces lane, owner verdict owed); "
                   "swap system is prep, not an approved outfit",
    "slots": {n: dict(default_file=f, pivot=p, scale=s, z=z, swaps=[])
              for n, f, p, s, z in SLOTS},
    "sable_roxie": {
        "audit": "Sable/Roxie default outfit: 39 cells each MISSING "
                 "(RIG-COMPLETENESS-CHECKLIST D; pivots gaps). Golden rig parts exist "
                 "in repo (production/cold-open-pensive-window/rigs-golden/: sable 33 "
                 "part files, roxie 29) but canonical40 gate-FAILED "
                 "(RIG-TEMPLATE-CAST-ROLLOUT) => NO approved base to generate from.",
        "action": "VERDICT FLAG: generation NOT done. Owner call: approve a Sable/Roxie "
                  "identity-locked base first, then generate default40 + outfit swaps "
                  "on this same pivot/scale/z contract.",
        "generated": 0},
}
def validate(reg):
    errs = []
    for name, slot in reg["slots"].items():
        if not os.path.exists(os.path.join(ROOT, slot["default_file"])):
            errs.append(f"{name}: default missing {slot['default_file']}")
        for sw in slot["swaps"]:
            for k in ("pivot", "scale", "z"):
                if sw[k] != slot[k]:
                    errs.append(f"{name}/{sw['id']}: {k} drift {sw[k]} != {slot[k]}")
    return errs
errs = validate(registry)
registry["validator"] = dict(result="PASS" if not errs else "FAIL", errors=errs,
                             swaps_registered=0,
                             note="0 alternate outfits registered yet -- system ready, art owed")
os.makedirs(os.path.join(LIB, "outfit-skin"), exist_ok=True)
json.dump(registry, open(os.path.join(LIB, "outfit-skin/registry.json"), "w"), indent=1)

# ---- cast rollout audit (orbit-rig-v3 local truth + repo tree hits) ----
bank = json.load(open(os.path.join(ROOT, "assets/banks/bank.json")))
def bank_n(k):
    v = bank.get(k, {}); return len(v) if isinstance(v, (dict, list)) else 0
cast = {}
APPROVED_CELLS = {"cape-jones": "1 + 8 pupil-variant", "brotherman": 2, "afrobeatz": 1,
                  "sable": 1, "velvet": 1, "roxie": 1, "pantera": 1, "jerome": 1}
REPO_HITS = {"brotherman": 1895, "afrobeatz": 351, "sable": 267, "velvet": 241,
             "roxie": 228, "pantera": 106, "jerome": 252, "chowder": 57}
for name in ["cape-jones", "brotherman", "afrobeatz", "sable", "velvet", "roxie",
             "pantera", "jerome"]:
    piv = json.load(open(os.path.join(ROOT, f"assets/pivots/{name}-pivots.json")))
    dirs = piv.get("directions", {})
    cast[name] = dict(
        pivot_directions=len(dirs),
        joints_per_direction={k: len(v.get("joints", {})) for k, v in dirs.items()},
        pivot_method="measured 8-dir" if name == "cape-jones" else "TEMPLATE-DERIVED front only (not measured)",
        banks=dict(eyes=bank_n("eyes"), mouths=bank_n("mouths"), brows=bank_n("brows"),
                   hands=28, cape=26) if name == "cape-jones" else
              dict(eyes=0, mouths=0, brows=0, hands=0, cape=0,
                   note="no banks in orbit-rig-v3; owed per template"),
        approved_cells=APPROVED_CELLS[name],
        repo_path_hits=REPO_HITS.get(name),
        gaps=piv.get("gaps") or ["per-angle expressions", "FLA/Animate verify",
                                 "production shot proof"],
        status="NOT COMPLETE")
cast["chowder"] = dict(pivot_directions=0, banks=dict(eyes=0, mouths=0, brows=0, hands=0),
                       approved_cells=0, repo_path_hits=57,
                       gaps=["no 40-sheet yet", "no pivots", "no banks"], status="NOT COMPLETE")
audit = dict(
    existing_libraries=dict(
        tricks_pieces=len(os.listdir(os.path.join(ROOT, "assets/tricks/pieces"))),
        tricks_note="76 = 4 generated-drawn keys + 72 transform-derived (manifest); "
                    "transforms NEVER counted as drawn extremes",
        hands="28 (12 FLA + 16 generated)", cape_cycle="12-frame + parts",
        expressions_generated=12,
        lane_d_new_candidates=dict(extremes=8, hand_depth=8,
                                   status="CANDIDATE awaiting owner verdict")),
    cast=cast,
    verdict_flags=[
        "Sable/Roxie: no approved base (canonical40 gate-failed, 39 default cells each "
        "missing) -- generation withheld, owner verdict needed",
        "Extremes/hand-depth candidates: owner verdict per sheet before any lock",
        "Cast: nobody complete; BROTHERMAN next per template queue after Cape verdict"],
    sign="— Muse Cape (complete rig lane D)")
os.makedirs(os.path.join(LIB, "cast"), exist_ok=True)
json.dump(audit, open(os.path.join(LIB, "cast/cast-audit.json"), "w"), indent=1)
print("validator", registry["validator"]["result"], "cast", len(cast),
      "banks cape", cast["cape-jones"]["banks"])
sys.exit(1 if errs else 0)
