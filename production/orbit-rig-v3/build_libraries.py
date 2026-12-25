"""Libraries: expressions toward Gumball depth, eye/mouth/body/cape cycles,
hand library, pivots all directions, skew-where-necessary doctrine."""
from PIL import Image, ImageDraw
import os, json, glob, math
import numpy as np
B=os.path.expanduser("~/workspace/cape-jones-rig"); L=f"{B}/assets/libraries"
def key_np(im):
    a=np.array(im.convert("RGBA")).astype(int)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    mask=(r>180)&(g<110)&(b>120); a[mask]=[0,0,0,0]
    fringe=(r>140)&(b>140)&(g<140)&~mask
    a[fringe,0]=np.minimum(a[fringe,0],120); a[fringe,2]=np.minimum(a[fringe,2],120)
    return Image.fromarray(a.astype('uint8'))
def slice_grid(path,cols,rows,names,outdir):
    im=Image.open(path).convert("RGB"); W,H=im.size; os.makedirs(outdir,exist_ok=True); out=[]
    for i,name in enumerate(names):
        cx,cy=i%cols,i//cols
        p=key_np(im.crop((cx*W//cols+12,cy*H//rows+12,(cx+1)*W//cols-12,(cy+1)*H//rows-12)))
        bb=p.getchannel("A").getbbox()
        if bb: p=p.crop(bb)
        p.save(f"{outdir}/{name}.png"); out.append({"id":name,"file":f"{outdir.replace(B+'/','')}/{name}.png",
          "type":"generated-drawn","default_eyes":"all-white NO PUPILS"})
    return out
expr=slice_grid(f"{L}/generated/media-generation-production-animation-expressio-0-048a2962-b982-4a01-8a92-ff15fa0130ee.webp",
 4,3,["neutral-stern","angry","shouting","laughing","surprised","worried","smirk","determined","blink","side-eye","teeth-grit","yawn"],
 f"{L}/expressions")
cape=slice_grid(f"{L}/generated/media-generation-production-animation-cape-cycl-0-0b9d4211-4e20-4edc-8a5f-abbb76833fe2.webp",
 4,2,["hang","billow","sweep-left","sweep-right","flap-up","wrap","spread-wide","wind-stream"],f"{L}/cape-cycle")
# existing inventories
def inv(pattern):
    return [{"id":os.path.splitext(os.path.basename(f))[0],"file":f.replace(B+"/",""),"type":"actual-source"}
            for f in sorted(glob.glob(pattern))]
hands=inv(f"{B}/assets/fla-pieces/hands/*.png")
cape_src=inv(f"{B}/assets/fla-pieces/cape/*.png")
eyes_src=inv(f"{B}/assets/fla-pieces/eyes/*.png")
bank=json.load(open(f"{B}/assets/banks/bank.json"))
# cycles: frame lists referencing bank/cell/trick pieces (FLA cycle = ordered symbol frames)
eye_cycle=["default-blank","default-blank","closed","default-blank","look-left","default-blank","look-up","angry","sideeye","smug-sideeye"]
mouth_cycle=["stern-default","viseme-mbp","viseme-ah","viseme-ee","viseme-oh","viseme-oo","open","shout","smile","teeth"]
def warp(im,sx=1.,sy=1.,dy=0,skew=0.):
    w,h=im.size; t=im.resize((max(1,int(w*sx)),max(1,int(h*sy))),Image.LANCZOS)
    c=Image.new("RGBA",(w,h),(0,0,0,0)); c.alpha_composite(t,((w-t.width)//2,(h-t.height)//2+dy))
    if skew: c=c.transform((w,h),Image.AFFINE,(1,skew,-skew*h/2,0,1,0),resample=Image.BICUBIC)
    return c
front=Image.open(f"{B}/assets/cells178/cells/cell-y000_0-p+00.png").convert("RGBA")
def body_cycle(name,frames):
    out=f"{L}/body-cycles/{name}"; os.makedirs(out,exist_ok=True); refs=[]
    for i,im in enumerate(frames):
        im.save(f"{out}/frame-{i:02d}.png"); refs.append(f"assets/libraries/body-cycles/{name}/frame-{i:02d}.png")
    return {"frames":refs,"type":"transform-derived:cycle (skew/squash where necessary, drawn keys owed)","count":len(refs)}
idle=body_cycle("idle",[warp(front,sy=1+0.008*math.sin(i/8*6.28),dy=int(4*math.sin(i/8*6.28))) for i in range(8)])
walk=body_cycle("walk",[warp(front,sx=1+0.02*math.sin(i/8*6.28),dy=int(-14*abs(math.sin(i/8*6.28))),skew=0.02*math.cos(i/8*6.28)) for i in range(8)])
fight=body_cycle("fight",[warp(front,sx=1.05,sy=0.96,skew=s) for s in (-0.06,-0.03,0,0.05,0.08,0.03,0,-0.03)])
cape_gif=[Image.open(f"{B}/{c['file']}").convert("RGBA") for c in cape]
for im in cape_gif: im.thumbnail((420,630))
fr=[]
for im in cape_gif:
    f=Image.new("RGBA",(460,680),(18,18,24,255)); f.alpha_composite(im,((460-im.width)//2,25)); fr.append(f.convert("RGB"))
fr[0].save(f"{B}/proof/cape-cycle.gif",save_all=True,append_images=fr[1:],duration=180,loop=0)
# pivots all directions: measured alpha centroid + head/neck estimate per 354 cell row sample (16 yaw level)
pivots={}
for c in json.load(open(f"{B}/assets/cells354/manifest.json"))["cells"]:
    if c["pitch_deg"]==0 and c["yaw_deg"]%22.5==0:
        im=Image.open(f"{B}/{c['file']}").getchannel("A"); bb=im.getbbox()
        pivots[c["id"]]={"alpha_bbox":bb,"body_centroid":[(bb[0]+bb[2])//2,(bb[1]+bb[3])//2],
          "neck_estimate":[(bb[0]+bb[2])//2,bb[1]+int((bb[3]-bb[1])*0.22)],
          "shoulder_L_estimate":[bb[0]+int((bb[2]-bb[0])*0.28),bb[1]+int((bb[3]-bb[1])*0.26)],
          "shoulder_R_estimate":[bb[0]+int((bb[2]-bb[0])*0.72),bb[1]+int((bb[3]-bb[1])*0.26)],
          "method":"measured alpha bbox; joint estimates labelled, front joints exact in pieces-front/body-pivots.json"}
lib={"doctrine":"Draw every angle (354 key cells) AND use skew where necessary (in-betweens, cycles, extremes) — skew supplements drawn keys, never replaces them. Separate head/body/arm pivots per direction.",
 "expressions_generated":expr,"cape_cycle_generated":cape,"cape_source_pieces":cape_src,
 "hands":hands,"eyes_source":eyes_src,
 "gumball_depth_target":{"eyes_labels":37,"mouths_labels":133,
   "eyes_current_bank":len(bank.get("eyes",{})),"mouths_current_bank":len(bank.get("mouths",{})),
   "gap":"eyes/mouths banks to 37/133 via generated-drawn sheets per angle bucket (5 buckets)"},
 "eye_cycle":eye_cycle,"mouth_cycle":mouth_cycle,
 "body_cycles":{"idle":idle,"walk":walk,"fight":fight},
 "cape_cycle_frames":[c["file"] for c in cape],"pivots_level_16yaw":pivots}
json.dump(lib,open(f"{L}/libraries.json","w"),indent=1)
print("expr",len(expr),"cape",len(cape),"+src",len(cape_src),"hands",len(hands),"eyes_src",len(eyes_src),
      "bank eyes/mouths",len(bank.get("eyes",{})),len(bank.get("mouths",{})),"pivots",len(pivots))
# proof sheet expressions+cape+hands
items=[(e["id"],f"{B}/{e['file']}") for e in expr]+[(c["id"],f"{B}/{c['file']}") for c in cape]
cw,ch=230,330; s=Image.new("RGBA",(cw*5+10,ch*4+10),(18,18,24,255)); d=ImageDraw.Draw(s)
for i,(lab,f) in enumerate(items):
    im=Image.open(f).convert("RGBA"); im.thumbnail((210,290))
    x,y=10+(i%5)*cw,10+(i//5)*ch; s.alpha_composite(im,(x,y+20)); d.text((x,y+3),lab,fill=(255,255,0))
s.save(f"{B}/proof/libraries-sheet.png"); print("proof",s.size)
