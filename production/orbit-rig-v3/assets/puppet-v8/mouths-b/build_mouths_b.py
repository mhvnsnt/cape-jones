"""Lane C mouths-b: pipeline v6. Drawn generated sheets (identity-locked head ref,
4x4 magenta mouth-only) -> slice -> magenta key -> fringe decontaminate ->
drop detached arc marks -> measured registration centre(239,154) on 450x222.
LAW: clean alpha, no black halo/extra outline, no procedural art."""
from PIL import Image, ImageDraw
import numpy as np, json, os
from collections import deque

B = os.path.expanduser("~/workspace/cape-jones-rig")
OUT = f"{B}/assets/puppet-v8/mouths-b"
W, H = 450, 222
MOUTH_C = (239, 154)

SHEETS = [
 ("sheet1", "raw/media-generation-production-2d-animation-mouth-0-a092d699-6c8f-4479-af24-00883ddecebf.webp",
  [("pain-grit",56),("pain-open",50),("effort-grit",56),("effort-shout",48),
   ("breath-in",30),("breath-out",40),("sigh",46),("gasp",38),
   ("hmm",52),("uh-oh",28),("oh-no",52),("yeah-grin",58),
   ("no-stern",52),("question-mouth",42),("confused-mouth",52),("thinking-mouth",52)]),
 ("sheet2", "raw/media-generation-production-2d-animation-mouth-0-3a94c509-6a8e-4e54-9f9e-93ccaaf77ba9.webp",
  [("smug-grin",54),("evil-grin",58),("hero-grin",58),("determined-grin",54),
   ("angry-open",48),("angry-clench",56),("sad-open",50),("sad-tremble",50),
   ("cry-open",48),("laugh-tears",58),("awkward-grin",56),("nervous-grin",54),
   ("proud-smile",54),("relieved-smile",52),("sleepy-mouth",42),("determined-shout",50)]),
 ("sheet3", "raw/media-generation-production-2d-animation-mouth-0-ec8c2183-ee31-4a47-b773-a1e2cfe7c45f.webp",
  [("battle-cry",54),("war-shout",38),("charge-shout",52),("impact-grimace",56),
   ("hit-reaction",48),("dizzy-mouth",52),("knocked-out-mouth",52),("taunt-grin",58),
   ("taunt-open",56),("whistle",28),("blow",30),("spit-mouth",48),
   ("drink-mouth",30),("eat-mouth",50),("sing-open",40),("sing-wide",52)]),
]

