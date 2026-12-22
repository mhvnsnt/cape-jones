"""v6 drawn generated-art visemes (owner Dec22).
Previous sheet APPROVED ONLY as 'procedural viseme sheet' placeholder -> archived
assets/generated-drawn/procedural-viseme-sheet-PLACEHOLDER.png + bank label.
New: image-model DRAWN sheets (identity-locked head ref, mouth-only magenta),
sliced/keyed/decontaminated, measured placement centre(239,154)."""
from PIL import Image, ImageDraw
import numpy as np, json, os, shutil
B=os.path.expanduser("~/workspace/cape-jones-rig"); OUT=f"{B}/assets/banks"; GD=f"{B}/assets/generated-drawn"
W,H=450,222; MOUTH_C=(239,154)
VIS_SHEET=f"{GD}/media-generation-refined-production-animation-m-0-f27b9536-c510-427e-95c2-67593e46e3ea.webp"
EXPR_SHEET=f"{GD}/media-generation-production-animation-expressio-0-ab0b189f-d6f5-47c5-8b3e-762afc3276bb.webp"
# archive procedural placeholder
shutil.copy(f"{B}/proof/expression-bank.png",f"{GD}/procedural-viseme-sheet-PLACEHOLDER.png")
def key(cell):
    a=np.asarray(cell.convert("RGB")).astype(np.int16)
    magenta=(a[...,0]>170)&(a[...,1]<120)&(a[...,2]>140)
    fringe=(a[...,0]>140)&(a[...,2]>100)&(a[...,1]<150)
    alpha=np.where(magenta|fringe,0,255).astype(np.uint8)
    # decontaminate: kill magenta spill on remaining edge pixels
    rgb=a.copy()
    transp=alpha==0; adj=np.zeros_like(transp)
    adj[1:]|=transp[:-1]; adj[:-1]|=transp[1:]; adj[:,1:]|=transp[:,:-1]; adj[:,:-1]|=transp[:,1:]
    spill=adj&(rgb[...,0]>120)&(rgb[...,2]>90)&(rgb[...,1]<rgb[...,0]-40)
    alpha=np.where(spill,0,alpha)
    im=Image.fromarray(np.dstack([rgb.astype(np.uint8),alpha]),"RGBA")
    bb=im.getchannel("A").getbbox(); return im.crop(bb) if bb else im
def place(piece,width):
    p=piece.resize((width,max(1,round(piece.height*width/piece.width))),Image.LANCZOS)
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    out.alpha_composite(p,(MOUTH_C[0]-width//2,MOUTH_C[1]-p.height//2))
    return out
def slice_sheet(path,names):
    sheet=Image.open(path).convert("RGB"); SW,SH=sheet.size; out={}
    for i,name in enumerate(names):
        cx,cy=i%4,i//4
        cell=sheet.crop((cx*SW//4,cy*SH//4,(cx+1)*SW//4,(cy+1)*SH//4))
        out[name]=key(cell)
    return out
VIS=[("viseme-ee",56),("viseme-eh",54),("viseme-ah",46),("viseme-oh",32),
("viseme-oo",26),("viseme-mbp",52),("viseme-fv",50),("viseme-l",52),
("viseme-sz",54),("viseme-th",46),("viseme-r",44),("viseme-w",26),
("viseme-gk",46),("stern-drawn",52),("open-drawn",46),("shout-drawn",46)]
EXPR=[("stern-default",52),("halfsmile",50),("smile",56),("grin",58),
("teeth",54),("frown",50),("open",46),("shout",48),
("laugh",56),("worried",50),("snarl",52),("surprised",34),
("determined",52),("smirk",52),("yawn",44),("whisper",46)]
bank=json.load(open(f"{OUT}/bank.json")); placement=json.load(open(f"{OUT}/placement.json"))
bank["procedural_viseme_sheet"]={"status":"APPROVED ONLY AS PROCEDURAL PLACEHOLDER (owner Dec22)",
 "file":"assets/generated-drawn/procedural-viseme-sheet-PLACEHOLDER.png",
 "note":"superseded by generated-drawn visemes v6; do not use as final art"}
for sheet,names in [(VIS_SHEET,VIS),(EXPR_SHEET,EXPR)]:
    pieces=slice_sheet(sheet,[n for n,_ in names])
    for name,w in names:
        pieces[name].save(f"{GD}/{name}-generated-drawn.png")
        place(pieces[name],w).save(f"{OUT}/mouths-{name}.png")
        bank["mouths"][name]={"file":f"assets/banks/mouths-{name}.png",
         "provenance":"generated-drawn (image-model drawn sheet, identity-locked head ref, magenta-keyed, decontaminated, no black halo)",
         "source_piece":f"assets/generated-drawn/{name}-generated-drawn.png"}
        placement["pieces"][f"mouths-{name}"]={"centre":list(MOUTH_C),"width_px":w,
         "piece_px":list(pieces[name].size)}
bank["generation_pipeline_v6"]="identity-lock head ref + drawn sheet 4x4 magenta -> slice -> magenta key -> fringe decontaminate -> measured registration centre(239,154) -> zoom gate"
json.dump(bank,open(f"{OUT}/bank.json","w"),indent=1)
json.dump(placement,open(f"{OUT}/placement.json","w"),indent=1)
# proof: head composite, erase default mouth with tan sample, overlay drawn pieces
head=Image.open(f"{B}/assets/expressions/nopupils/pieces-nopupils/front/head.png").convert("RGBA")
tan=head.getpixel((239,140))[:3]
def blank_interp(im, head, box):
    """Blank feature by vertical interpolation of exact sampled pixels above/below
    per column. NO flat fills ever (owner law Dec22)."""
    x0,y0,x1,y1=box
    for x in range(x0,x1+1):
        top=head.getpixel((x,y0-2)); bot=head.getpixel((x,y1+2))
        for y in range(y0,y1+1):
            t=(y-y0)/(y1-y0)
            im.putpixel((x,y),tuple(round(top[i]*(1-t)+bot[i]*t) for i in range(3))+(255,))
    return im
def comp(name):
    im=blank_interp(head.copy(),head,(205,138,274,172))
    im.alpha_composite(Image.open(f"{OUT}/mouths-{name}.png"))
    return im.crop((150,55,330,222)).resize((360,334),Image.LANCZOS)
items=[("DEFAULT stern",comp("stern-default"))]+[(n,comp(n)) for n,_ in VIS[:13]]+[(n,comp(n)) for n,_ in EXPR[1:]]
cols=5; cw,ch=370,360; rows=(len(items)+cols-1)//cols
s=Image.new("RGBA",(cw*cols,ch*rows),(18,18,24,255)); d=ImageDraw.Draw(s)
for i,(lab,im) in enumerate(items):
    x,y=(i%cols)*cw,(i//cols)*ch; s.alpha_composite(im,(x+5,y+20)); d.text((x+8,y+5),lab,fill=(255,255,0))
s.save(f"{B}/proof/expression-bank-drawn-v6.png"); print("proof",s.size,len(items))
# zoom proof ah/oh/ee
z=Image.new("RGBA",(1080,500),(18,18,24,255)); d=ImageDraw.Draw(z)
for i,n in enumerate(["viseme-ah","viseme-oh","viseme-ee"]):
    im=comp(n).resize((360,334)); z.alpha_composite(im,(i*360,30)); d.text((i*360+8,8),n+" zoom",fill=(255,255,0))
z.save(f"{B}/proof/viseme-zoom-v6.png"); print("zoom done")
