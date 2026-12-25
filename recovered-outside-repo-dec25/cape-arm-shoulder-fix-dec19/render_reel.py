import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render_lib_fix as R
from pose_fix import q, arm_pose, body_follow
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
FPS = 12; DUR = 30.0; N = int(FPS*DUR)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
def smooth(u): return u*u*(3-2*u)
def seg(t, a, b): return smooth(min(1, max(0, (t-a)/(b-a))))
def pulse(t, a, b): return math.sin(seg(t,a,b)*math.pi)

def pose(t):
    """returns clip, ct, yaw, label, color, zoomcrop"""
    rot, scale = {}, {}
    R.EXTRA_TRANS = {}; R.XOFF = 0; R.SCALE = 228
    blink = max(0, 1-abs((t % 2.7)-0.12)/0.12) if (t % 2.7) < 0.24 else 0
    R.MORPH_OVERRIDE = {142: [blink, blink]}
    crop = False
    if t < 3:  # walk (held GLB clip)
        clip, ct, yaw = "walk_default_masc", t % 0.93, 180
        label, col = "1 WALK walk_default_masc - held GLB clip", (255,230,120)
        R.XOFF = -220 + 220*(t/3)
    elif t < 5.5:  # talk
        clip, ct, yaw = "talk_gesture", (t-3) % 4.0, 180
        label, col = "2 TALK talk_gesture - held GLB clip + viseme morphs", (255,230,120)
        w = np.zeros(13); w[[0,3,1,4][int(t*4) % 4]] = 0.7; R.MORPH_OVERRIDE[140] = w
    elif t < 13.5:  # Mochi Chao dance FIXED shoulder girdle
        clip, ct = "idle_default_masc", (t-5.5) % 4.0
        yaw = 180 + 16*math.sin((t-5.5)*math.pi/2)
        KEYS = [(0,-15,-15,0,0,"MOCHI CHAO - FIXED SHOULDERS",(255,255,255)),
                (0.5,-15,-155,0,-20,"AKA RED - R clavicle+scapula lifts",(255,60,60)),
                (1.5,-155,-15,-20,0,"AO BLUE - L clavicle+scapula lifts",(70,140,255)),
                (2.5,-95,-95,-55,55,"MAZETARA MIX - biceps flex bulge",(255,120,220)),
                (3.5,-165,-165,-15,-15,"MURASAKI PURPLE - both girdles up",(190,90,255)),
                (5.0,-90,-35,0,0,"MIDORI GREEN sway",(70,230,120)),
                (6.0,-120,-60,-40,0,"TWIST spine+neck follow",(255,220,90)),
                (7.0,-165,-165,-15,-15,"MURASAKI PURPLE",(190,90,255)),
                (8.0,-15,-15,0,0,"HOLD - shoulders settle",(255,255,255))]
        dt = t-5.5
        for a, b in zip(KEYS, KEYS[1:]):
            if a[0] <= dt <= b[0]:
                u = smooth((dt-a[0])/(b[0]-a[0]))
                L, Rr, Lf, Rf = [a[i]+(b[i]-a[i])*u for i in range(1,5)]
                label, col = (a[5], a[6]) if u < 0.5 else (b[5], b[6]); break
        else:
            L, Rr, Lf, Rf, label, col = -15, -15, 0, 0, KEYS[-1][5], KEYS[-1][6]
        curl = 35 + 35*math.sin(dt*math.pi*2)
        arm_pose(rot, scale, 'L', L, Lf, curl=curl, thumb=25)
        arm_pose(rot, scale, 'R', Rr, Rf, curl=curl, thumb=25)
        body_follow(rot, L, Rr, hips=6*math.sin(dt*math.pi*2), head=8*math.sin(dt*math.pi))
        R.EXTRA_TRANS = {139: np.array([0, abs(math.sin(dt*math.pi*2))*0.045, 0])}
    elif t < 17.5:  # shoulder gate extremes
        clip, ct, yaw = "idle_default_masc", (t-13.5) % 4.0, 180
        dt = t-13.5
        if dt < 1.3:
            e = -170*pulse(dt, 0, 1.3); L, Rr = e, -15; label = "GATE L arm raise extreme - girdle follows"
        elif dt < 2.6:
            e = -170*pulse(dt, 1.3, 2.6); L, Rr = -15, e; label = "GATE R arm raise extreme - girdle follows"
        else:
            e = -170*pulse(dt, 2.6, 4.0); L = Rr = e; label = "GATE both overhead - trap/deltoid corrective"
        col = (120,255,180)
        arm_pose(rot, scale, 'L', L, -25, curl=20, thumb=15)
        arm_pose(rot, scale, 'R', Rr, -25, curl=20, thumb=15)
        body_follow(rot, L, Rr)
    elif t < 21:  # DX crotch chop authored + X-Pac jump chop authored
        clip, ct, yaw = "idle_default_masc", (t-17.5) % 4.0, 180
        dt = t-17.5
        if dt < 1.75:
            chop = pulse(dt % 0.875, 0, 0.875)
            label, col = "DX CROTCH CHOP - authored keys (WWE-style taunt)", (255,180,80)
            jump = 0
        else:
            chop = pulse((dt-1.75) % 0.875, 0, 0.875)
            label, col = "X-PAC TAUNT jump + crotch chop - authored keys", (255,120,120)
            jump = abs(math.sin((dt-1.75)*math.pi/0.875))*0.16
        # arms cross down to crotch: elevation toward body + forearm cross
        e = -35 + 45*chop
        arm_pose(rot, scale, 'L', e, -85*chop, hand=30*chop, curl=75*chop, thumb=40*chop)
        arm_pose(rot, scale, 'R', e, 85*chop, hand=-30*chop, curl=75*chop, thumb=40*chop)
        rot[110]=q(0,-75*chop); rot[132]=q(0,-75*chop)
        body_follow(rot, e, e, hips=10*chop)
        R.EXTRA_TRANS = {139: np.array([0, jump - 0.05*chop, 0])}
    elif t < 25:  # finger gate closeup
        clip, ct, yaw = "idle_default_masc", (t-21) % 4.0, 180
        dt = t-21; crop = True; R.SCALE = 300; R.XOFF = 0
        cyc = (dt % 2.0)/2.0
        curl = 85*math.sin(cyc*math.pi) if dt < 2 else 85*pulse(dt, 2, 4)
        label = "FINGER GATE curl/close/open + thumb opposition" if dt < 2 else "FIST close - individual joints, no mitten"
        col = (160,230,255)
        arm_pose(rot, scale, 'L', -82, -30, curl=curl, thumb=curl*0.8)
        arm_pose(rot, scale, 'R', -82, 30, curl=curl, thumb=curl*0.8)
        body_follow(rot, -82, -82)
    elif t < 27.5:  # stance + wave held clips
        if t < 26.25:
            clip, ct, yaw = "stance_jojo_point_r7", (t-25) % 4.0, 180-60*((t-25)/1.25)
            label, col = "STANCE stance_jojo_point_r7 - held GLB clip", (255,150,80)
        else:
            clip, ct, yaw = "wave", (t-26.25) % 4.0, 180
            label, col = "WAVE wave - held GLB clip", (160,230,255)
    else:  # run held + dance reprise
        clip, ct, yaw = "run", (t-27.5) % 1.0, 180
        label, col = "RUN run - held GLB clip, shoulders natural", (200,255,160)
        R.XOFF = -160 + 160*((t-27.5)/2.5)
    R.EXTRA_ROT, R.EXTRA_SCALE = rot, scale
    return clip, ct, yaw, label, col, crop

def render(i):
    t = i/FPS
    clip, ct, yaw, label, col, crop = pose(t)
    R.set_clip(clip)
    im, mask = R.frame(ct, 0.35, yaw)
    if crop:
        im = im.crop((80, 0, 880, 460)).resize((960, 540))
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0,0,960,54], fill=(8,4,20,235))
    d.text((16,10), label, fill=col, font=font if len(label) < 52 else small)
    d.text((16,505), "Cape Jones real 3D - shoulder girdle + biceps + fingers fixed - God Molecule cameo", fill=(220,220,235), font=small)
    im.save(f"frames/f{i:04d}.png"); return i

if __name__ == "__main__":
    os.makedirs("frames", exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        for i in [60, 120, 180, 210, 270, 330]:
            render(i); print("test", i, flush=True)
    else:
        with Pool(6) as p:
            for done in p.imap_unordered(render, range(N)):
                if done % 24 == 0: print(done, flush=True)
        print("FRAMES DONE", N)
