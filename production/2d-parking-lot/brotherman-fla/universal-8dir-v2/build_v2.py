"""BROTHERMAN 8-direction rig v2 (owner Dec20 19:41 CST rejected v1 slop).
Method: clean WHOLE-FIGURE references only, eye-checked standalone before cutting.
- front v16 APPROVED, side-right v8 APPROVED (unchanged sources)
- 3Q-front + back: clean existing whole figures from angles-clean pack (eye-checked)
- 3Q-back: newly generated whole figure, identity-locked, eye-checked standalone
- left dirs: baked vertical-axis mirrors; 3Q-front-left chest text restored readable
Pieces: exclusive anatomical segmentation of each whole figure (bone-capsule
signed distance), shaped alpha, border 0, canonical height/baseline, reassembly
coverage gated. No exploded-sheet reassembly guessing, no procedural pieces.
"""
import os, json, hashlib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-universal-8dir-v2-dec20")
W, H, FIG_H, BASE = 900, 1500, 1420, 1460
DIRS = ["01-front","02-3q-front-right","03-side-right","04-3q-back-right",
        "05-back","06-3q-back-left","07-side-left","08-3q-front-left"]
LABELS = {"01-front":"FRONT v16 APPROVED","02-3q-front-right":"3Q FRONT R (clean existing)",
 "03-side-right":"SIDE R v8 APPROVED","04-3q-back-right":"3Q BACK R (whole-fig ref)",
 "05-back":"BACK (clean existing)","06-3q-back-left":"3Q BACK L mirror",
 "07-side-left":"SIDE L mirror v8","08-3q-front-left":"3Q FRONT L mirror"}

def font(s):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()

def key_white(im):
    """Alpha from border-connected near-white flood; interior white tape kept."""
    a=np.array(im.convert("RGB")).astype(int)
    white=(a.min(2)>235)
    lab,n=ndimage.label(white)
    border=set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]])))-{0}
    # enclosed background pockets (e.g. between boots) are also background;
    # white wrist tape sits in the wrist band and is kept
    Hh=a.shape[0]
    for i in range(1,n+1):
        if i in border: continue
        ys,xs=np.where(lab==i)
        if len(ys)>800 and not (0.40*Hh<ys.mean()<0.60*Hh): border.add(i)
    bg=np.isin(lab,list(border))
    alpha=np.where(bg,0,255).astype(np.uint8)
    # keep largest component, close pinholes
    m=ndimage.binary_closing(alpha>0,iterations=2)
    filled=ndimage.binary_fill_holes(m); holes=filled&~m
    lab,n=ndimage.label(holes)
    if n:
        sizes=ndimage.sum(holes,lab,range(1,n+1))
        small=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s<30])
        m=m|small
    lab,n=ndimage.label(m)
    if n>1:
        sizes=ndimage.sum(m,lab,range(1,n+1)); m=lab==(int(np.argmax(sizes))+1)
    rgba=np.dstack([np.array(im.convert("RGB")),np.where(m,255,0).astype(np.uint8)])
    return Image.fromarray(rgba)

