import math, os, subprocess
from PIL import Image, ImageDraw
import rig3
ROOT = rig3.ROOT
# Side-by-side: GP overlay front (concept) vs solved rig idle + skeleton
overlay = Image.open(os.path.expanduser(
    "~/workspace/cape-brotherman-gp-dec19/grease-pencil/turnaround-grease-pencil-overlay.png")).convert("RGB")
front = overlay.crop((0, 0, 597, 1152)).resize((622, 1200), Image.LANCZOS)
rig_img, J, ep = rig3.render({}, skeleton_overlay=True)
rig_clean, _, _ = rig3.render({})
def panel(img):
    r = img.convert("RGB").resize((937, 1200), Image.LANCZOS)
    return r.crop((157, 0, 779, 1200))
sheet = Image.new("RGB", (1866, 1240), (24, 18, 48))
sheet.paste(front, (0, 40)); sheet.paste(panel(rig_clean), (622, 40)); sheet.paste(panel(rig_img), (1244, 40))
d = ImageDraw.Draw(sheet)
d.text((14, 12), "GP overlay concept (front)", fill="white")
d.text((636, 12), "Rig v3 solved idle (same height)", fill="white")
d.text((1258, 12), "Rig v3 + landmark skeleton", fill="white")
sheet.save(f"{ROOT}/proof/overlay-vs-rig-v3.jpg", quality=92)
# Zoom crop torso/arms idle
zoom = rig_clean.crop((180, 180, 820, 760)).resize((1280, 1160), Image.LANCZOS)
zoom.convert("RGB").save(f"{ROOT}/proof/zoom-idle-v3.jpg", quality=92)

# Video: idle -> flex -> laugh/open -> walk right -> walk left -> idle, on twos 24fps
def lerp_pose(a, b, t):
    keys = set(a) | set(b); out = {}
    for k in keys:
        va, vb = a.get(k), b.get(k)
        if k in ("head","hand_R","hand_L"):
            out[k] = (vb if t > 0.5 else va) or ("head" if k=="head" else "fist")
        elif isinstance(va, (int, float)) or isinstance(vb, (int, float)):
            va = va or 0; vb = vb or 0
            out[k] = va + (vb-va)*t
        elif k == "root":
            ra, rb = a.get(k, (0, 0)), b.get(k, (0, 0))
            out[k] = (ra[0]+(rb[0]-ra[0])*t, ra[1]+(rb[1]-ra[1])*t)
        else:
            out[k] = vb if t > 0.5 else va
    return out
seq = [({}, 12), (rig3.POSES["flex"], 18), (rig3.POSES["laugh_open"], 14),
       (rig3.POSES["walk_right"], 16), (rig3.POSES["walk_left"], 16), ({}, 12)]
frames = []
prev = seq[0][0]
for pose, hold in seq:
    for i in range(8):  # transition 8 held frames (on twos)
        frames.append(lerp_pose(prev, pose, (i+1)/8))
    for i in range(hold//2):
        p = dict(pose)
        if pose.get("facing"):  # walk bob/swing
            s = math.sin(i*1.4)
            p["root"] = (0, -6-abs(s)*8)
            p["thigh_L"] = pose["thigh_L"]*s; p["thigh_R"] = pose["thigh_R"]*s
            p["shin_L"] = pose["shin_L"]*s; p["shin_R"] = pose["shin_R"]*s
            p["upper_R"] = pose["upper_R"]*s; p["upper_L"] = pose["upper_L"]*s
        frames.append(p)
    prev = pose
os.makedirs("/tmp/bm-v3-frames", exist_ok=True)
for i, p in enumerate(frames):
    img, _, _ = rig3.render(p)
    img.convert("RGB").resize((800, 1024), Image.LANCZOS).save(f"/tmp/bm-v3-frames/{i:04d}.png")
out = f"{ROOT}/renders/brotherman-gp-solved-rig-v3-proof.mp4"
subprocess.run(["ffmpeg", "-y", "-framerate", "12", "-i", "/tmp/bm-v3-frames/%04d.png",
                "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-r", "24", out], check=True, capture_output=True)
print("frames", len(frames), "video", out, os.path.getsize(out))
