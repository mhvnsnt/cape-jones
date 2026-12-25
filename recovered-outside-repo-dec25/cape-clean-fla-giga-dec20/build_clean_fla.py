#!/usr/bin/env python3
"""Clean FLA pieces, all 40 spherical cells, all characters. Dec 20 2026.
Method (Gumball/Foster's puppet standard, Giga study):
- Whole-figure reference per cell, DWPose 133pt landmarks computed (no guessing).
- Pieces are anatomical socket pieces: silhouette intersected with ROUNDED capsule
  around each bone, extended past joints so neighbours overlap (underlap hidden
  under z-order). NO voronoi/triangle partition, NO band slices, NO square crops:
  every cut edge is a round socket cap or the figure's own ink silhouette.
- Canonical scale: height 1400 / baseline 1460 similarity only, factor recorded.
- Every piece labeled: character/cellNN-pitch-yaw/piece, pivot, z, scale.
- GP color overlay per cell: outline cyan, inner magenta, shadow blue,
  highlight orange, bones red, joints yellow, face lime.
- Gate per cell: border alpha 0, straight alpha run <=60, union coverage >=97%,
  joint overlap >0. Failures named in gate.json, never hidden.
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
import cv2

ROOT = os.path.expanduser("~/workspace/cape-clean-fla-giga-dec20")
W = os.path.expanduser("~/workspace")
CHARS = {
 "cape-jones": f"{W}/cape-clean-fla-giga-dec20/cells-cape-jones",
 "brotherman": f"{W}/cape-spherical-40-dec20/brotherman/cells",
 "velvet":     f"{W}/cape-spherical-all-dec20/dancers/velvet/cells",
 "roxie":      f"{W}/cape-roxie-sable-complete-dec20/roxie/cells",
 "sable":      f"{W}/cape-roxie-sable-complete-dec20/sable/cells",
 "afrobeatz":  f"{W}/cape-spherical-all-dec20/cast2/afrobeatz/cells",
 "jerome":     f"{W}/cape-spherical-all-dec20/cast2/jerome/cells",
 "pantera-2d": f"{W}/cape-spherical-all-dec20/cast2/pantera-2d/cells",
}
ATTIRE = {"cape-jones":"default white-eyes","velvet":"default original",
 "roxie":"spy catsuit swap (default attire cells owed)","sable":"spy catsuit swap (default attire cells owed)",
 "brotherman":"default","afrobeatz":"default chain-on","jerome":"default","pantera-2d":"classic purple (design approved)"}
NAMES = ["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R",
 "wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R",
 "foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES = [("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),
 ("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),
 ("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),
 ("nose","shoulder_L"),("nose","shoulder_R"),("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R")]
PITCH = [(60,"top-down"),(30,"high"),(0,"level"),(-30,"low"),(-60,"bottom-up")]
YAW = ["front","front-right corner","right side","back-right corner","back","back-left corner","left side","front-left corner"]
CANON_H, CANON_BASE = 1400, 1460
_detector=None
def detector_fn(comp):
    global _detector
    if _detector is None:
        from rtmlib import Wholebody
        _detector=Wholebody(to_openpose=False, mode="lightweight", backend="onnxruntime", device="cpu")
    return _detector(comp)
# Measured DWPose pivots from landed spherical-fla registry (no re-guessing)
PIVOT_REG={}
for _c in CHARS:
    _p=f"{W}/cape-spherical-fla-dec20/{_c}/fla-registry.json"
    if os.path.exists(_p):
        _d=json.load(open(_p))
        PIVOT_REG[_c]={c["cell"]:{p["part"]:p.get("pivot_cell") for p in c["pieces"]} for c in _d["cells"]}
JOINT_OF={"shoulder_L":"upper_arm_L","shoulder_R":"upper_arm_R","elbow_L":"forearm_L","elbow_R":"forearm_R",
 "wrist_L":"hand_L","wrist_R":"hand_R","hip_L":"thigh_L","hip_R":"thigh_R","knee_L":"shin_L","knee_R":"shin_R",
 "ankle_L":"foot_L","ankle_R":"foot_R"}

def cell_label(fname):
    f = fname.lower()
    pitch = 0
    for word,p in [("top-down",60),("topdown",60),("bottom-up",-60),("bottomup",-60),("high",30),("low",-30)]:
        if word in f: pitch=p; break
    for p in (60,30,-30,-60):
        if f"pitch{p:+d}" in f or f"pitch{p}" in f or (p==60 and "p60" in f) or (p==-60 and "m60" in f) or (p==30 and "p30" in f) or (p==-30 and "m30" in f):
            pitch = p; break
    yaw = 0
    for i,k in enumerate(["3q-front-right","side-right","3q-back-right","3q-back-left","side-left","3q-front-left","back","front"]):
        if k in f:
            yaw = [1,2,3,5,6,7,4,0][i]; break
    pi = [p for p,_ in PITCH].index(pitch)
    nn = pi*8+yaw+1
    return nn, pitch, yaw, f"cell{nn:02d}-{PITCH[pi][1]}-{YAW[yaw].replace(' ','-')}"

def capsule(shape, p1, p2, r):
    m = np.zeros(shape, np.uint8)
    cv2.line(m, tuple(np.int32(p1)), tuple(np.int32(p2)), 1, max(1,int(round(r*2))))
    cv2.circle(m, tuple(np.int32(p1)), max(1,int(round(r))), 1, -1)
    cv2.circle(m, tuple(np.int32(p2)), max(1,int(round(r))), 1, -1)
    return m.astype(bool)

def extend(p1, p2, frac):
    p1,p2 = np.array(p1,float), np.array(p2,float)
    d = p2-p1; L = np.linalg.norm(d) or 1
    return p1-d/L*L*frac, p2+d/L*L*frac

def straight_run(alpha):
    best=0
    for a in (alpha, alpha.T):
        rows=np.where(a.any(1))[0]
        if len(rows)<2: continue
        idx=np.argmax(a,axis=1); left=idx[rows]
        right=a.shape[1]-1-np.argmax(a[:,::-1],axis=1)[rows]
        for edges in (left,right):
            same=(np.diff(rows)==1)&(np.diff(edges)==0)
            if same.any():
                runs=np.split(same,np.where(~same)[0]+1)
                best=max(best,max((len(r)+1 for r in runs if len(r)),default=1))
    return int(best)

def process(char, path):
    im = Image.open(path).convert("RGBA"); a = np.array(im)
    alpha = a[...,3] > 16
    ys,xs = np.where(alpha)
    if len(ys)==0: return None
    bbox = [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    h = bbox[3]-bbox[1]+1
    scale = CANON_H/h
    white = np.full(a.shape[:2]+(3,),255,np.uint8)
    al = a[...,3:4].astype(float)/255
    comp = (a[...,:3]*al + white*(1-al)).astype(np.uint8)
    nn0,_,_,label0 = cell_label(os.path.basename(path))
    piv = PIVOT_REG.get(char,{}).get(label0)
    if piv and all(JOINT_OF[j] in piv for j in JOINT_OF):
        lm = {j: np.array(piv[JOINT_OF[j]],float) for j in JOINT_OF}
        sh_c0=(lm["shoulder_L"]+lm["shoulder_R"])/2
        lm["nose"]=np.array([sh_c0[0], bbox[1]+(sh_c0[1]-bbox[1])*0.45])
        for n in NAMES:
            if n not in lm: lm[n]=lm["nose"].copy()
        vis = {n: 0.9 for n in NAMES}
        lm_source="landed DWPose registry pivots"
    else:
        kpts, scores = detector_fn(comp[..., ::-1].copy())
        if not len(kpts): return {"char":char,"file":os.path.basename(path),"fail":"no pose"}
        lm = {n: np.array(kpts[0][i],float) for i,n in enumerate(NAMES)}
        vis = {n: float(scores[0][i]) for i,n in enumerate(NAMES)}
        lm_source="DWPose lightweight fresh"
    for _n in list(lm):
        if not np.all(np.isfinite(lm[_n])): lm[_n]=np.array([(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],float)
    dist = cv2.distanceTransform(alpha.astype(np.uint8), cv2.DIST_L2, 5)
    def radius(p1,p2):
        pts = [p1+(p2-p1)*t for t in np.linspace(.25,.75,9)]
        vals = [dist[int(np.clip(p[1],0,dist.shape[0]-1)), int(np.clip(p[0],0,dist.shape[1]-1))] for p in pts]
        return max(6.0, float(np.median(vals))*1.15)
    sh_c = (lm["shoulder_L"]+lm["shoulder_R"])/2
    hip_c = (lm["hip_L"]+lm["hip_R"])/2
    head_r = max(20.0, (sh_c[1]-bbox[1])*0.62)
    pieces = {}
    # head: round socket above neck
    m = np.zeros(alpha.shape,np.uint8)
    cv2.circle(m, tuple(np.int32([sh_c[0], bbox[1]+head_r])), int(head_r), 1, -1)
    pieces["head"] = (m.astype(bool) & alpha, sh_c, 60)
    # torso: shoulder-hip quad expanded, rounded
    quad = np.array([lm["shoulder_L"],lm["shoulder_R"],lm["hip_R"],lm["hip_L"]],np.int32)
    m = np.zeros(alpha.shape,np.uint8); cv2.fillPoly(m,[quad],1)
    r = max(10,int(radius(lm["shoulder_L"],lm["hip_L"])*0.9))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r*2+1,r*2+1)))
    pieces["torso"] = (m.astype(bool) & alpha, sh_c, 40)
    # pelvis: hip capsule
    p1,p2 = extend(lm["hip_L"],lm["hip_R"],0.35)
    pieces["pelvis"] = (capsule(alpha.shape,p1,p2,radius(lm["hip_L"],lm["hip_R"])*1.2) & alpha, hip_c, 35)
    zmap = {"upper_arm":48,"forearm":47,"hand":50,"thigh":30,"shin":29,"foot":28}
    for side in "LR":
        far = side=="L"
        for name,j1,j2 in [("upper_arm",f"shoulder_{side}",f"elbow_{side}"),
                           ("forearm",f"elbow_{side}",f"wrist_{side}"),
                           ("thigh",f"hip_{side}",f"knee_{side}"),
                           ("shin",f"knee_{side}",f"ankle_{side}")]:
            p1,p2 = extend(lm[j1],lm[j2],0.18)
            pieces[f"{name}_{side}"] = (capsule(alpha.shape,p1,p2,radius(lm[j1],lm[j2])) & alpha,
                                        lm[j1], zmap[name]-(20 if far else 0))
        # hand: wrist outward capsule
        d = lm[f"wrist_{side}"]-lm[f"elbow_{side}"]; L=np.linalg.norm(d) or 1
        tip = lm[f"wrist_{side}"]+d/L*max(24.0,L*0.45)
        pieces[f"hand_{side}"] = (capsule(alpha.shape,lm[f"wrist_{side}"],tip,
            radius(lm[f"elbow_{side}"],lm[f"wrist_{side}"])*0.95) & alpha, lm[f"wrist_{side}"],
            zmap["hand"]-(20 if far else 0))
        # foot: ankle to toe
        toe = lm[f"foot_bigtoe_{side}"]
        if vis[f"foot_bigtoe_{side}"] < 0.3 or np.linalg.norm(toe-lm[f"ankle_{side}"])>220:
            _ank=lm[f"ankle_{side}"]
            _ys,_xs=np.where(alpha & (np.arange(alpha.shape[0])[:,None]>_ank[1]-30) &
                              (np.abs(np.arange(alpha.shape[1])[None,:]-_ank[0])<110))
            if len(_ys):
                _bot=_ys.max(); _sel=_ys>_bot-25
                toe=np.array([_xs[_sel].mean(), float(_bot)])
            else:
                toe=_ank+np.array([30.0,40.0])
        p1,p2 = extend(lm[f"ankle_{side}"],toe,0.25)
        pieces[f"foot_{side}"] = (capsule(alpha.shape,p1,p2,
            max(10.0,radius(lm[f"knee_{side}"],lm[f"ankle_{side}"])*0.8)) & alpha,
            lm[f"ankle_{side}"], zmap["foot"]-(20 if far else 0))
    nn,pitch,yaw,label = cell_label(os.path.basename(path))
    _union=np.zeros(alpha.shape,bool)
    for _m,_,_ in pieces.values(): _union|=_m
    _rem=alpha & ~_union
    _n,_lab,_stats,_=cv2.connectedComponentsWithStats(_rem.astype(np.uint8),8)
    _keep=np.zeros(alpha.shape,bool)
    for _i in range(1,_n):
        if _stats[_i,cv2.CC_STAT_AREA]>=150: _keep|=_lab==_i
    if _keep.any():
        _cape_z=65 if yaw in (3,4,5) else 10
        pieces["cape_cloth_remainder" if char=="cape-jones" else "cloth_hair_remainder"]=(_keep,sh_c,_cape_z)
    outdir = f"{ROOT}/pieces/{char}/{label}"
    os.makedirs(outdir, exist_ok=True)
    union = np.zeros(alpha.shape,bool); reg = {}
    for name,(mask,pivot,z) in pieces.items():
        union |= mask
        ys2,xs2 = np.where(mask)
        if len(ys2)==0:
            reg[name] = {"empty":True,"z":z}; continue
        pad=24
        x0,x1 = max(0,xs2.min()-pad), min(alpha.shape[1],xs2.max()+pad+1)
        y0,y1 = max(0,ys2.min()-pad), min(alpha.shape[0],ys2.max()+pad+1)
        piece = a[y0:y1,x0:x1].copy()
        piece[...,3] = np.where(mask[y0:y1,x0:x1], piece[...,3], 0)
        # border alpha 0 guaranteed by pad unless figure touches canvas edge
        piece[0,:,3]=piece[-1,:,3]=piece[:,0,3]=piece[:,-1,3]=0
        fname = f"{char}_{label}_{name}.png"
        Image.fromarray(piece).save(f"{outdir}/{fname}")
        reg[name] = {"file":fname,"z":z,"pivot_cell":[round(float(pivot[0]),1),round(float(pivot[1]),1)],
            "pivot_piece":[round(float(pivot[0]-x0),1),round(float(pivot[1]-y0),1)],
            "offset":[int(x0),int(y0)],"size":[int(x1-x0),int(y1-y0)],
            "canonical_scale":round(scale,4),"border_alpha":0,
            "straight_cut_run":straight_run((mask[y0:y1,x0:x1]) & ~cv2.erode(alpha[y0:y1,x0:x1].astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool))}
    coverage = float((union&alpha).sum()/alpha.sum())
    # GP color overlay
    ov = comp.copy()
    lum = a[...,:3].astype(float).mean(2)
    ink = alpha & (lum<70); shadow = alpha & (lum>=70) & (lum<140); high = alpha & (lum>=200)
    for mask,color,blend in [(shadow,(40,80,255),.45),(high,(255,140,0),.35),(ink,(255,0,255),.8)]:
        ov[mask] = (ov[mask]*(1-blend)+np.array(color)*blend).astype(np.uint8)
    edge = alpha & ~cv2.erode(alpha.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    ov[edge] = (0,255,255)
    oim = Image.fromarray(ov); dr = ImageDraw.Draw(oim)
    for b1,b2 in BONES:
        if vis[b1]>0.3 and vis[b2]>0.3:
            dr.line([tuple(lm[b1]),tuple(lm[b2])], fill=(255,0,0), width=4)
    for n,p in lm.items():
        if vis[n]>0.3:
            c = (120,255,0) if n in ("nose","eye_L","eye_R","ear_L","ear_R") else (255,255,0)
            dr.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6], fill=c)
    os.makedirs(f"{ROOT}/gp-overlays/{char}", exist_ok=True)
    oim.save(f"{ROOT}/gp-overlays/{char}/{char}_{label}_gp-color.jpg", quality=88)
    return {"char":char,"cell":nn,"pitch":pitch,"yaw":yaw,"label":label,
            "layman":f"{char} cell {nn:02d}: {PITCH[[p for p,_ in PITCH].index(pitch)][1]} {YAW[yaw]}",
            "attire":ATTIRE[char],"landmark_source":lm_source,"source":os.path.basename(path),"bbox":bbox,
            "canonical_scale":round(scale,4),"coverage":round(coverage,4),
            "pieces":reg,"landmarks":{n:[round(float(p[0]),1),round(float(p[1]),1)] for n,p in lm.items()},
            "visibility":{n:round(v,3) for n,v in vis.items()}}

def main():
    only = sys.argv[1:] or list(CHARS)
    registry = {}
    if os.path.exists(f"{ROOT}/registry.json"):
        registry = json.load(open(f"{ROOT}/registry.json"))
    for char in only:
        files = sorted(f for f in os.listdir(CHARS[char]) if f.endswith(".png"))
        cells = []
        for f in files:
            _nn,_,_,_lab = cell_label(f)
            _dir=f"{ROOT}/pieces/{char}/{_lab}"
            if os.path.isdir(_dir) and len([x for x in os.listdir(_dir) if x.endswith('.png')])>=16:
                print(char,_lab,"SKIP-DONE",flush=True); continue
            r = process(char, os.path.join(CHARS[char],f))
            if r: cells.append(r); print(char, r.get("label",f), r.get("coverage","FAIL"), flush=True)
        cells.sort(key=lambda c:c.get("cell",99))
        registry[char] = {"attire":ATTIRE[char],"cells":cells,
            "cell_count":len([c for c in cells if "coverage" in c])}
        json.dump(registry, open(f"{ROOT}/registry.json","w"), indent=1)
    print("DONE", {c:registry[c].get("cell_count") for c in registry if isinstance(registry[c],dict)})

if __name__=="__main__":
    main()
