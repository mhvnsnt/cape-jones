import json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from rig4 import render, POSES, lerp_pose
ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-full-dec19")
SRC = os.path.expanduser("~/workspace/cape-brotherman-gp-dec19/sheets/turnaround-front.png")
concept = Image.open(SRC).convert("RGB")
idle, J = render({}, bg=(255, 255, 255, 255))
ox, oy = (960-597)//2, 24
crop = idle.crop((ox, oy, ox+597, oy+1152)).convert("RGB")
a = np.array(concept).astype(int); b = np.array(crop).astype(int)
def silm(arr):
    lum = arr.mean(2); sat = arr.max(2)-arr.min(2)
    bg = (sat < 25) & (lum >= 235); lab, n = ndimage.label(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return ~np.isin(lab, list(border)) & ~((lum >= 252) & (sat < 10))
sa, sb = silm(a), silm(b); sb[1130:]=False; sa[1130:]=False
iou = (sa & sb).sum() / (sa | sb).sum()
diff = np.abs(a-b).mean(2)
gate = {"rest_silhouette_iou": round(float(iou), 4),
        "rest_mean_abs_diff_inside_silhouette": round(float(diff[sa].mean()), 2),
        "rest_px_diff_gt40_frac": round(float((diff[sa] > 40).mean()), 4),
        "pieces": {}}
for f in sorted(os.listdir(f"{ROOT}/pieces")):
    if f.endswith(".png"):
        im = np.array(Image.open(f"{ROOT}/pieces/{f}"))[..., 3] > 0
        gate["pieces"][f] = {"alpha_fill_ratio": round(float(im.mean()), 3)}
gate["pass"] = bool(iou > 0.95 and diff[sa].mean() < 12)
json.dump(gate, open(f"{ROOT}/proof/gate-v4.json", "w"), indent=1)
print(json.dumps(gate, indent=1))
# overlay vs rig side by side
ov = Image.open(f"{ROOT}/grease-pencil/full-linework-overlay-front.png").convert("RGB")
sheet = Image.new("RGB", (597*3, 1152), (20, 16, 40))
sheet.paste(concept, (0, 0)); sheet.paste(ov, (597, 0)); sheet.paste(crop, (1194, 0))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(["concept turnaround", "FULL GP overlay: outline cyan / ink magenta / shadow orange", "rig v4 idle (contour recomposite)"]):
    d.rectangle([i*597, 0, i*597+560, 26], fill=(0, 0, 0)); d.text((i*597+8, 6), t, fill=(255, 255, 255))
sheet.resize((1500, 967), Image.LANCZOS).save(f"{ROOT}/proof/overlay-vs-rig-v4.jpg", quality=92)
# zooms: shoulder/hand, belt/hip, knee/boot from flex+idle
flex, _ = render(POSES["flex"]); idle2, _ = render({})
z = Image.new("RGB", (1500, 500), (20, 16, 40))
z.paste(idle2.crop((120, 200, 620, 700)).resize((500, 500), Image.LANCZOS), (0, 0))
z.paste(flex.crop((0, 120, 500, 620)).resize((500, 500), Image.LANCZOS), (500, 0))
z.paste(idle2.crop((220, 700, 720, 1200)).resize((500, 500), Image.LANCZOS), (1000, 0))
z.save(f"{ROOT}/proof/zoom-v4.jpg", quality=92)
# video on twos
seq = ["idle", "flex", "idle", "laugh_open", "grab_point", "walk_right", "walk_left", "idle"]
frames = []
for i in range(len(seq)-1):
    for k in range(9):
        t = k/9; t = t*t*(3-2*t)
        frames.append(lerp_pose(POSES[seq[i]], POSES[seq[i+1]], t))
frames.append(POSES["idle"])
os.makedirs(f"{ROOT}/renders/frames", exist_ok=True)
for i, p in enumerate(frames):
    img, _ = render(p); img.convert("RGB").save(f"{ROOT}/renders/frames/f{i:03d}.png")
subprocess.run(["ffmpeg", "-y", "-framerate", "12", "-i", f"{ROOT}/renders/frames/f%03d.png",
                "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-crf", "18",
                f"{ROOT}/renders/brotherman-full-gp-rig-v4-proof.mp4"], check=True, capture_output=True)
print("video frames", len(frames))
