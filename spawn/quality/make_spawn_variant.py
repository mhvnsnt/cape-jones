"""Spawn variant of the round-8 Cape GLB: cape 116 -> 37 morphs.

Round-8 cape sits exactly at the 116 ceiling (zero headroom, see
morph_gate.py). Every one of the 116 is driven by some clip (min peak
|weight| 0.43), so pruning the master would break the cape solve; the
master stays untouched. This variant is for the Spawn game only, whose
actor plays idle/walk/run/wave/talk_gesture/react_laugh + blink morphs
(spawn/game/actor.js) -- none of those clips drive cape morphs. It
keeps cape_drape_collision + the 36 cape_basis_* morphs (runtime-solver
basis) and drops the 79 per-clip cape_corr_* corrections, remapping
cape weight channels to the kept subset so r6/r7 clips still pose the
cape approximately. Body (13 viseme/smile/brow) and eyes (blink_L/R)
are untouched. Original GLB is never modified.
Usage: make_spawn_variant.py in.glb out.glb manifest.json
"""
import hashlib, json, struct, sys
import numpy as np
from morph_gate import load, weights

def main():
    src, dst, man = sys.argv[1], sys.argv[2], sys.argv[3]
    g, bin_ = load(src)
    cape = g["meshes"][1]; names = cape["extras"]["targetNames"]
    keep = [i for i, n in enumerate(names)
            if n == "cape_drape_collision" or "_basis_" in n]
    dropped = [n for i, n in enumerate(names) if i not in keep]
    prim = cape["primitives"][0]
    prim["targets"] = [prim["targets"][i] for i in keep]
    cape["extras"]["targetNames"] = [names[i] for i in keep]
    if "weights" in cape: cape["weights"] = [cape["weights"][i] for i in keep]
    bin_b = bytearray(bin_); remapped = 0
    for anim in g.get("animations", []):
        for c in anim["channels"]:
            if c["target"]["path"] == "weights" and c["target"]["node"] == 141:
                s = anim["samplers"][c["sampler"]]
                w = weights(g, bin_, s["output"], len(names))[:, keep].astype("<f4")
                while len(bin_b) % 4: bin_b.append(0)
                g["bufferViews"].append({"buffer": 0, "byteOffset": len(bin_b),
                                          "byteLength": w.nbytes})
                bin_b += w.tobytes()
                g["accessors"].append({"bufferView": len(g["bufferViews"])-1,
                    "componentType": 5126, "count": int(w.size), "type": "SCALAR",
                    "max": [float(w.max())], "min": [float(w.min())]})
                s["output"] = len(g["accessors"])-1; remapped += 1
    g["buffers"][0]["byteLength"] = len(bin_b)
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    bin_b += b"\0" * ((4 - len(bin_b) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(bin_b)
    with open(dst, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(bin_b), 0x004E4942)); f.write(bin_b)
    manifest = {"source": src.split("/")[-1], "variant": dst.split("/")[-1],
        "cape_morphs_before": len(names), "cape_morphs_after": len(keep),
        "kept": cape["extras"]["targetNames"], "dropped_count": len(dropped),
        "dropped": dropped, "cape_weight_channels_remapped": remapped,
        "body_morphs": len(g["meshes"][0]["extras"]["targetNames"]),
        "eye_morphs": g["meshes"][2]["extras"]["targetNames"],
        "variant_sha256": hashlib.sha256(open(dst, "rb").read()).hexdigest(),
        "variant_bytes": total,
        "note": "Spawn-game variant only; master round-8 GLB untouched. "
                "Dropped cape_corr_* are per-clip corrections for r6/r7 "
                "clips the Spawn actor does not play."}
    json.dump(manifest, open(man, "w"), indent=1)
    print(f"cape {len(names)} -> {len(keep)}, remapped {remapped} channels, {total} bytes")

if __name__ == "__main__":
    main()
