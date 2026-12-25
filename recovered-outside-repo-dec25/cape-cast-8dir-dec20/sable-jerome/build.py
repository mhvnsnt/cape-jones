#!/usr/bin/env python3
"""Measured 8-dir packs Sable+Jerome. Jerome full 8; Sable front only
(generation of missing views blocked by media safety check 2026-12-20,
not retried per instruction; no procedural substitutes)."""
import json,math,os,hashlib,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cv2
from skimage.morphology import skeletonize
from rtmlib import Wholebody

ROOT=os.path.expanduser("~/workspace/cape-cast-8dir-dec20/sable-jerome")
DIRS=["01-front","02-3q-front-right","03-side-right","04-3q-back-right","05-back","06-3q-back-left","07-side-left","08-3q-front-left"]
NAMES=["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R","wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R","foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES=[("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),("nose","shoulder_L"),("nose","shoulder_R"),("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R")]
PAL={"outline":(0,200,255),"inner":(255,46,166),"shadow":(51,85,255),"highlight":(255,140,0),"medial":(0,200,90),"bone":(255,60,60),"joint":(255,220,0),"face":(120,255,60)}
CANON_H,BASE,W,H=1400,1460,1000,1500
det=Wholebody(to_openpose=False,mode="balanced",backend="onnxruntime",device="cpu")

def key_white(path):
    im=Image.open(path).convert("RGB"); a=np.array(im).astype(int)
    dist=np.sqrt(((255-a)**2).sum(2))
    alpha=np.clip((dist-18)/40,0,1)
    out=np.dstack([np.array(im),(alpha*255).astype(np.uint8)])
    return Image.fromarray(out,"RGBA")

def key_navy(path):
    im=Image.open(path).convert("RGB"); a=np.array(im).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    bg=((b>r+25)&(b>g+10))  # navy bg + purple floor ellipse
    alpha=np.where(bg,0,255).astype(np.uint8)
    # largest component, fill holes
    n,lab,stats,_=cv2.connectedComponentsWithStats((alpha>0).astype(np.uint8),8)
    keep=np.zeros_like(alpha); keep[lab==1+np.argmax(stats[1:,4])]=255
    keep[bg]=0  # enclosed navy wedge between arm/torso stays transparent
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    return Image.fromarray(np.dstack([np.array(im),keep]),"RGBA")

def components(im,nwant):
    a=np.array(im)[...,3]>40
    n,lab,stats,_=cv2.connectedComponentsWithStats(a.astype(np.uint8),8)
    idx=sorted(range(1,n),key=lambda i:-stats[i,4])[:nwant]
    idx=sorted(idx,key=lambda i:stats[i,0])
    figs=[]
    for i in idx:
        x,y,w,h,_=stats[i]; pad=12
        x0,y0=max(0,x-pad),max(0,y-pad)
        crop=np.array(im)[y0:y+h+pad,x0:x+w+pad].copy()
        m=(lab[y0:y+h+pad,x0:x+w+pad]==i)
        # keep alpha only on this component (dilated 2 for AA edge)
        md=cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))>0
        crop[...,3]=np.where(md,crop[...,3],0)
        figs.append(Image.fromarray(crop,"RGBA"))
    return figs

def normalize(im):
    a=np.array(im)[...,3]>16; ys,xs=np.where(a)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]; h=bbox[3]-bbox[1]+1
    s=CANON_H/h; scaled=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    canvas=Image.new("RGBA",(W,H),(0,0,0,0))
    x=round(W/2-xs.mean()*s); y=round(BASE-bbox[3]*s)
    canvas.alpha_composite(scaled,(x,y))
    return canvas,{"src_bbox":bbox,"src_height_px":int(h),"scale":round(s,4),"offset":[x,y]}