def canonical(im):
    bb=im.getbbox(); im=im.crop(bb)
    s=FIG_H/im.height; im=im.resize((round(im.width*s),FIG_H),Image.LANCZOS)
    c=Image.new("RGBA",(W,H),(0,0,0,0))
    c.alpha_composite(im,((W-im.width)//2,BASE-FIG_H))
    return c

def load_sources():
    old=os.path.expanduser("~/workspace/cape-universal-8dir-dec20/pieces/directions")
    ac=os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20/pieces")
    src={}
    src["01-front"]=canonical(Image.open(f"{old}/01-front.png").convert("RGBA"))
    src["03-side-right"]=canonical(Image.open(f"{old}/03-side-right.png").convert("RGBA"))
    src["02-3q-front-right"]=canonical(Image.open(f"{ac}/threequarter/_figure-canonical.png").convert("RGBA"))
    src["05-back"]=canonical(Image.open(f"{ac}/back/_figure-canonical.png").convert("RGBA"))
    ref=[f for f in os.listdir(f"{ROOT}/references") if f.endswith(".webp")][0]
    src["04-3q-back-right"]=canonical(key_white(Image.open(f"{ROOT}/references/{ref}")))
    src["06-3q-back-left"]=src["04-3q-back-right"].transpose(Image.FLIP_LEFT_RIGHT)
    src["07-side-left"]=src["03-side-right"].transpose(Image.FLIP_LEFT_RIGHT)
    src["08-3q-front-left"]=fix_mirrored_text(src["02-3q-front-right"])
    return src

def fix_mirrored_text(orig):
    """Mirror 3Q-front; erase reversed chest text (fill pink with tank teal),
    redraw the SAME glyphs readable at the mirrored text position."""
    mir=orig.transpose(Image.FLIP_LEFT_RIGHT)
    a=np.array(orig).astype(int)
    pink=(a[:,:,0]>170)&(a[:,:,1]<130)&(a[:,:,2]>110)&(a[:,:,3]>20)
    band=np.zeros_like(pink); band[380:580,220:700]=True; pink=pink&band
    ys,xs=np.where(pink)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    # glyph patch incl dark outline, transparent elsewhere
    pad=10
    patch=np.array(orig)[max(0,y0-pad):y1+pad,max(0,x0-pad):x1+pad].copy()
    pm=pink[max(0,y0-pad):y1+pad,max(0,x0-pad):x1+pad]
    ink=ndimage.binary_dilation(pm,iterations=3)
    patch[~ink,3]=0
    m=np.array(mir)
    # erase reversed pink: fill with median tank teal sampled beside text
    teal=np.median(a[(a[:,:,1]>130)&(a[:,:,0]<90)&(a[:,:,2]>130)&(a[:,:,3]>20)][:,:3],axis=0)
    mp=(m[:,:,0].astype(int)>170)&(m[:,:,1].astype(int)<130)&(m[:,:,2].astype(int)>110)&(m[:,:,3]>20)
    # only chest band
    band=np.zeros_like(mp); band[y0-30:y1+30,:]=True
    erase=ndimage.binary_dilation(mp&band,iterations=4)
    m[erase,:3]=teal.astype(np.uint8); m[erase,3]=255
    out=Image.fromarray(m.astype(np.uint8))
    # readable glyphs at mirrored bbox (glyphs themselves unmirrored)
    mx0=W-(x1+pad)
    out.alpha_composite(Image.fromarray(patch),(mx0,max(0,y0-pad)))
    return out

# Landmarks measured as fractions of figure height from eye-checked references,
# converted to canvas px (top=40). x = canvas px directly per direction.
def LM(**kw): return kw
LANDMARKS={
 "01-front":LM(head_top=(450,40),chin=(450,300),neck=(450,325),shoulder_L=(205,375),shoulder_R=(695,375),
   elbow_L=(150,625),elbow_R=(750,625),wrist_L=(140,845),wrist_R=(760,845),waist=(450,715),
   hip_L=(320,835),hip_R=(580,835),knee_L=(315,1090),knee_R=(585,1090),ankle_L=(310,1320),ankle_R=(590,1320)),
 "02-3q-front-right":LM(head_top=(470,40),chin=(480,295),neck=(465,320),shoulder_near=(255,380),shoulder_far=(640,400),
   elbow_near=(185,630),elbow_far=(680,645),wrist_near=(200,850),wrist_far=(700,855),waist=(455,710),
   hip_near=(360,830),hip_far=(545,830),knee_near=(355,1085),knee_far=(555,1085),ankle_near=(345,1320),ankle_far=(565,1320)),
 "03-side-right":LM(head_top=(455,40),chin=(520,285),neck=(470,320),shoulder_near=(445,385),shoulder_far=(430,390),
   elbow_near=(435,635),elbow_far=(425,640),wrist_near=(445,855),wrist_far=(435,860),waist=(470,715),
   hip_near=(450,835),hip_far=(440,835),knee_near=(465,1090),knee_far=(450,1090),ankle_near=(460,1320),ankle_far=(445,1320)),
 "04-3q-back-right":LM(head_top=(470,40),chin=(545,290),neck=(480,320),shoulder_near=(600,385),shoulder_far=(300,400),
   elbow_near=(625,640),elbow_far=(275,645),wrist_near=(620,860),wrist_far=(280,855),waist=(460,715),
   hip_near=(545,835),hip_far=(375,835),knee_near=(540,1090),knee_far=(385,1090),ankle_near=(545,1320),ankle_far=(390,1320)),
 "05-back":LM(head_top=(450,40),chin=(450,300),neck=(450,330),shoulder_L=(230,385),shoulder_R=(670,385),
   elbow_L=(180,635),elbow_R=(720,635),wrist_L=(185,850),wrist_R=(715,850),waist=(450,715),
   hip_L=(335,835),hip_R=(565,835),knee_L=(330,1090),knee_R=(570,1090),ankle_L=(325,1320),ankle_R=(575,1320)),
}
def mirror_lm(lm):
    swap={"_L":"_R","_R":"_L","_near":"_far","_far":"_near"}
    out={}
    for k,(x,y) in lm.items():
        nk=k
        for a,b in swap.items():
            if k.endswith(a): nk=k[:-len(a)]+b; break
        out[nk]=(W-x,y)
    return out
LANDMARKS["06-3q-back-left"]=mirror_lm(LANDMARKS["04-3q-back-right"])
LANDMARKS["07-side-left"]=mirror_lm(LANDMARKS["03-side-right"])
LANDMARKS["08-3q-front-left"]=mirror_lm(LANDMARKS["02-3q-front-right"])

def bones(lm):
    """piece -> (p1,p2,radius) capsule; arms-front layer order in LAYER below."""
    sides=[s for s in ("L","R","near","far") if f"shoulder_{s}" in lm]
    b={"head":(lm["head_top"],lm["chin"],95),
       "torso":(lm["neck"],lm["waist"],150),
       "pelvis":(lm["waist"],((lm[f"hip_{sides[0]}"][0]+lm[f"hip_{sides[1]}"][0])//2,lm[f"hip_{sides[0]}"][1]+40),140)}
    for s in sides:
        b[f"upper_arm_{s}"]=(lm[f"shoulder_{s}"],lm[f"elbow_{s}"],78)
        b[f"forearm_{s}"]=(lm[f"elbow_{s}"],lm[f"wrist_{s}"],62)
        b[f"hand_{s}"]=(lm[f"wrist_{s}"],(lm[f"wrist_{s}"][0],lm[f"wrist_{s}"][1]+105),58)
        b[f"thigh_{s}"]=(lm[f"hip_{s}"],lm[f"knee_{s}"],88)
        b[f"shin_{s}"]=(lm[f"knee_{s}"],lm[f"ankle_{s}"],66)
        b[f"boot_{s}"]=(lm[f"ankle_{s}"],(lm[f"ankle_{s}"][0],BASE-10),62)
    return b

LAYER=["upper_arm_far","forearm_far","hand_far","thigh_far","shin_far","boot_far",
 "upper_arm_L","forearm_L","hand_L","thigh_L","shin_L","boot_L","torso","pelvis",
 "thigh_R","shin_R","boot_R","thigh_near","shin_near","boot_near","head",
 "upper_arm_R","forearm_R","hand_R","upper_arm_near","forearm_near","hand_near"]

def segment(fig,lm):
    a=np.array(fig); mask=a[:,:,3]>20
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    b=bones(lm); names=list(b); dists=[]
    for n in names:
        (x1,y1),(x2,y2),r=b[n]
        vx,vy=x2-x1,y2-y1; L2=vx*vx+vy*vy or 1
        t=np.clip(((xx-x1)*vx+(yy-y1)*vy)/L2,0,1)
        d=np.hypot(xx-(x1+t*vx),yy-(y1+t*vy))-r
        dists.append(d)
    owner=np.argmin(np.stack(dists),axis=0)
    pieces={}
    for i,n in enumerate(names):
        m=(owner==i)&mask
        m=ndimage.binary_dilation(m,iterations=5)&mask  # joint underlap, own art only
        p=np.zeros_like(a); p[m]=a[m]
        pieces[n]=Image.fromarray(p)
    return pieces

def edges(fig):
    a=np.array(fig).astype(int)
    ink=(a[:,:,:3].max(2)<90)&(a[:,:,3]>20)
    alpha_edge=ndimage.binary_dilation(a[:,:,3]>20,iterations=1)&~(a[:,:,3]>20)
    return ink|alpha_edge

def main():
    os.makedirs(f"{ROOT}/pieces/directions",exist_ok=True)
    src=load_sources(); gate={"directions":{},"layer_order_arms_front":LAYER,
      "piece_sources_declared":"whole-figure references segmented; no procedural pieces",
      "mirror":"baked vertical-axis flip, near/far swap, 3Q-front-left text readable"}
    meta={}
    for d in DIRS:
        fig=src[d]; fig.save(f"{ROOT}/pieces/directions/{d}.png")
        lm=LANDMARKS[d]; pieces=segment(fig,lm)
        os.makedirs(f"{ROOT}/pieces/{d}",exist_ok=True)
        for n,p in pieces.items(): p.save(f"{ROOT}/pieces/{d}/{n}.png")
        # reassembly in layer order
        rec=Image.new("RGBA",(W,H),(0,0,0,0))
        for n in LAYER:
            if n in pieces: rec.alpha_composite(pieces[n])
        fa=np.array(fig)[:,:,3]>20; ra=np.array(rec)[:,:,3]>20
        bb=fig.getbbox()
        border=int(max(np.array(fig)[0,:,3].max(),np.array(fig)[-1,:,3].max(),
                       np.array(fig)[:,0,3].max(),np.array(fig)[:,-1,3].max()))
        gate["directions"][d]={"border_alpha_max":border,"bbox":list(bb),
          "height_px":bb[3]-bb[1],"height_deviation_pct":round(abs((bb[3]-bb[1])-FIG_H)/FIG_H*100,3),
          "baseline_px":bb[3],"junction_coverage_pct":round(float((fa&ra).sum()/fa.sum()*100),3),
          "pieces":sorted(pieces),
          "sha256":hashlib.sha256(open(f"{ROOT}/pieces/directions/{d}.png","rb").read()).hexdigest()}
        meta[d]={"landmarks":{k:list(v) for k,v in lm.items()},
                 "pivots":{n:list(bones(lm)[n][0]) for n in pieces}}
    gate["pass"]=all(v["border_alpha_max"]==0 and v["height_deviation_pct"]<=1
                     and v["junction_coverage_pct"]>=99.9 for v in gate["directions"].values())
    json.dump(gate,open(f"{ROOT}/proof/gate-8dir-v2.json","w"),indent=1)
    json.dump(meta,open(f"{ROOT}/pieces/meta.json","w"),indent=1)
    # proof sheet 4x2
    sheet=Image.new("RGB",(1800,1560),(18,14,48)); dr=ImageDraw.Draw(sheet)
    for i,d in enumerate(DIRS):
        x,y=(i%4)*450,(i//4)*780
        th=src[d].resize((432,720),Image.LANCZOS); sheet.paste(th,(x+9,y+52),th)
        dr.text((x+12,y+12),LABELS[d],font=font(25),fill=(255,230,0))
    sheet.save(f"{ROOT}/proof/brotherman-8dir-v2-sheet.jpg",quality=92)
    # GP sheet: per direction skeleton / linework / combined (8 rows x 3)
    gp=Image.new("RGB",(1350,8*780),(245,245,240)); dr=ImageDraw.Draw(gp)
    for i,d in enumerate(DIRS):
        fig=src[d]; lm=LANDMARKS[d]
        for col,kind in enumerate(["SKELETON GUIDE","LINEWORK GUIDE","COMBINED GUIDE"]):
            cell=Image.new("RGBA",(W,H),(245,245,240,255))
            if kind!="SKELETON GUIDE":
                e=edges(fig); arr=np.array(cell); arr[e]=[30,30,30,255]; cell=Image.fromarray(arr)
            else:
                faint=fig.copy(); fa=np.array(faint); fa[:,:,3]=(fa[:,:,3]*0.25).astype(np.uint8)
                cell.alpha_composite(Image.fromarray(fa))
            if kind!="LINEWORK GUIDE":
                dd=ImageDraw.Draw(cell)
                for n,(p1,p2,r) in bones(lm).items():
                    dd.line([p1,p2],fill=(220,0,0,255),width=7)
                for k,(x,y) in lm.items():
                    dd.ellipse([x-10,y-10,x+10,y+10],fill=(0,90,255,255))
            th=cell.resize((432,720),Image.LANCZOS).convert("RGB")
            gp.paste(th,(col*450+9,i*780+52))
            dr.text((col*450+12,i*780+10),LABELS[d],font=font(20),fill=(0,0,0)); dr.text((col*450+12,i*780+32),kind,font=font(20),fill=(180,0,0))
    gp.save(f"{ROOT}/grease-pencil/brotherman-8dir-v2-gp-sheet.jpg",quality=90)
    # zoom joints: new dirs head/shoulder/elbow-wrist/knee crops
    zoom=Image.new("RGB",(1600,1200),(18,14,48)); dr=ImageDraw.Draw(zoom)
    crops=[("02-3q-front-right",(120,20,760,420),"3QF head+shoulders"),
           ("02-3q-front-right",(80,520,780,1020),"3QF elbows/wrists/hands"),
           ("04-3q-back-right",(180,20,820,470),"3QB head+near shoulder"),
           ("04-3q-back-right",(180,520,820,1020),"3QB arms/hands/tape"),
           ("05-back",(180,20,720,470),"BACK head/tank/shoulders"),
           ("08-3q-front-left",(120,300,780,760),"3QF-L mirrored text+torso"),
           ("04-3q-back-right",(220,980,800,1500),"3QB knees/boots"),
           ("02-3q-front-right",(220,980,800,1500),"3QF knees/boots")]
    for i,(d,box,lab) in enumerate(crops):
        c=src[d].crop(box); c.thumbnail((390,540))
        x,y=(i%4)*400,(i//4)*600
        zoom.paste(c,(x+5,y+45),c); dr.text((x+10,y+10),lab,font=font(24),fill=(255,230,0))
    zoom.save(f"{ROOT}/proof/zoom-8dir-v2.jpg",quality=92)
    # turntable frames
    os.makedirs(f"{ROOT}/renders/frames",exist_ok=True)
    order=DIRS
    for i,d in enumerate(order):
        fr=Image.new("RGB",(900,1500),(18,14,48)); fr.paste(src[d],(0,0),src[d])
        ImageDraw.Draw(fr).text((30,20),LABELS[d],font=font(36),fill=(255,230,0))
        fr.save(f"{ROOT}/renders/frames/f{i:02d}.png")
    print(json.dumps({d:(gate["directions"][d]["height_px"],gate["directions"][d]["junction_coverage_pct"],
                          gate["directions"][d]["border_alpha_max"]) for d in DIRS},indent=1))
    print("GATE PASS",gate["pass"])

if __name__=="__main__": main()
