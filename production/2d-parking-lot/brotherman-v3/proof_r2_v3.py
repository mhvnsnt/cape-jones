"""Round 2 proof sheets for Rig Jones 3: mustache close-up (concept / round 1 /
round 2) and the swap library. Run: python3 proof_r2_v3.py [old_head.png]"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_v3 import Rig
import face_v3 as F

BG = (40, 30, 60, 255)


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 34], fill=(20, 15, 30))
    d.text((10, 8), text, fill=(255, 230, 120))
    return im


def closeup(old_head=None):
    r = Rig(); J = r.spec["joints"]; spec = r.spec
    concept = Image.open(os.path.join(HERE, spec["source"])).convert("RGB")
    box = (440, 372, 660, 536)
    cells = [label(concept.crop(box).resize((660, 492), Image.LANCZOS), "concept (metal horseshoe)")]
    if old_head and os.path.exists(old_head):
        c = Image.new("RGBA", concept.size, BG)
        r.draw(c, {}, at=tuple(J["waist"]))
        hp = spec["pieces"]["Head"]
        oh = Image.open(old_head).convert("RGBA")
        c2 = Image.new("RGBA", concept.size, BG); r.draw(c2, {}, at=tuple(J["waist"]), swaps={"Head": oh})
        cells.append(label(c2.convert("RGB").crop(box).resize((660, 492), Image.LANCZOS), "Rig Jones 3 round 1"))
    c = Image.new("RGBA", concept.size, BG)
    r.draw(c, {}, at=tuple(J["waist"]))
    cells.append(label(c.convert("RGB").crop(box).resize((660, 492), Image.LANCZOS), "Rig Jones 3 round 2: hair"))
    out = Image.new("RGB", (660 * len(cells) + 10 * (len(cells) - 1), 492), (20, 15, 30))
    for i, im in enumerate(cells):
        out.paste(im, (i * 670, 0))
    out.save(os.path.join(HERE, "proof", "rj3-mustache-closeup.jpg"), quality=92)


def library():
    r = Rig(); J = r.spec["joints"]
    heads = [None, "Head_fullhair", "Head_bandana"]
    names = ["bald top (approved)", "Head_fullhair", "Head_bandana"]
    cells = []
    for h, n in zip(heads, names):
        c = Image.new("RGBA", (1120, 1100), BG)
        sw = {"Head": h} if h else {}
        r.draw(c, {}, at=tuple(J["waist"]), swaps=sw)
        cells.append(label(c.crop((300, 140, 800, 700)).convert("RGB"), n))
    # each head talking: A mouth on every head
    for h, n in zip(heads, names):
        if h:
            s = r.spec["swaps"][h]; im = Image.open(os.path.join(HERE, s["file"])).convert("RGBA"); off = tuple(s["offset"])
        else:
            im = r.img["Head"]; off = tuple(r.spec["pieces"]["Head"]["offset"])
        talk = F.apply(im, off, "A", "half")
        c = Image.new("RGBA", (1120, 1100), BG)
        r.draw(c, {}, at=tuple(J["waist"]), swaps={"Head": (talk, off)})
        cells.append(label(c.crop((300, 140, 800, 700)).convert("RGB"), n + " + mouth A, lids half"))
    pose = {"UpperArmR": 8, "ForearmR": 2, "UpperArmL": -75, "ForearmL": -112}
    from rig_v3 import aim
    c = Image.new("RGBA", (1700, 1300), BG)
    r.draw(c, aim(r, pose), at=(J["waist"][0] + 150, J["waist"][1]), swaps={"HandL": "HandL_point", "Head": "Head_bandana"})
    pt = label(c.crop((250, 140, 1550, 1240)).convert("RGB").resize((650, 550)), "HandL_point + Head_bandana")
    W = 500 * 3 + 20
    out = Image.new("RGB", (W + 660, 560 * 2 + 10), (20, 15, 30))
    for i, im in enumerate(cells):
        out.paste(im, ((i % 3) * 510, (i // 3) * 570))
    out.paste(pt, (W + 5, 285))
    out.save(os.path.join(HERE, "proof", "rj3-swap-library.jpg"), quality=90)


if __name__ == "__main__":
    closeup(sys.argv[1] if len(sys.argv) > 1 else None)
    library()
