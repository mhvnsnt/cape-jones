"""v8 tiers: 266 (24 yaw x11+2 poles), 354 (32 yaw x11+2), trick pieces.
New yaw cells transform-warped from nearest 178 cell, provenance labelled.
Clean alpha, all-white default eyes, no black halo (inherited)."""
from PIL import Image, ImageDraw, ImageFilter
import os, json, math, glob
B=os.path.expanduser("~/workspace/cape-jones-rig")
man178=json.load(open(f"{B}/assets/cells178/manifest.json"))
by={}
for c in man178["cells"]:
    if c["yaw_deg"] is not None: by[(c["yaw_deg"],c["pitch_deg"])]=c
    else: by[("pole",c["pitch_deg"])]=c
def warp(im,sx=1.,sy=1.,dx=0,dy=0,skew=0.):
    w,h=im.size; t=im.resize((max(1,int(w*sx)),max(1,int(h*sy))),Image.LANCZOS)
    c=Image.new("RGBA",(w,h),(0,0,0,0)); c.alpha_composite(t,((w-t.width)//2+dx,(h-t.height)//2+dy))
    if skew: c=c.transform((w,h),Image.AFFINE,(1,skew,-skew*h/2,0,1,0),resample=Image.BICUBIC)
    return c
def nearest(yaw,pitch):
    ys=[y for (y,p) in by if p==pitch and y!="pole"]
    ny=min(ys,key=lambda y:min(abs(y-yaw),360-abs(y-yaw)))
    return by[(ny,pitch)],ny
def build_tier(n_yaw,dirname,label):
    out=f"{B}/assets/{dirname}/cells"; os.makedirs(out,exist_ok=True)
    pitches=[75,60,45,30,15,0,-15,-30,-45,-60,-75]; cells=[]; counts={}
    step=360/n_yaw
    for pitch in pitches:
        for i in range(n_yaw):
            yaw=round(i*step,2)
            if (yaw,pitch) in by:
                src=by[(yaw,pitch)]; img=Image.open(f"{B}/{src['file']}").convert("RGBA")
                kind=src["type"]; source=src["source"]
            else:
                src,ny=nearest(yaw,pitch); base=Image.open(f"{B}/{src['file']}").convert("RGBA")
                d=((yaw-ny+180)%360)-180
                img=warp(base,sx=1-0.004*abs(d),dx=int(d*1.2),skew=0.0015*d)
                kind=f"transform-derived:yaw-warp-{label}"; source=f"warp {d:+.2f}deg from y{ny} p{pitch:+d} ({src['type']})"
            fn=f"cell-y{yaw:06.2f}_p{pitch:+03d}.png".replace(".","_",1) if False else f"cell-y{str(yaw).replace('.','_')}_p{pitch:+d}.png"
            img.save(f"{out}/{fn}",optimize=False); counts[kind]=counts.get(kind,0)+1
            cells.append({"id":f"y{yaw}_p{pitch:+d}","yaw_deg":yaw,"pitch_deg":pitch,"type":kind,
              "file":f"assets/{dirname}/cells/{fn}","default_eyes":"all-white NO PUPILS","source":source})
    for pitch,name in [(90,"pole-top"),(-90,"pole-bottom")]:
        src=by[("pole",pitch)]; img=Image.open(f"{B}/{src['file']}").convert("RGBA")
        fn=f"cell-{name}_p{pitch:+d}.png"; img.save(f"{out}/{fn}",optimize=False)
        counts[src["type"]]=counts.get(src["type"],0)+1
        cells.append({"id":f"{name}_p{pitch:+d}","yaw_deg":None,"pitch_deg":pitch,"type":src["type"],
          "file":f"assets/{dirname}/cells/{fn}","default_eyes":"all-white NO PUPILS","source":src["source"]})
    total=n_yaw*11+2; assert len(cells)==total,(len(cells),total)
    json.dump({"rig":f"Cape Jones {total}-cell tier","grid":f"{n_yaw} yaw x 11 pitch rows + 2 poles = {total}",
      "yaw_step_deg":step,"pitch_deg":[90]+pitches+[-90],"counts":counts,"total":total,
      "law":"DEFAULT all-white eyes NO PUPILS; clean alpha no black halo; provenance per cell","cells":cells},
      open(f"{B}/assets/{dirname}/manifest.json","w"),indent=1)
    print(dirname,counts,"total",total)
    return cells
c266=build_tier(24,"cells266","266")
c354=build_tier(32,"cells354","354")
# contact sheets per pitch row (354) + full sheet
def sheet(cells,cols,path,tw=130):
    th=[]
    for c in cells:
        im=Image.open(f"{B}/{c['file']}").convert("RGBA"); im=im.crop(im.getchannel("A").getbbox())
        im.thumbnail((tw,int(tw*1.6))); th.append((c["id"]+" "+("SRC" if c["type"]=="source-art" else "GEN" if "generated" in c["type"] else "TRF"),im))
    cw=max(t.width for _,t in th)+8; ch=max(t.height for _,t in th)+24
    rows=(len(th)+cols-1)//cols; s=Image.new("RGBA",(cw*cols+10,ch*rows+10),(18,18,24,255)); d=ImageDraw.Draw(s)
    for i,(lab,t) in enumerate(th):
        x,y=10+(i%cols)*cw,10+(i//cols)*ch; s.alpha_composite(t,(x,y+16)); d.text((x,y+2),lab,fill=(255,255,0))
    s.save(path); print(path,s.size)
os.makedirs(f"{B}/proof/sheets354",exist_ok=True)
for p in [90,75,60,45,30,15,0,-15,-30,-45,-60,-75,-90]:
    row=[c for c in c354 if c["pitch_deg"]==p]
    sheet(row,max(1,len(row)),f"{B}/proof/sheets354/row-p{p:+d}.png",120)
sheet(c354,32,f"{B}/proof/contact-sheet-354.png",110)
sheet(c266,24,f"{B}/proof/contact-sheet-266.png",120)
# ---- tricks: 4 generated-drawn keys + transform variants hero angles ----
gen=sorted(glob.glob(f"{B}/assets/tricks/generated/*.webp"))[-1]
sheet_im=Image.open(gen).convert("RGB"); W,H=sheet_im.size
def key(im):
    im=im.convert("RGBA"); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if r>180 and g<110 and b>180: px[x,y]=(0,0,0,0)
            elif r>140 and b>140 and g<140: px[x,y]=(min(r,120),g,min(b,120),a)
    return im
trick_names=["fist-to-camera","foot-to-camera","wide-lens-hero","smear-multiples"]
tricks=[]; tout=f"{B}/assets/tricks/pieces"; os.makedirs(tout,exist_ok=True)
def add_trick(name,kind,img,source):
    fn=f"trick-{name}.png"; img.save(f"{tout}/{fn}",optimize=False)
    tricks.append({"id":name,"type":kind,"file":f"assets/tricks/pieces/{fn}",
      "default_eyes":"all-white NO PUPILS","source":source})
for i,name in enumerate(trick_names):
    cx,cy=i%2,i//2
    p=key(sheet_im.crop((cx*W//2+14,cy*H//2+14,(cx+1)*W//2-14,(cy+1)*H//2-14)))
    p=p.crop(p.getchannel("A").getbbox()); canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    p.thumbnail((736,1120)); canvas.alpha_composite(p,((800-p.width)//2,(1200-p.height)//2))
    add_trick(name+"-front","generated-drawn-key",canvas,"image-model trick sheet, identity-locked, magenta-keyed")
# transform trick variants: hero yaw x pitch x effect
def hero(yaw,pitch):
    c=by[(yaw,pitch)]; return Image.open(f"{B}/{c['file']}").convert("RGBA")
def smear(im):
    out=Image.new("RGBA",im.size,(0,0,0,0))
    for dx,a in [(-70,70),(-35,110),(0,255),(35,110),(70,70)]:
        t=im.copy(); t.putalpha(t.getchannel("A").point(lambda v,a=a:v*a//255))
        out.alpha_composite(t,(dx,0))
    return out
def barrel(im,k=0.18): # wide lens approx: horizontal stretch centre via resize+warp
    return warp(im,sx=1+k,sy=1-k*0.4)
effects={"smear":smear,"squash":lambda im:warp(im,sx=1.22,sy=0.78,dy=90),
 "stretch":lambda im:warp(im,sx=0.82,sy=1.2,dy=-60),"wide-lens":barrel,
 "tele-lens":lambda im:warp(im,sx=0.9,sy=0.94),"multiples":smear,
 "foreshorten-fist-scale":lambda im:warp(im,sx=1.12,sy=1.05),
 "cape-billow-scale":lambda im:warp(im,sx=1.18,sy=1.02,skew=0.03)}
for yaw in [0,45,90,180,270]:
    for pitch in [0,30,-30]:
        for eff,fn_ in effects.items():
            if len(tricks)>=76: break
            add_trick(f"{eff}-y{int(yaw)}-p{pitch:+d}","transform-derived:trick",fn_(hero(float(yaw),pitch)),
              f"{eff} transform of hero cell y{yaw} p{pitch:+d}")
json.dump({"tricks":tricks,"total":len(tricks),
 "counts":{k:sum(1 for t in tricks if t["type"]==k) for k in set(t["type"] for t in tricks)}},
 open(f"{B}/assets/tricks/manifest.json","w"),indent=1)
print("tricks",len(tricks))
sheet([{"id":t["id"],"type":t["type"],"file":t["file"]} for t in tricks],8,f"{B}/proof/trick-sheet.png",170)
# FLA piece count
pieces_per_cell=11  # avg: 12 front/3q/back, 8 side (88/8)
calc={"cells_354":354,"pieces_per_cell_avg":pieces_per_cell,"cell_pieces":354*pieces_per_cell,
 "face_banks_gumball_depth":525,"trick_pieces":len(tricks),
 "total_fla_pieces_full_coverage":354*pieces_per_cell+525+len(tricks),
 "note":"11 avg from 88 pieces/8dir; face banks eyes37x5+moths133+brows/hands/cape ~525 (GAP-STANDARD)"}
json.dump(calc,open(f"{B}/assets/cells354/fla-piece-count.json","w"),indent=1); print(calc)