def measure(im):
    a=np.array(im); alpha=a[...,3]>16; ys,xs=np.where(alpha)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    white=np.full(a.shape[:2]+(3,),255,np.uint8); al=a[...,3:4].astype(float)/255
    comp=(a[...,:3]*al+white*(1-al)).astype(np.uint8)
    kpts,scores=det(comp[...,::-1].copy())
    lm={}
    if len(kpts):
        for i,name in enumerate(NAMES):
            lm[name]={"xy":[round(float(kpts[0][i][0]),1),round(float(kpts[0][i][1]),1)],"visibility":round(float(scores[0][i]),3)}
    # landmark in silhouette (dilated 25px tolerance for joints on edge)
    dil=cv2.dilate(alpha.astype(np.uint8),np.ones((51,51),np.uint8))>0
    inside=sum(1 for p in lm.values() if 0<=int(p["xy"][1])<H and 0<=int(p["xy"][0])<W and dil[int(p["xy"][1]),int(p["xy"][0])])
    border=int(max(a[0,:,3].max(),a[-1,:,3].max(),a[:,0,3].max(),a[:,-1,3].max()))
    bones={}
    for u,v in BONES:
        if u in lm and v in lm: bones[f"{u}-{v}"]=round(math.dist(lm[u]["xy"],lm[v]["xy"])/CANON_H,4)
    return {"bbox":bbox,"height_px":bbox[3]-bbox[1]+1,"border_alpha_max":border,
            "pose_found":bool(lm),"landmarks":lm,"landmarks_in_silhouette":f"{inside}/{len(lm)}",
            "bones_norm":bones}

