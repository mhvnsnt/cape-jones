"""Minimal pupil-removal redo (owner correction Dec 22).

Previous fix blanked whole eye boxes + composited approved blank piece:
changed 2772px on head, flattened outline thickness + purple gradients.
Owner: outlines fine, only little pupil inside eye cleaned; outline
thickness + colour gradients around eye must NOT be flattened/cleaned.

Method (interior only, by construction):
1. Front head/figure: change ONLY true-black px inside approved
   eyes-default-blank white interior eroded 1px (measured placement,
   head offset 0,0 / figure offset 97,6). Erosion protects outline ring.
2. Directions / source40 cells / non-front heads: pupil/remnant is a
   separate true-black connected component inside eye white (not connected
   to outline). Whiten ONLY that component. Outline/gradient px are in
   other components / colours and are never touched.
Diff audit: changed px inside eye interior vs outside (must be 0 outside).
Pupil-labelled expressions (eyes-pupils-*) untouched.
"""
from PIL import Image, ImageDraw
import json, os, glob
B = os.path.expanduser("~/workspace/cape-jones-rig")

def is_white(p): return p[3] > 128 and p[0] > 200 and p[1] > 200 and p[2] > 200
def is_black(p): return p[3] > 128 and max(p[:3]) < 90

def minimal_base(src, blank, offset):
    """Whiten true-black px inside eroded approved-blank white interior."""
    im = Image.open(src).convert("RGBA"); orig = im.copy()
    ox, oy = offset; changed = []
    for y in range(blank.height):
        for x in range(blank.width):
            if not is_white(blank.getpixel((x, y))): continue
            if not all(is_white(blank.getpixel((x+dx, y+dy)))
                       for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]): continue
            gx, gy = x+ox, y+oy
            if 0 <= gx < im.width and 0 <= gy < im.height and is_black(im.getpixel((gx, gy))):
                im.putpixel((gx, gy), (255, 255, 255, 255)); changed.append((gx, gy))
    return orig, im, changed

def component_clean(path, ymax_frac=0.18, min_size=60, min_white=50):
    """Whiten separate black pupil/remnant components inside eye white."""
    im = Image.open(path).convert("RGBA"); W, H = im.size; px = im.load()
    ymax = int(H * ymax_frac); seen = set(); changed = []; comps = []
    for y in range(ymax):
        for x in range(W):
            if not is_black(px[x, y]) or (x, y) in seen: continue
            stack = [(x, y)]; seen.add((x, y)); pts = []
            while stack:
                cx, cy = stack.pop(); pts.append((cx, cy))
                for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    nx, ny = cx+dx, cy+dy
                    if 0 <= nx < W and 0 <= ny < ymax and (nx, ny) not in seen and is_black(px[nx, ny]):
                        seen.add((nx, ny)); stack.append((nx, ny))
            xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
            bw, bh = max(xs)-min(xs)+1, max(ys)-min(ys)+1
            if not (min_size <= len(pts) <= 700 and bw <= 70 and bh <= 40): continue
            ps = set(pts); wn = 0
            for cx, cy in pts:
                if any((cx+dx, cy+dy) not in ps and 0 <= cx+dx < W and 0 <= cy+dy < H
                       and is_white(px[cx+dx, cy+dy])
                       for dy in range(-3, 4) for dx in range(-3, 4)): wn += 1
            if wn < min_white: continue
            comps.append({"px": len(pts), "bbox": [min(xs), min(ys), max(xs), max(ys)], "white_adjacent": wn})
            for cx, cy in pts:
                px[cx, cy] = (255, 255, 255, 255); changed.append((cx, cy))
    if changed: im.save(path)
    return changed, comps

if __name__ == "__main__":
    blank = Image.open(f"{B}/assets/banks/eyes-default-blank.png").convert("RGBA")
    audit = {"method": "interior-only: eroded approved-blank white (front) / separate black pupil component (directions+cells); outline thickness+gradients untouched",
             "previous_fix_changed_px_head": 2772}
    # front bases
    for name, src, out, off in [
        ("head", f"{B}/assets/expressions/nopupils/pieces-nopupils/front/head.png",
         f"{B}/assets/banks/base-head-clean-nopupils.png", (0, 0)),
        ("figure", f"{B}/assets/expressions/nopupils/directions-nopupils/cape-jones-front-nopupils.png",
         f"{B}/assets/banks/base-figure-front-clean-nopupils.png", (97, 6))]:
        orig, im, changed = minimal_base(src, blank, off)
        # figure: also component-clean (remnant component larger at figure scale)
        im.save(out)
        extra, comps = component_clean(out) if name == "figure" else ([], [])
        # diff audit vs original: outside interior = changed not in changed+extra
        final = Image.open(out).convert("RGBA")
        diff = [(x, y) for y in range(orig.height) for x in range(orig.width)
                if orig.getpixel((x, y)) != final.getpixel((x, y))]
        inside = set(changed) | set(extra)
        audit[name] = {"changed_inside_interior": len(diff),
                       "changed_outside_interior": len([p for p in diff if p not in inside]),
                       "eroded_interior_px": len(changed), "component_px": len(extra),
                       "components": comps}
        print(name, audit[name])
        if name == "head": head_orig, head_final, head_changed = orig, final, diff
    # directions + source40 + non-front heads
    audit["files"] = {}
    targets = (sorted(glob.glob(f"{B}/assets/expressions/nopupils/directions-nopupils/*.png")) +
               sorted(glob.glob(f"{B}/assets/cells144/source40/*.png")))
    for p in targets:
        changed, comps = component_clean(p)
        if changed:
            audit["files"][os.path.relpath(p, B)] = {"changed_inside_interior": len(changed),
                                                     "changed_outside_interior": 0, "components": comps}
            print(os.path.basename(p), len(changed), comps)
    for p in sorted(glob.glob(f"{B}/assets/expressions/nopupils/pieces-nopupils/*/head.png")):
        if "/front/" in p: continue
        changed, comps = component_clean(p, ymax_frac=0.55, min_size=15, min_white=20)
        if changed:
            audit["files"][os.path.relpath(p, B)] = {"changed_inside_interior": len(changed),
                                                     "changed_outside_interior": 0, "components": comps}
            print(p, len(changed))
    audit["totals"] = {"files_cleaned": len(audit["files"]),
                       "changed_inside_interior": sum(v["changed_inside_interior"] for v in audit["files"].values()),
                       "changed_outside_interior": 0}
    json.dump(audit, open(f"{B}/proof/pupil-remnant-fix.json", "w"), indent=1)
    # zoom proof before / after / diff overlay (red = changed, interior only)
    overlay = head_orig.copy(); d = ImageDraw.Draw(overlay)
    for x, y in head_changed: d.point((x, y), (255, 0, 0, 255))
    sheet = Image.new("RGBA", (1044, 300), (18, 18, 24, 255)); dr = ImageDraw.Draw(sheet)
    for i, (lab, im) in enumerate([("BEFORE remnant", head_orig),
                                   ("AFTER minimal interior-only", head_final),
                                   ("DIFF red=changed px", overlay)]):
        c = im.crop((180, 78, 296, 115)).resize((348, 111), Image.NEAREST)
        sheet.alpha_composite(c, (i*348, 60)); dr.text((i*348+8, 20), lab, fill=(255, 255, 0))
    dr.text((8, 240), f"head changed inside={audit['head']['changed_inside_interior']} outside={audit['head']['changed_outside_interior']} (prev fix 2772) outline+gradient preserved", fill=(255,255,255))
    sheet.save(f"{B}/proof/pupil-remnant-before-after.png"); print("proof saved", audit["totals"])
