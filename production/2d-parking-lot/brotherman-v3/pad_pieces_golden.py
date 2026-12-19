#!/usr/bin/env python3
"""Golden padding pass: no piece/swap alpha may touch its image border
(square crop / invisible window, owner law 2026-12-19). Pads every PNG in
rig_v3.json by PAD px transparent and shifts offsets; art pixels unchanged,
rest pose identical. Also drops detached background specks (<200px, not the
largest component). Idempotent."""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
PAD = 10


def main():
    spec = json.load(open(os.path.join(HERE, "rig_v3.json")))
    for group in ("pieces", "swaps"):
        for name, v in spec.get(group, {}).items():
            path = os.path.join(HERE, v["file"])
            im = Image.open(path).convert("RGBA")
            a = np.array(im)
            lab, n = ndi.label(a[..., 3] > 40)
            if n > 1:
                sizes = np.bincount(lab.ravel()); sizes[0] = 0
                keep = (lab == sizes.argmax()) | (sizes[lab] >= (1500 if name in ("Torso","Pelvis") else 500))
                a[..., 3] = np.where(keep, a[..., 3], 0)
                im = Image.fromarray(a, "RGBA")
            border = (np.array(im)[0, :, 3] > 8).any() or (np.array(im)[-1, :, 3] > 8).any() \
                or (np.array(im)[:, 0, 3] > 8).any() or (np.array(im)[:, -1, 3] > 8).any()
            if border:
                out = Image.new("RGBA", (im.size[0] + 2 * PAD, im.size[1] + 2 * PAD), (0, 0, 0, 0))
                out.alpha_composite(im, (PAD, PAD))
                out.save(path)
                v["offset"] = [v["offset"][0] - PAD, v["offset"][1] - PAD]
                print(name, "padded", out.size, "offset", v["offset"])
            else:
                im.save(path)
                print(name, "already clear")
    json.dump(spec, open(os.path.join(HERE, "rig_v3.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