def overlays(im,lm):
    a=np.array(im); alpha=a[...,3]>16; lum=a[...,:3].astype(float).mean(2)
    ink=alpha&(lum<70); shadow=alpha&(lum>=70)&(lum<140); high=alpha&(lum>215)
    edge=alpha&~(cv2.erode(alpha.astype(np.uint8),np.ones((5,5),np.uint8))>0)
    outs={}
    for mode in ("skeleton","full","combined"):
        base=np.full((H,W,3),255,np.uint8)
        if mode in ("full","combined"):
            base[shadow]=tuple(int(c*.45+255*.55) for c in PAL["shadow"])
            base[high]=tuple(int(c*.5+255*.5) for c in PAL["highlight"])
            base[ink]=PAL["inner"]; base[edge]=PAL["outline"]
            sk=skeletonize(alpha[::2,::2]); ys,xs=np.where(sk); base[cv2.dilate((np.indices(base.shape[:2])[0]*0).astype(np.uint8),np.ones((1,1),np.uint8))>99]=PAL["medial"]
            med=np.zeros(alpha.shape,np.uint8); med[ys*2,xs*2]=1; base[cv2.dilate(med,np.ones((3,3),np.uint8))>0]=PAL["medial"]
        else:
            al=a[...,3:4].astype(float)/255; base=(a[...,:3]*al+base*(1-al)).astype(np.uint8)
        img=Image.fromarray(base); d=ImageDraw.Draw(img)
        if mode in ("skeleton","combined") and lm:
            for u,v in BONES:
                if u in lm and v in lm: d.line([tuple(lm[u]["xy"]),tuple(lm[v]["xy"])],fill=PAL["bone"],width=6)
            for k,p in lm.items():
                x,y=p["xy"]; r=11; col=PAL["face"] if k in ("nose","eye_L","eye_R","ear_L","ear_R") else PAL["joint"]
                d.ellipse([x-r,y-r,x+r,y+r],fill=col,outline=(0,0,0),width=2)
        # legend
        d.rectangle([8,8,430,118],fill=(255,255,255),outline=(0,0,0),width=2)
        items=[("outline cyan",PAL["outline"]),("inner magenta",PAL["inner"]),("shadow blue",PAL["shadow"]),("highlight orange",PAL["highlight"]),("medial green",PAL["medial"]),("bone red",PAL["bone"]),("joint yellow",PAL["joint"]),("face lime",PAL["face"])]
        for i,(t,c) in enumerate(items):
            x=16+(i%2)*210; y=14+(i//2)*26; d.rectangle([x,y,x+20,y+16],fill=c,outline=(0,0,0)); d.text((x+26,y+2),t,fill=(0,0,0))
        outs[mode]=img
    return outs

def sheet(imgs,labels,path,cols=4,cell=(500,760)):
    rows=math.ceil(len(imgs)/cols)
    S=Image.new("RGB",(cols*cell[0],rows*cell[1]),(255,255,255)); d=ImageDraw.Draw(S)
    for i,(im,lab) in enumerate(zip(imgs,labels)):
        t=im.copy(); t.thumbnail((cell[0]-16,cell[1]-44))
        bg=Image.new("RGBA",t.size,(255,255,255,255))
        if t.mode=="RGBA": bg.alpha_composite(t); t=bg.convert("RGB")
        x=(i%cols)*cell[0]+(cell[0]-t.width)//2; y=(i//cols)*cell[1]+34
        S.paste(t,(x,y)); d.text(((i%cols)*cell[0]+12,(i//cols)*cell[1]+10),lab,fill=(0,0,0))
    S.save(path,quality=88)

def process(char,figs,swaps,notes):
    """figs: dict dirname->PIL (pre-normalize)"""
    base=os.path.join(ROOT,char)
    for d in ("directions","overlays","proof"): os.makedirs(os.path.join(base,d),exist_ok=True)
    norm={}; meas={}
    for name,im in figs.items():
        n,tr=normalize(im); norm[name]=n
        n.save(os.path.join(base,"directions",name+".png"))
        m=measure(n); m["normalize"]=tr; m["sha256"]=hashlib.sha256(open(os.path.join(base,"directions",name+".png"),"rb").read()).hexdigest()
        meas[name]=m
        for mode,ov in overlays(n,m["landmarks"]).items():
            ov.save(os.path.join(base,"overlays",f"{name}-{mode}.jpg"),quality=88)
        print(char,name,"h",m["height_px"],"border",m["border_alpha_max"],"pose",m["pose_found"],m["landmarks_in_silhouette"],flush=True)
    order=[d for d in DIRS if d in norm]
    sheet([norm[d] for d in order],order,os.path.join(base,"proof",f"{char}-8dir-sheet.jpg"))
    for mode in ("skeleton","full","combined"):
        sheet([Image.open(os.path.join(base,"overlays",f"{d}-{mode}.jpg")) for d in order],
              [f"{d} {mode}" for d in order],os.path.join(base,"proof",f"{char}-gp-{mode}-sheet.jpg"))
    # turntable
    fr=os.path.join(base,"proof","frames"); os.makedirs(fr,exist_ok=True)
    seq=order*2
    for i,d in enumerate(seq):
        bg=Image.new("RGBA",(W,H),(255,255,255,255)); bg.alpha_composite(norm[d])
        bg.convert("RGB").resize((640,960)).save(os.path.join(fr,f"{i:03d}.jpg"),quality=90)
    subprocess.run(["ffmpeg","-y","-framerate","2","-i",os.path.join(fr,"%03d.jpg"),
        "-c:v","libx264","-pix_fmt","yuv420p","-r","24",os.path.join(base,"proof",f"{char}-turntable.mp4")],
        capture_output=True)
    # zoom joints proof (proof crops only, not rig pieces)
    zooms=[]
    for d in order:
        lm=meas[d]["landmarks"]
        for j in ("wrist_R","elbow_R","knee_R"):
            if j in lm:
                x,y=lm[j]["xy"]; box=(max(0,int(x-140)),max(0,int(y-140)),min(W,int(x+140)),min(H,int(y+140)))
                zooms.append((norm[d].crop(box),f"{d} {j}"))
    if zooms: sheet([z[0] for z in zooms],[z[1] for z in zooms],os.path.join(base,"proof",f"{char}-zoom-joints.jpg"),cols=6,cell=(300,340))
    heights=[meas[d]["height_px"] for d in order]
    keys=set().union(*[set(meas[d]["bones_norm"]) for d in order]) if order else set()
    consist={}
    for k in sorted(keys):
        vals=[meas[d]["bones_norm"][k] for d in order if k in meas[d]["bones_norm"]]
        med=float(np.median(vals))
        consist[k]={"median_norm":round(med,4),"max_deviation_pct":round(max(abs(v-med)/med*100 for v in vals),1) if med else None}
    gate={"character":char,"status":"NOT APPROVED pending verdict","directions_present":order,
      "directions_missing":[d for d in DIRS if d not in norm],
      "border_alpha_max":max(meas[d]["border_alpha_max"] for d in order),
      "canonical_height_px":CANON_H,"height_deviation_px":max(heights)-min(heights) if heights else None,
      "pose_found":f"{sum(meas[d]['pose_found'] for d in order)}/{len(order)}",
      "landmarks_in_silhouette":{d:meas[d]["landmarks_in_silhouette"] for d in order},
      "bone_consistency":consist,"notes":notes}
    gate["gate"]="PASS" if (len(order)==8 and gate["border_alpha_max"]==0 and gate["height_deviation_px"]<=2) else "FAIL-INCOMPLETE"
    json.dump(gate,open(os.path.join(base,"proof","gate.json"),"w"),indent=1)
    manifest={"character":char,"status":"NOT APPROVED pending verdict","canonical":{"height_px":CANON_H,"baseline_px":BASE,"canvas":[W,H],"transform":"similarity only"},
      "dial":{str(i):{"direction":DIRS[i],"file":f"directions/{DIRS[i]}.png" if DIRS[i] in norm else None,
        "pivots":{k:v["xy"] for k,v in meas[DIRS[i]]["landmarks"].items()} if DIRS[i] in meas else {},
        "mirror_of":DIRS[i-4] if i>=5 else None} for i in range(8)},
      "swaps":swaps,"gp_palette":{k:"#%02X%02X%02X"%v for k,v in PAL.items()},
      "scroll":"[ prev / ] next drawing substitution per part layer, same peg/pivot/canonical scale",
      "measurements":meas,"notes":notes}
    json.dump(manifest,open(os.path.join(base,"rig-manifest.json"),"w"),indent=1)
    return gate

# Jerome: front (navy key) + 4 generated views, 3 baked mirrors
jraw=[f for f in os.listdir(os.path.join(ROOT,"jerome/raw")) if f.endswith(".webp")][0]
jfigs=components(key_white(os.path.join(ROOT,"jerome/raw",jraw)),4)
assert len(jfigs)==4, len(jfigs)
j={"01-front":key_navy(os.path.join(ROOT,"jerome/raw/front-source.png")),
   "02-3q-front-right":jfigs[0],"03-side-right":jfigs[1],"04-3q-back-right":jfigs[2],"05-back":jfigs[3]}
# mirrors baked from normalized? mirror raw then normalize (same similarity)
j["06-3q-back-left"]=j["04-3q-back-right"].transpose(Image.FLIP_LEFT_RIGHT)
j["07-side-left"]=j["03-side-right"].transpose(Image.FLIP_LEFT_RIGHT)
j["08-3q-front-left"]=j["02-3q-front-right"].transpose(Image.FLIP_LEFT_RIGHT)
jg=process("jerome",j,["mouth","hands","direction"],
  ["Built on v3 front (NOT APPROVED, wrists flush standard-setter); whole pack NOT APPROVED.",
   "Generated views eye-checked standalone: identity/wicks/sunglasses/leopard jacket/cross/tattoos held; diamond grill not visible (mouth closed) in generated views - defect.",
   "Mirrors baked vertical-axis, hands re-eye-checked: dorsal, thumb inside; cross pendant mirrors (symmetric, no text)."])

# Sable: front only - missing-view generation blocked, no substitute
sfigs=components(key_white(os.path.join(ROOT,"sable/raw/front-source.png")),1)
sg=process("sable",{"01-front":sfigs[0]},["mouth","eyes","hands","outfits approved","chowder snow-leopard","direction"],
  ["Front = approved-perfect rig assembly (neutral-on-white), exact thin straps/choker untouched.",
   "MISSING 7 directions: media generation of missing views was blocked by safety check 2026-12-20 and not retried/rewritten per instruction; no existing side/back Sable material found in workspace; no procedural/flattened substitute made (law).",
   "Chowder snow-leopard moving texture stays inside outfit behind linework in outfit-rig layer, not baked into direction plate."])
json.dump({"sable":sg,"jerome":jg},open(os.path.join(ROOT,"proof","gate-both.json"),"w"),indent=1)
print("JEROME",jg["gate"],jg["border_alpha_max"],jg["height_deviation_px"],jg["pose_found"])
print("SABLE",sg["gate"],sg["directions_missing"])
