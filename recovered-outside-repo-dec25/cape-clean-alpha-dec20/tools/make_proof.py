#!/usr/bin/env python3
"""Exploded + assembled proof sheets from clean-alpha pieces/registry."""
import json, os, sys
from PIL import Image, ImageDraw
ROOT = os.path.expanduser("~/workspace/cape-clean-alpha-dec20")

def sheet(char, nn):
    reg = json.load(open(os.path.join(ROOT, char, "fla-registry.json")))
    cell = [c for c in reg["cells"] if c["nn"] == nn][0]
    pieces = [p for p in cell["pieces"] if "file" in p]
    cols = 5; rows = (len(pieces)+cols-1)//cols
    S = Image.new("RGB", (cols*340, rows*340+44), (24, 24, 32))
    d = ImageDraw.Draw(S)
    d.text((10, 12), f"{char} {cell['cell']} clean-alpha FLA pieces ({len(pieces)}) "
                     f"coverage {cell['silhouette_coverage']}", fill=(255, 255, 255))
    for i, p in enumerate(sorted(pieces, key=lambda x: x["part"])):
        im = Image.open(os.path.join(ROOT, char, "pieces", p["file"])).convert("RGBA")
        im.thumbnail((320, 300))
        x, y = (i % cols)*340+10, (i//cols)*340+44
        S.paste(im, (x, y), im)
        d.text((x, y+306), p["part"], fill=(255, 220, 120))
    out = os.path.join(ROOT, "proof", f"{char}-{cell['cell']}-exploded.jpg")
    S.save(out, quality=88); print(out)
    # assembled in z order at cell offsets
    src = cell.get("source", "")
    W = H = 0
    for p in pieces:
        W = max(W, p["offset"][0]+p["size"][0]); H = max(H, p["offset"][1]+p["size"][1])
    A = Image.new("RGBA", (W, H), (24, 24, 32, 255))
    for p in sorted(pieces, key=lambda x: x["z"]):
        im = Image.open(os.path.join(ROOT, char, "pieces", p["file"])).convert("RGBA")
        A.alpha_composite(im, tuple(p["offset"]))
    A.thumbnail((760, 1100))
    out2 = os.path.join(ROOT, "proof", f"{char}-{cell['cell']}-assembled.jpg")
    A.convert("RGB").save(out2, quality=88); print(out2)

if __name__ == "__main__":
    for char in sys.argv[1:]:
        for nn in (17, 19, 21):
            sheet(char, nn)
