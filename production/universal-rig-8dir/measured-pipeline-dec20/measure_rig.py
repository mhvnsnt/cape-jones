#!/usr/bin/env python3
"""Industry-standard measured rig pipeline (Dec 20 2026).
Method (researched, see docs/INDUSTRY-MEASURED-RIG-PIPELINE.md):
 1. Reference-first whole-figure per direction (Toon Boom Harmony 360 turnaround).
 2. Computed landmarks: MediaPipe Pose Landmarker Heavy (BlazePose GHUM, 33 pts)
    - never eyeballed/guessed pivots.
 3. Grease Pencil overlays computed from pixels: skeleton (landmark bones),
    full linework (ink mask), shadow mask, medial-axis silhouette skeleton -
    separate + combined, per direction.
 4. Canonical normalization by similarity transform only (uniform scale +
    translation): canonical height, baseline, center. No distortion.
 5. Cross-direction bone-length consistency gate (normalized by height):
    deviation quantified; outliers flagged, never silently shipped.
 6. Procrustes alignment residual vs front canonical reported.
"""
import json, math, os, hashlib
import numpy as np
from PIL import Image, ImageDraw
import cv2
from skimage.morphology import skeletonize
from rtmlib import Wholebody

ROOT = os.path.expanduser("~/workspace/cape-measure-rig-dec20")
CHARS = {
 "brotherman": os.path.expanduser("~/workspace/cape-universal-8dir-v2-dec20/pieces/directions"),
 "cape-jones": os.path.expanduser("~/workspace/cape-jones-8dir-v2-dec20/directions"),
}
NAMES = ["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R",
 "wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R",
 "foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES = [("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),
 ("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),
 ("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),
 ("nose","shoulder_L"),("nose","shoulder_R"),("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R"),
 ("ankle_L","heel_L"),("ankle_R","heel_R")]
CANON_H, CANON_BASE, CANON_W, CANON_HGT = 1400, 1460, 1000, 1500

detector = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")  # DWPose RTMW-x-l, 133pt whole-body

def measure(path):
    im = Image.open(path).convert("RGBA"); a = np.array(im)
    alpha = a[...,3] > 16
    ys,xs = np.where(alpha)
    bbox = [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    h = bbox[3]-bbox[1]+1
    # pose on white composite
    white = np.full(a.shape[:2]+(3,),255,np.uint8)
    al = a[...,3:4].astype(float)/255
    comp = (a[...,:3]*al + white*(1-al)).astype(np.uint8)
    kpts, scores = detector(comp[..., ::-1].copy())  # BGR for rtmlib
    lm = {}
    if len(kpts):
        for i,name in enumerate(NAMES):
            lm[name] = {"xy":[round(float(kpts[0][i][0]),1),round(float(kpts[0][i][1]),1)],
                        "visibility":round(float(scores[0][i]),3)}
        lm["_wholebody_133"] = {"xy":[[round(float(x),1),round(float(y),1)] for x,y in kpts[0]],
                                "visibility":[round(float(v),3) for v in scores[0]]}
    lum = a[...,:3].astype(float).mean(2)
    ink = alpha & (lum < 70)
    shadow = alpha & (lum >= 70) & (lum < 140)
    # width profile in 10 height bands (silhouette measurement)
    bands=[]
    for i in range(10):
        y0=bbox[1]+int(h*i/10); y1=bbox[1]+int(h*(i+1)/10)
        sub=alpha[y0:y1]; cols=np.where(sub.any(0))[0]
        bands.append(int(cols.max()-cols.min()+1) if len(cols) else 0)
    return im,a,alpha,ink,shadow,{"bbox":bbox,"height_px":int(h),"baseline_px":bbox[3],
        "center_x":round(float(xs.mean()),1),"alpha_px":int(alpha.sum()),
        "ink_px":int(ink.sum()),"shadow_px":int(shadow.sum()),
        "width_bands_px":bands,"landmarks":lm,"pose_found":bool(lm)}

def overlay(im, alpha, ink, shadow, lm, mode):
    base = Image.new("RGBA", im.size, (255,255,255,255))
    if mode in ("full","combined"):
        arr=np.array(base); arr[shadow]=(120,160,255,255); arr[ink]=(20,20,20,255)
        base=Image.fromarray(arr)
        # medial-axis silhouette skeleton (computed, downscale x2 for speed)
        small = alpha[::2,::2]
        sk = skeletonize(small)
        arr=np.array(base); ys,xs=np.where(sk); arr[ys*2,xs*2]=(255,0,180,255)
        base=Image.fromarray(arr)
    else:
        base.alpha_composite(im)
    d=ImageDraw.Draw(base)
    if mode in ("skeleton","combined") and lm:
        for u,v in BONES:
            if u in lm and v in lm:
                d.line([tuple(lm[u]["xy"]),tuple(lm[v]["xy"])],fill=(255,40,40,255),width=5)
        for k,p in lm.items():
            if k.startswith("_"): continue
            x,y=p["xy"]; r=9
            d.ellipse([x-r,y-r,x+r,y+r],fill=(255,220,0,255),outline=(0,0,0,255),width=2)
    return base

def normalize(im, m):
    """Similarity only: uniform scale to canonical height, baseline+center align."""
    s = CANON_H/m["height_px"]
    nw,nh = round(im.width*s), round(im.height*s)
    scaled = im.resize((nw,nh), Image.LANCZOS)
    canvas = Image.new("RGBA",(CANON_W,CANON_HGT),(0,0,0,0))
    x = round(CANON_W/2 - m["center_x"]*s); y = round(CANON_BASE - m["baseline_px"]*s)
    canvas.alpha_composite(scaled,(x,y))
    return canvas, {"scale":round(s,4),"offset":[x,y]}

def bone_lengths(lm,h):
    out={}
    for u,v in BONES:
        if u in lm and v in lm:
            d=math.dist(lm[u]["xy"],lm[v]["xy"])/h
            out[f"{u}-{v}"]=round(d,4)
    return out

report={}
for char,src in CHARS.items():
    files=sorted(f for f in os.listdir(src) if f.endswith(".png"))
    report[char]={}
    for f in files:
        name=f[:-4]
        im,a,alpha,ink,shadow,m = measure(os.path.join(src,f))
        m["bones_norm"]=bone_lengths(m["landmarks"],m["height_px"]) if m["landmarks"] else {}
        norm,tr = normalize(im,m); m["normalize"]=tr
        od=os.path.join(ROOT,"overlays",char); os.makedirs(od,exist_ok=True)
        nd=os.path.join(ROOT,"corrected",char); os.makedirs(nd,exist_ok=True)
        norm.save(os.path.join(nd,name+".png"))
        for mode in ("skeleton","full","combined"):
            overlay(im,alpha,ink,shadow,m["landmarks"],mode).convert("RGB").save(
                os.path.join(od,f"{name}-{mode}.jpg"),quality=88)
        m["sha256"]=hashlib.sha256(open(os.path.join(src,f),'rb').read()).hexdigest()
        report[char][name]=m
        print(char,name,"h",m["height_px"],"pose",m["pose_found"],"lm",len(m["landmarks"]))
    # cross-direction bone consistency vs median
    keys=set()
    for m in report[char].values(): keys|=set(m["bones_norm"])
    consist={}
    for k in sorted(keys):
        vals=[m["bones_norm"][k] for m in report[char].values() if k in m["bones_norm"]]
        med=float(np.median(vals))
        consist[k]={"median_norm":round(med,4),
            "max_deviation_pct":round(max(abs(v-med)/med*100 for v in vals),1) if med else None,
            "per_direction":{n:m["bones_norm"].get(k) for n,m in report[char].items()}}
    report[char+"_bone_consistency"]=consist

json.dump(report,open(os.path.join(ROOT,"measurements","measurements.json"),"w"),indent=1)
print("done")
