#!/usr/bin/env python3
"""AfroBeatz + Pantera-2D 8-direction measured rig packs (owner Dec20 20:32 CST).
Whole-figure identity-locked references -> chroma shaped alpha -> canonical
similarity-only normalize (h1400 baseline1460 1000x1500) -> baked vertical-axis
mirrors for opposite dirs -> DWPose RTMW 133pt landmarks -> dual GP color
overlays (skeleton + full linework/shadow separate + combined, palette from
cape-gp-color-standard-dec20/rig-swap-registry.json) -> sheets/turntable/gate.
AfroBeatz dial0 = approved v7 front render extracted unchanged (existing
material first); generated turnaround supplies dials 1-4. Pantera 2D only;
3D Pantera remains show default. NOT APPROVED pending verdict."""
import json, math, os, hashlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
from skimage import measure as skmeasure
from rtmlib import Wholebody

ROOT = os.path.expanduser("~/workspace/cape-cast-8dir-dec20/afrobeatz-pantera")
DIRS = ["01-front","02-3q-front-right","03-side-right","04-3q-back-right",
        "05-back","06-3q-back-left","07-side-left","08-3q-front-left"]
CANON_H, BASE, W, H = 1400, 1460, 1000, 1500
NAMES = ["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R",
 "wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R",
 "foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES = [("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),
 ("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),
 ("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),
 ("nose","shoulder_L"),("nose","shoulder_R"),("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R")]
PAL = dict(outline=(0,200,255),inner=(255,46,166),shadow=(51,85,255),highlight=(255,140,0),
           medial=(0,200,90),bone=(255,60,60),joint=(255,220,0),face=(120,255,60))
detector = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")
try: FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",28)
except Exception: FONT = ImageFont.load_default()

def chroma(im):
    a = np.array(im.convert("RGB")).astype(int)
    r,g,b = a[...,0],a[...,1],a[...,2]
    excess = g - np.maximum(r,b)
    alpha = np.clip((120-excess)/90.0,0,1)*255
    alpha[excess<25]=255
    out = a.copy()
    # despill green fringe
    lim = np.maximum(r,b)+25
    out[...,1] = np.where(alpha<255, np.minimum(g,lim), g)
    rgba = np.dstack([out.astype(np.uint8), alpha.astype(np.uint8)])
    return Image.fromarray(rgba,"RGBA")

def split_sheet(path):
    im = Image.open(path).convert("RGB"); a=np.array(im).astype(int)
    green = (a[...,1]>140)&(a[...,1]>a[...,0]+60)&(a[...,1]>a[...,2]+60)
    col = (~green).any(0)
    clusters=[]; s=None
    for x,v in enumerate(col):
        if v and s is None: s=x
        if not v and s is not None:
            if x-s>30: clusters.append((s,x))
            s=None
    if s is not None: clusters.append((s,len(col)))
    # merge clusters separated by <25px (tail/katana gaps inside one figure)
    merged=[]
    for c in clusters:
        if merged and c[0]-merged[-1][1]<25: merged[-1]=(merged[-1][0],c[1])
        else: merged.append(c)
    print(path,"clusters",merged)
    assert len(merged)==5, merged
    figs=[]
    for (x0,x1) in merged:
        crop = im.crop((max(0,x0-8),0,min(im.width,x1+8),im.height))
        figs.append(chroma(crop))
    return figs

def clean_components(im, min_px=300):
    a=np.array(im); alpha=a[...,3]>16
    lab=skmeasure.label(alpha,connectivity=2)
    if lab.max()==0: return im,[]
    sizes=np.bincount(lab.ravel()); sizes[0]=0
    keep=np.zeros_like(alpha); removed=[]
    for i in range(1,len(sizes)):
        if sizes[i]>=min_px: keep|=(lab==i)
        else: removed.append(int(sizes[i]))
    a[~keep,3]=0
    return Image.fromarray(a,"RGBA"),removed

def normalize(im):
    alpha=np.array(im)[...,3]>16
    ys,xs=np.where(alpha)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    h=bbox[3]-bbox[1]+1; s=CANON_H/h
    scaled=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    canvas=Image.new("RGBA",(W,H),(0,0,0,0))
    cx=(bbox[0]+bbox[2])/2
    x=round(W/2-cx*s); y=round(BASE-bbox[3]*s)
    canvas.alpha_composite(scaled,(x,y))
    # enforce border alpha 0 (shaped alpha, no square crop): clear 2px frame
    arr=np.array(canvas); arr[:2,:,3]=0; arr[-2:,:,3]=0; arr[:,:2,3]=0; arr[:,-2:,3]=0
    return Image.fromarray(arr,"RGBA"),{"src_bbox":bbox,"src_height":int(h),"scale":round(s,4),"offset":[x,y]}

def afro_front_v7(chain=True):
    sys.path.insert(0,os.path.expanduser("~/workspace/cape-afrobeatz-rig-v7-dec20"))
    import rig7
    im=rig7.render(chain=chain)
    a=np.array(im).astype(int)
    bg=np.array([22,18,42]); shadow=np.array([12,10,26])
    d=np.minimum(np.abs(a[...,:3]-bg).max(2),np.abs(a[...,:3]-shadow).max(2))
    alpha=np.where(d>14,255,0).astype(np.uint8)
    # fill interior holes: keep alpha, flood background from border on d<=14
    from scipy import ndimage
    bgmask=d<=14
    lab,n=ndimage.label(bgmask)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    interior=bgmask & ~np.isin(lab,list(border))
    alpha[interior]=255
    out=np.dstack([a[...,:3].astype(np.uint8),alpha])
    return Image.fromarray(out,"RGBA")

def pose(im):
    a=np.array(im); alpha=a[...,3]>16
    white=np.full(a.shape[:2]+(3,),255,np.uint8)
    al=a[...,3:4].astype(float)/255
    comp=(a[...,:3]*al+white*(1-al)).astype(np.uint8)
    kpts,scores=detector(comp[...,::-1].copy())
    lm={}
    if len(kpts):
        # dilated silhouette for in-silhouette test (15px)
        from scipy import ndimage
        dil=ndimage.binary_dilation(alpha,iterations=15)
        for i,name in enumerate(NAMES):
            x,y=float(kpts[0][i][0]),float(kpts[0][i][1]); vis=float(scores[0][i])
            xi,yi=int(round(x)),int(round(y))
            inside=bool(0<=xi<W and 0<=yi<H and dil[yi,xi])
            lm[name]={"xy":[round(x,1),round(y,1)],"visibility":round(vis,3),
                      "in_silhouette_dilated15":inside,
                      "valid_pivot":bool(inside and vis>=0.3)}
    return lm

def gp_overlays(im,lm):
    a=np.array(im); alpha=a[...,3]>16
    lum=a[...,:3].astype(float).mean(2)
    inkfill=alpha&(lum<70)
    from scipy import ndimage as _ndi
    ink=inkfill&~_ndi.binary_erosion(inkfill,iterations=2)  # linework strokes, not dark-fill flood
    shadow=alpha&(lum>=70)&(lum<140); hi=alpha&(lum>205)
    outs={}
    # skeleton: faded figure + red bones + yellow joints
    base=Image.new("RGBA",(W,H),(255,255,255,255))
    faded=np.array(im); faded[...,3]=(faded[...,3]*0.45).astype(np.uint8)
    base.alpha_composite(Image.fromarray(faded,"RGBA"))
    d=ImageDraw.Draw(base)
    for u,v in BONES:
        if u in lm and v in lm and lm[u]["valid_pivot"] and lm[v]["valid_pivot"]:
            d.line([tuple(lm[u]["xy"]),tuple(lm[v]["xy"])],fill=PAL["bone"]+(255,),width=6)
    for k,p in lm.items():
        x,y=p["xy"]; r=10
        col=PAL["joint"] if p["valid_pivot"] else (160,160,160)
        d.ellipse([x-r,y-r,x+r,y+r],fill=col+(255,),outline=(0,0,0,255),width=2)
    outs["skeleton"]=base
    # full: shadow blue, highlight orange, ink cyan outline-ish, medial green, face lime
    arr=np.full((H,W,3),255,np.uint8)
    arr[shadow]=PAL["shadow"]; arr[hi]=PAL["highlight"]; arr[ink]=PAL["outline"]
    # inner linework: ink pixels not on silhouette edge -> magenta
    from scipy import ndimage
    eroded=ndimage.binary_erosion(alpha,iterations=3)
    arr[ink&eroded]=PAL["inner"]
    sk=skeletonize(alpha[::2,::2])
    ys,xs=np.where(sk); arr[ys*2,xs*2]=PAL["medial"]
    if "nose" in lm:
        x,y=[int(v) for v in lm["nose"]["xy"]]
        arr[max(0,y-6):y+7,max(0,x-6):x+7]=PAL["face"]
    outs["full"]=Image.fromarray(arr,"RGB").convert("RGBA")
    # combined: full + bones/joints
    comb=outs["full"].copy(); d=ImageDraw.Draw(comb)
    for u,v in BONES:
        if u in lm and v in lm and lm[u]["valid_pivot"] and lm[v]["valid_pivot"]:
            d.line([tuple(lm[u]["xy"]),tuple(lm[v]["xy"])],fill=PAL["bone"]+(255,),width=6)
    for k,p in lm.items():
        x,y=p["xy"]; r=10
        col=PAL["joint"] if p["valid_pivot"] else (160,160,160)
        d.ellipse([x-r,y-r,x+r,y+r],fill=col+(255,),outline=(0,0,0,255),width=2)
    outs["combined"]=comb
    return outs

def sheet(images,labels,path,cols=4,cell=(500,780)):
    rows=math.ceil(len(images)/cols)
    sh=Image.new("RGB",(cols*cell[0],rows*cell[1]),(24,20,44))
    d=ImageDraw.Draw(sh)
    for i,(im,lab) in enumerate(zip(images,labels)):
        x,y=(i%cols)*cell[0],(i//cols)*cell[1]
        t=im.copy(); t.thumbnail((cell[0]-16,cell[1]-48))
        if t.mode=="RGBA": sh.paste(t,(x+(cell[0]-t.width)//2,y+40),t)
        else: sh.paste(t,(x+(cell[0]-t.width)//2,y+40))
        d.text((x+12,y+8),lab,fill=(255,220,120),font=FONT)
    sh.save(path,quality=90)

def gold_px(im):
    a=np.array(im).astype(int); al=a[...,3]>16
    return int((al&(a[...,0]>150)&(a[...,1]>95)&(a[...,2]<130)&(a[...,0]>a[...,2]+60)).sum())
def purple_px(im):
    a=np.array(im).astype(int); al=a[...,3]>16
    return int((al&(a[...,2]>100)&(a[...,0]>40)&(a[...,1]<110)&(a[...,2]>a[...,1]+50)).sum())

def build(char,figs,swaps,notes,extra_front=None):
    cdir=os.path.join(ROOT,char)
    for sub in ("directions","gp","proof","source"): os.makedirs(os.path.join(cdir,sub),exist_ok=True)
    # figs = 5 authored [front,3qfr,sideR,3qbr,back]; mirrors baked
    authored=figs[:]
    if extra_front is not None: authored[0]=extra_front
    eight=authored+[authored[3].transpose(Image.FLIP_LEFT_RIGHT),
                    authored[2].transpose(Image.FLIP_LEFT_RIGHT),
                    authored[1].transpose(Image.FLIP_LEFT_RIGHT)]
    norm=[]; gate_dirs={}; manifest_dirs=[]
    for i,(name,im) in enumerate(zip(DIRS,eight)):
        cleaned,removed=clean_components(im)
        n,tr=normalize(cleaned); norm.append(n)
        p=os.path.join(cdir,"directions",name+".png"); n.save(p)
        lm=pose(n)
        ov=gp_overlays(n,lm)
        for mode,img in ov.items():
            img.convert("RGB").resize((500,750)).save(os.path.join(cdir,"gp",f"{name}-{mode}.jpg"),quality=88)
        a=np.array(n); alpha=a[...,3]
        ys,xs=np.where(alpha>16)
        bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
        height=bbox[3]-bbox[1]+1
        valid=[k for k,v in lm.items() if v["valid_pivot"]]
        bones={}
        for u,v in BONES:
            if u in lm and v in lm and lm[u]["valid_pivot"] and lm[v]["valid_pivot"]:
                bones[f"{u}-{v}"]=round(math.dist(lm[u]["xy"],lm[v]["xy"])/CANON_H,4)
        gate_dirs[name]={
          "dial":i,"border_alpha_max":int(max(alpha[0].max(),alpha[-1].max(),alpha[:,0].max(),alpha[:,-1].max())),
          "bbox":bbox,"height_px":int(height),"height_deviation_pct":round(abs(height-CANON_H)/CANON_H*100,2),
          "baseline_px":bbox[3],"pose_found":bool(lm),
          "landmarks_valid":len(valid),"landmarks_total":len(lm),
          "landmarks_in_silhouette_frac":round(len(valid)/len(lm),3) if lm else 0,
          "rejected_landmarks":[k for k,v in lm.items() if not v["valid_pivot"]],
          "gold_px":gold_px(n),"purple_px":purple_px(n),
          "removed_small_components_px":removed,"normalize":tr,
          "sha256":hashlib.sha256(open(p,'rb').read()).hexdigest()}
        manifest_dirs.append({"dial":i,"name":name,"file":f"directions/{name}.png",
          "authored_or_mirror":"authored" if i<5 else f"baked vertical-axis mirror of dial {[3,2,1][i-5]}",
          "pivots":{k:(v["xy"] if v["valid_pivot"] else None) for k,v in lm.items()},
          "pivot_visibility":{k:v["visibility"] for k,v in lm.items()},
          "bones_norm":bones})
        print(char,name,"h",height,"valid",len(valid),"/",len(lm),"gold",gold_px(n),"purple",purple_px(n))
    # bone consistency vs median (view-aware: widths foreshorten, reported not hidden)
    keys=set()
    for m in manifest_dirs: keys|=set(m["bones_norm"])
    consist={}
    for k in sorted(keys):
        vals=[m["bones_norm"][k] for m in manifest_dirs if k in m["bones_norm"]]
        med=float(np.median(vals))
        consist[k]={"median_norm":round(med,4),"n":len(vals),
          "max_deviation_pct":round(max(abs(v-med)/med*100 for v in vals),1) if med else None}
    # sheets
    labels=[f"{i} {n}" for i,n in enumerate(DIRS)]
    sheet(norm,labels,os.path.join(cdir,"proof",f"{char}-8dir-sheet.jpg"))
    for mode in ("skeleton","full","combined"):
        imgs=[Image.open(os.path.join(cdir,"gp",f"{n}-{mode}.jpg")) for n in DIRS]
        sheet(imgs,labels,os.path.join(cdir,"proof",f"{char}-gp-{mode}-sheet.jpg"))
    # zoom joints: front head, front hands/waist, side head, side feet
    zooms=[]
    for idx,box,lab in [(0,(300,40,700,440),"front head"),(0,(180,650,820,1050),"front waist/hands"),
                        (2,(300,40,700,440),"side head"),(2,(250,1050,750,1500),"side feet"),
                        (4,(300,40,700,440),"back head"),(1,(250,600,750,1100),"3q hands")]:
        c=norm[idx].crop(box); bg=Image.new("RGBA",c.size,(24,20,44,255)); bg.alpha_composite(c)
        zooms.append((bg,lab))
    sheet([z[0] for z in zooms],[z[1] for z in zooms],
          os.path.join(cdir,"proof",f"{char}-zoom-joints.jpg"),cols=3,cell=(460,500))
    # turntable frames (hard cuts, held; no crossfade ghosting)
    fdir=os.path.join(cdir,"proof","frames"); os.makedirs(fdir,exist_ok=True)
    for i,(n,im) in enumerate(zip(DIRS,norm)):
        fr=Image.new("RGB",(640,960),(24,20,44)); t=im.copy(); t.thumbnail((600,880))
        fr.paste(t,((640-t.width)//2,60),t)
        ImageDraw.Draw(fr).text((16,14),f"{char} dial {i} {n}",fill=(255,220,120),font=FONT)
        fr.save(os.path.join(fdir,f"{i}.png"))
    os.system(f"ffmpeg -y -loglevel error -framerate 2 -i {fdir}/%d.png -vf 'fps=24,format=yuv420p' "
              f"-c:v libx264 -r 24 {cdir}/proof/{char}-turntable.mp4")
    manifest={"character":char,"status":"NOT APPROVED pending owner verdict",
      "canonical":{"canvas":[W,H],"height_px":CANON_H,"baseline_px":BASE,"transform":"similarity only (uniform scale + translation)"},
      "dial_map":{str(i):n for i,n in enumerate(DIRS)},
      "hierarchy":"root(ground)>pelvis>spine>chest>neck>head; shoulder>upper>fore>hand; hip>thigh>shin>foot",
      "draw_order":"far arm authored behind only; near/front arms top layer over torso (arms-front law); elbow forward",
      "hand_anatomy":"dorsal back-of-fist near side, thumb top/inside never bottom/pinky end; re-eye-checked after baked mirrors (no text/emblem text to flip)",
      "gp_palette":"cape-gp-color-standard-dec20/rig-swap-registry.json: outline cyan, inner magenta, shadow blue, highlight orange, medial green, bone red, joint yellow, face lime",
      "swaps":swaps,"notes":notes,"directions":manifest_dirs,"bone_consistency":consist}
    json.dump(manifest,open(os.path.join(cdir,"manifest.json"),"w"),indent=1)
    gate={"character":char,"status":"NOT APPROVED pending owner verdict","directions":gate_dirs,
      "border_alpha_max_all":max(g["border_alpha_max"] for g in gate_dirs.values()),
      "height_deviation_pct_max":max(g["height_deviation_pct"] for g in gate_dirs.values()),
      "pose_found_count":sum(g["pose_found"] for g in gate_dirs.values()),
      "bone_consistency":consist}
    json.dump(gate,open(os.path.join(cdir,"proof","gate.json"),"w"),indent=1)
    return gate

if __name__=="__main__":
    afro_sheet=sorted([f for f in os.listdir(os.path.join(ROOT,"afrobeatz","source")) if f.endswith(".webp")])[0]
    pan_sheet=sorted([f for f in os.listdir(os.path.join(ROOT,"pantera-2d","source")) if f.endswith(".webp")])[0]
    afro_figs=split_sheet(os.path.join(ROOT,"afrobeatz","source",afro_sheet))
    pan_figs=split_sheet(os.path.join(ROOT,"pantera-2d","source",pan_sheet))
    # AfroBeatz chain-off authored front from approved v7 pieces (swap proof)
    off,_=normalize(clean_components(afro_front_v7(chain=False))[0])
    off.save(os.path.join(ROOT,"afrobeatz","directions","01-front-chain-off.png"))
    g1=build("afrobeatz",afro_figs,
      swaps={"chain":["chain-on (default, present every direction)","chain-off authored (directions/01-front-chain-off.png from approved v7 pieces; other dirs chain layer removal owed at FLA piece stage)"],
             "mouth":["rest","grin","shout","o"],"eyes":["angry","closed","half","wide"],
             "hands":["open_palm","open_back","grab","fist","point"],"direction":"dial 0-7"},
      notes=["dial0 front = approved rig v7 render extracted unchanged (face v5 exact); generated turnaround front kept in source/ as identity reference only, not used as dial0",
             "gold chain+katana present in every direction (gate gold_px per direction)",
             "headband blue circle front/3Q-front only by anatomy; afro tail puff + headband tails authored in side/back views"],
      extra_front=afro_front_v7(chain=True))
    g2=build("pantera-2d",pan_figs,
      swaps={"attires":{"classic-purple":"DEFAULT this pack (mask, armbands, gloves, purple spotted tights, knee pads, red-strap boots, tail)",
                        "other_attires":"swap slots on same pivots/dial: mask/head, armbands, gloves, tights, knee_pads, boots, tail (crimson/bronze/snow-leopard exist in 3D; 2D versions owed per attire, same canonical pivots)"},
             "mouth":["mask snarl fixed; expression via mask swap"],"hands":["fist dorsal","open/grab owed as hand swaps"],
             "direction":"dial 0-7"},
      notes=["2D Pantera occasional fun swap ONLY; 3D Pantera remains show default (Gumball style). 2D is 2D, 3D is 3D; this pack never replaces/flattens 3D Pantera",
             "identity from classic V6 3D proof sheet (purple attire) in source/"])
    print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk not in("directions","bone_consistency")} for k,v in
          {"afrobeatz":g1,"pantera-2d":g2}.items()},indent=1))
