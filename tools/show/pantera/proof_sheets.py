"""Proof sheets for the Pantera show rig (review material, not show frames).

  python3 proof_sheets.py lineup  <render_root> <out.png>
      render_root/lineup_<attire>/neutral_0001.png for each attire in the manifest,
      side by side on a dark card, labeled with the attire's id.
  python3 proof_sheets.py contact <frames_dir> <out.png> [every]
      every Nth composite frame of the test shot in a 4-wide grid with frame numbers.
  python3 proof_sheets.py strip   <render_dir> <action> <out.png> [n]
      n evenly spaced renders of one clip, to show full-body motion.

Labels are for review only; show frames never carry text (see check_pantera_rig.py).
"""
import json, os, sys, glob
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MANIFEST = os.path.join(REPO, "characters", "pantera", "show-rig", "pantera_attires.json")
BG = (22, 16, 30)


def trim(im):
    box = im.getchannel("A").getbbox() if im.mode == "RGBA" else None
    return im.crop(box) if box else im


def card(tiles, labels, cell_h=520, pad=24):
    scaled = []
    for t in tiles:
        k = (cell_h - 40) / t.height
        scaled.append(t.resize((max(1, int(t.width * k)), cell_h - 40), Image.LANCZOS))
    w = sum(s.width for s in scaled) + pad * (len(scaled) + 1)
    out = Image.new("RGB", (w, cell_h + pad), BG)
    d = ImageDraw.Draw(out)
    x = pad
    for s, lab in zip(scaled, labels):
        out.paste(s, (x, pad // 2), s if s.mode == "RGBA" else None)
        d.text((x, cell_h - 18), lab, fill=(220, 210, 235))
        x += s.width + pad
    return out


def lineup(root, out):
    man = json.load(open(MANIFEST))
    ids = [a["id"] for a in man["attires"]]
    ids.sort(key=lambda i: i != man["default"])
    tiles, labs = [], []
    for i in ids:
        p = os.path.join(root, f"lineup_{i}", "neutral_0001.png")
        if not os.path.exists(p):
            continue
        tiles.append(trim(Image.open(p).convert("RGBA")))
        labs.append(i + (" (default)" if i == man["default"] else ""))
    card(tiles, labs).save(out)


def contact(frames, out, every=12):
    fs = sorted(glob.glob(os.path.join(frames, "*.png")))[::every]
    tw, th = 320, 180
    cols = 4
    rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 16)), BG)
    d = ImageDraw.Draw(sheet)
    for n, p in enumerate(fs):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        x, y = (n % cols) * tw, (n // cols) * (th + 16)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 2), os.path.basename(p), fill=(200, 190, 215))
    sheet.save(out)


def strip(rdir, action, out, n=6):
    fs = sorted(glob.glob(os.path.join(rdir, f"{action}_*.png")))
    if not fs:
        sys.exit(f"no renders for {action} in {rdir}")
    pick = [fs[round(i * (len(fs) - 1) / (n - 1))] for i in range(n)]
    tiles = [Image.open(p).convert("RGBA") for p in pick]
    box = None
    for t in tiles:
        b = t.getchannel("A").getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    tiles = [t.crop(box) for t in tiles]
    labs = [os.path.basename(p)[:-4] for p in pick]
    card(tiles, labs, cell_h=460).save(out)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "lineup":
        lineup(sys.argv[2], sys.argv[3])
    elif mode == "contact":
        contact(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 12)
    elif mode == "strip":
        strip(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 6)
