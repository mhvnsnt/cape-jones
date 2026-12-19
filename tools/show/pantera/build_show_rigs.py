"""Build every Pantera show rig listed in characters/pantera/show-rig/pantera_attires.json.

python build_show_rigs.py --wh <western-heart checkout> --py <python with bpy> --work <scratch dir> [--only id,id]

For each attire: (meshopt decode if needed) -> pantera_rig.py with the
attire's mesh_front, weight repair and all King clips -> .blend in the scratch
dir, show GLB in characters/pantera/show-rig/glb/<id>.glb, report in
characters/pantera/show-rig/reports/<id>.json. Checks the source sha256 first.
"""
import argparse, hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SR = os.path.join(REPO, "characters", "pantera", "show-rig")
ap = argparse.ArgumentParser()
ap.add_argument("--wh", required=True); ap.add_argument("--py", required=True)
ap.add_argument("--work", required=True); ap.add_argument("--only", default="")
ap.add_argument("--no-export", action="store_true")
a = ap.parse_args()
man = json.load(open(os.path.join(SR, "pantera_attires.json")))
os.makedirs(a.work, exist_ok=True); os.makedirs(os.path.join(SR, "glb"), exist_ok=True)
anim = os.path.join(a.wh, man["anim_source"]["path"])
for at in man["attires"]:
    if a.only and at["id"] not in a.only.split(","):
        continue
    src = os.path.join(a.wh, at["source"])
    h = hashlib.sha256(open(src, "rb").read()).hexdigest()
    if h != at["sha256"]:
        sys.exit("source changed for %s: %s (manifest %s) - re-check before building" % (at["id"], h, at["sha256"]))
    if "meshopt" in at.get("note", ""):
        dec = os.path.join(a.work, at["id"] + "-decoded.glb")
        if not os.path.exists(dec):
            subprocess.check_call(["npx", "-y", "@gltf-transform/cli@4", "copy", src, dec])
        src = dec
    cmd = [a.py, os.path.join(HERE, "pantera_rig.py"), src, anim, os.path.join(a.work, at["id"] + ".blend"),
           "--fixweights", "--allclips", "--front", at["mesh_front"],
           "--report", os.path.join(SR, "reports", at["id"] + ".json")]
    if at.get("rest_align") is False:
        cmd += ["--noalign"]
    if at.get("posture_back_deg"):
        cmd += ["--posture", ",".join("%s:%g" % kv for kv in at["posture_back_deg"].items())]
    if not a.no_export:
        cmd += ["--export", os.path.join(SR, "glb", at["id"] + ".glb")]
        if at.get("export_decimate"):
            cmd += ["--decimate", str(at["export_decimate"])]
    print(" ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if l.startswith("REPORT")]
    print(at["id"], "ok" if line else "FAILED", flush=True)
    if not line:
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)