def components(mask):
    """4-connected component labels via BFS on downsampled? full res ok (512x512)."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32); cur = 0; comps = []
    ys, xs = np.nonzero(mask)
    pts = set(zip(ys.tolist(), xs.tolist()))
    while pts:
        cur += 1; seed = pts.pop(); q = deque([seed]); pix = [seed]
        while q:
            y, x = q.popleft(); lab[y, x] = cur
            for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                if (ny, nx) in pts:
                    pts.discard((ny, nx)); q.append((ny, nx)); pix.append((ny, nx))
        arr = np.array(pix)
        comps.append((cur, len(pix), arr[:,0].min(), arr[:,0].max(), arr[:,1].min(), arr[:,1].max()))
    return lab, comps

def key(cell):
    a = np.asarray(cell.convert("RGB")).astype(np.int16)
    magenta = (a[...,0] > 170) & (a[...,1] < 130) & (a[...,2] > 140)
    fringe = (a[...,0] > 140) & (a[...,2] > 100) & (a[...,1] < 150) & (a[...,0] > a[...,1] + 60)
    alpha = np.where(magenta | fringe, 0, 255).astype(np.uint8)
    # decontaminate: kill magenta spill on edge-adjacent pixels
    transp = alpha == 0; adj = np.zeros_like(transp)
    adj[1:] |= transp[:-1]; adj[:-1] |= transp[1:]; adj[:,1:] |= transp[:,:-1]; adj[:,:-1] |= transp[:,1:]
    spill = adj & (a[...,0] > 110) & (a[...,2] > 80) & (a[...,1] < a[...,0] - 40)
    alpha = np.where(spill, 0, alpha)
    # drop detached marks (motion arcs / stray specks): keep largest component
    # plus components fully enclosed in its bbox (e.g. whistle centre, lip interiors)
    mask = alpha > 0
    lab, comps = components(mask)
    if comps:
        main = max(comps, key=lambda c: c[1])
        _, _, y0, y1, x0, x1 = main
        keep = np.zeros_like(mask)
        for cid, n, cy0, cy1, cx0, cx1 in comps:
            enclosed = cy0 >= y0 and cy1 <= y1 and cx0 >= x0 and cx1 <= x1
            if cid == main[0] or enclosed:
                keep |= lab == cid
        alpha = np.where(keep, alpha, 0).astype(np.uint8)
    # erode alpha 2px at source scale to strip the anti-aliased magenta fringe ring
    for _ in range(2):
        m = alpha > 0; e = m.copy()
        e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:,1:] &= m[:,:-1]; e[:,:-1] &= m[:,1:]
        alpha = np.where(e, alpha, 0).astype(np.uint8)
    rgb = np.clip(a, 0, 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([rgb, alpha]), "RGBA")
    bb = im.getchannel("A").getbbox()
    return im.crop(bb) if bb else im

def place(piece, width):
    # premultiplied resize so magenta RGB under transparent pixels cannot bleed
    # into edge pixels (no magenta fringe / no black halo)
    arr = np.asarray(piece).astype(np.float32)
    a = arr[..., 3:4] / 255.0
    prem = Image.fromarray(np.dstack([arr[..., :3] * a, arr[..., 3]]).astype(np.uint8), "RGBA")
    p = prem.resize((width, max(1, round(piece.height * width / piece.width))), Image.LANCZOS)
    pa = np.asarray(p).astype(np.float32)
    alpha = pa[..., 3:4] / 255.0
    rgb = np.where(alpha > 0.01, pa[..., :3] / np.maximum(alpha, 0.01), 0)
    p = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), pa[..., 3]]).astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(p, (MOUTH_C[0] - width // 2, MOUTH_C[1] - p.height // 2))
    return out, p.size

manifest = {
 "lane": "C mouths-b (48 NEW labels, 3 sheets x 4x4)",
 "pipeline": "v6: identity-lock head ref assets/expressions/nopupils/pieces-nopupils/front/head.png + drawn generated 4x4 magenta mouth-only sheets (no tan/face/text) -> slice -> magenta key -> fringe decontaminate -> detached-arc removal -> registration centre(239,154) on 450x222",
 "law": "clean alpha, no black halo/extra outline, drawn generated identity-locked, no procedural",
 "centre": list(MOUTH_C), "canvas": [W, H],
 "sheets": {}, "mouths": {},
}
os.makedirs(f"{OUT}/pieces", exist_ok=True)
for sheet_id, rel, names in SHEETS:
    sheet = Image.open(f"{OUT}/{rel}").convert("RGB")
    SW, SH = sheet.size
    manifest["sheets"][sheet_id] = {"raw": rel, "size": [SW, SH],
        "labels_row_major": [n for n, _ in names]}
    for i, (name, w) in enumerate(names):
        cx, cy = i % 4, i // 4
        cell = sheet.crop((cx*SW//4, cy*SH//4, (cx+1)*SW//4, (cy+1)*SH//4))
        piece = key(cell)
        placed, placed_size = place(piece, w)
        placed.save(f"{OUT}/pieces/mouths-{name}.png")
        # alpha hygiene stats on placed piece
        arr = np.asarray(placed).astype(np.int16)
        opaque = arr[...,3] > 0
        magenta_residue = int((opaque & (arr[...,0] > 170) & (arr[...,1] < 130) & (arr[...,2] > 140)).sum())
        manifest["mouths"][name] = {
            "file": f"pieces/mouths-{name}.png",
            "sheet": sheet_id, "cell": [cx, cy],
            "width_px": w, "placed_px": list(placed_size),
            "source_piece_px": list(piece.size),
            "centre": list(MOUTH_C),
            "magenta_residue_px": magenta_residue,
            "provenance": "generated-drawn (image-model drawn sheet, identity-locked head ref, magenta-keyed, decontaminated, detached arcs removed, no black halo)",
        }
        print(name, "src", piece.size, "placed", placed_size, "magenta_residue", magenta_residue)

json.dump(manifest, open(f"{OUT}/manifest.json", "w"), indent=1)

# visual gate proof: head composites, default mouth erased with tan sample (v6 method)
head = Image.open(f"{B}/assets/expressions/nopupils/pieces-nopupils/front/head.png").convert("RGBA")
tan = head.getpixel((239, 140))[:3]
def comp(name):
    im = head.copy(); d = ImageDraw.Draw(im)
    d.rectangle([205, 138, 274, 172], fill=tan + (255,))
    im.alpha_composite(Image.open(f"{OUT}/pieces/mouths-{name}.png"))
    return im.crop((150, 55, 330, 222)).resize((270, 250), Image.LANCZOS)

labels = [n for _, _, names in SHEETS for n, _ in names]
cols, cw, ch = 8, 278, 272
rows = (len(labels) + cols - 1) // cols
s = Image.new("RGBA", (cw*cols, ch*rows), (18, 18, 24, 255)); d = ImageDraw.Draw(s)
for i, lab in enumerate(labels):
    x, y = (i % cols)*cw, (i // cols)*ch
    s.alpha_composite(comp(lab), (x+4, y+20)); d.text((x+8, y+5), lab, fill=(255, 255, 0))
s.save(f"{OUT}/proof-mouths-b.png"); print("proof", s.size, len(labels))

# alpha gate: pieces on tan + checker at 3x to expose halo/fringe
cols2, cw2, ch2 = 8, 200, 150
rows2 = (len(labels) + cols2 - 1) // cols2
g = Image.new("RGBA", (cw2*cols2, ch2*rows2), tan + (255,)); d = ImageDraw.Draw(g)
for i, lab in enumerate(labels):
    x, y = (i % cols2)*cw2, (i // cols2)*ch2
    im = Image.open(f"{OUT}/pieces/mouths-{lab}.png").crop((195, 110, 285, 200)).resize((180, 180), Image.NEAREST)
    g.alpha_composite(im, (x+10, y-8)); d.text((x+8, y+ch2-16), lab, fill=(0, 0, 0))
g.save(f"{OUT}/proof-alpha-gate.png"); print("alpha gate", g.size)
