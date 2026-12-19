"""Morph-target gate for Cape Jones GLBs (Spawn quality wave 2).

Counts morph targets per mesh, peak simultaneous active morphs per clip,
and that protected face morphs (visemes, blink, smile/cheek/brow) exist.
Fails if any mesh exceeds --limit (default 116, the round-8 cape count:
zero headroom, so one more cape morph must go through the Spawn variant
in make_spawn_variant.py or raise the limit with engine evidence).
Spawn is not three.js (spawn/DEVLOG.md: spawn's own glb player, WGSL);
no morph limit is documented in this repo, so 116 is treated as the
ceiling until Spawn engine evidence says otherwise. For reference,
three.js >=r133 uses morph textures on WebGL2 (no 8-target cap).
Usage: morph_gate.py model.glb [--limit 116]
"""
import argparse, json, struct, sys
import numpy as np

PROTECTED = ["viseme_A","viseme_E","viseme_I","viseme_O","viseme_U",
             "viseme_MBP","viseme_FV","viseme_S","smile","cheek_raise",
             "brow_raise","brow_frown","brow_sad","blink_L","blink_R"]

def load(path):
    d = open(path, "rb").read()
    ln = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20+ln]); off = 20+ln
    bln = struct.unpack("<I", d[off:off+4])[0]
    return g, d[off+8:off+8+bln]

def weights(g, bin_, acc_i, n):
    a = g["accessors"][acc_i]; bv = g["bufferViews"][a["bufferView"]]
    v = np.frombuffer(bin_, dtype="f4", count=a["count"],
                      offset=bv.get("byteOffset", 0)+a.get("byteOffset", 0))
    return v.reshape(-1, n)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("glb")
    ap.add_argument("--limit", type=int, default=116); a = ap.parse_args()
    g, bin_ = load(a.glb); fail = []
    node_mesh = {i: n.get("mesh") for i, n in enumerate(g["nodes"])}
    all_names = []
    for mi, m in enumerate(g["meshes"]):
        names = m.get("extras", {}).get("targetNames", [])
        count = len(m["primitives"][0].get("targets", []))
        all_names += names
        peak_active, peak_clip = 0, ""
        for anim in g.get("animations", []):
            for c in anim["channels"]:
                if c["target"]["path"] == "weights" and node_mesh.get(c["target"]["node"]) == mi and count:
                    w = weights(g, bin_, anim["samplers"][c["sampler"]]["output"], count)
                    act = int((np.abs(w) > 1e-4).sum(1).max())
                    if act > peak_active: peak_active, peak_clip = act, anim["name"]
        head = a.limit - count
        print(f"{m['name']}: {count} morphs, headroom {head} vs limit {a.limit}, "
              f"peak active/frame {peak_active} ({peak_clip})")
        if count > a.limit: fail.append(f"{m['name']} {count} > limit {a.limit}")
        if len(names) != count: fail.append(f"{m['name']} targetNames {len(names)} != targets {count}")
    missing = [n for n in PROTECTED if n not in all_names]
    if missing: fail.append(f"protected morphs missing: {missing}")
    else: print(f"protected face morphs: all {len(PROTECTED)} present")
    if fail:
        print("GATE FAIL:", "; ".join(fail)); sys.exit(1)
    print("GATE PASS")

if __name__ == "__main__":
    main()
