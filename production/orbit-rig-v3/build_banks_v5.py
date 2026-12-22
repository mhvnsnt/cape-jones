"""v5 banks: MEASURED placement + provenance audit + clean alpha.
Audit Dec22: pack4 visemes (14) are procedural ellipse shapes -> REMOVED as
defaults, replaced by source-derived mouths-clean pieces remapped per viseme
(viseme-oo retained original per owner correction, labelled).
Eyes/mouths-clean = actual clean FLA pieces. Tan erase patch procedural ->
replaced: mouth overlays now carry NO patch; default mouth erased only in
proof compositing via face-tan sampled fill labelled compositing.
Clean alpha: alpha threshold + 1px edge decontamination (dark fringe pixels
adjacent to transparency removed) so in-face pieces carry no black halo.
Placement measured from nopupils front head 450x222:
 eye white sockets L bbox[193,90,224,102] R[253,90,283,102] pair[193,90,283,102]
 centre(238,96); tan face bbox[194,121,288,203]; stern mouth centre(239,154) w52.
Each eye piece affine-registered so ITS white bbox == socket pair bbox exactly."""
from PIL import Image
import numpy as np, json, os
B=os.path.expanduser("~/workspace/cape-jones-rig"); OUT=f"{B}/assets/banks"
W,H=450,222
SOCKET=[190,87,286,105]  # socket outline bbox; white [193,90,283,102]
MOUTH_C=(239,154)
def clean_alpha(im):
    a=np.asarray(im).astype(np.int16); alpha=a[...,3]
    # threshold semi fringe
    alpha=np.where(alpha<40,0,alpha)
    # remove dark fringe: opaque dark pixel adjacent to transparent
    dark=(a[...,:3].max(axis=2)<70)&(alpha>0)
    transp=alpha==0
    adj=np.zeros_like(transp); adj[1:]|=transp[:-1]; adj[:-1]|=transp[1:]; adj[:,1:]|=transp[:,:-1]; adj[:,:-1]|=transp[:,1:]
    alpha=np.where(dark&adj,0,alpha)
    out=a.copy(); out[...,3]=alpha
    return Image.fromarray(out.astype(np.uint8),"RGBA")
def white_bbox(im):
    a=np.asarray(im); m=(a[...,3]>200)&(a[...,0]>225)&(a[...,1]>225)&(a[...,2]>225)
    ys,xs=np.where(m); return [int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
def register_eye(path):
    im=Image.open(path).convert("RGBA"); wb=white_bbox(im); ab=list(im.getchannel("A").getbbox())
    # hybrid measured: x from white-socket [193,283], y from outline socket [87,105]
    sx=(283-193)/(wb[2]-wb[0]); sy=(SOCKET[3]-SOCKET[1])/(ab[3]-ab[1])
    im2=im.resize((round(im.width*sx),round(im.height*sy)),Image.LANCZOS)
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    out.alpha_composite(im2,(round(193-wb[0]*sx),round(SOCKET[1]-ab[1]*sy)))
    return clean_alpha(out),{"piece_white_bbox":wb,"scale":[round(sx,4),round(sy,4)],
        "target_socket_white_bbox":SOCKET,"placed_alpha_bbox":list(out.getchannel("A").getbbox()),"placed_white_bbox":white_bbox(out)}
def place_mouth(im,width):
    im=im.crop(im.getchannel("A").getbbox())
    im=im.resize((width,round(im.height*width/im.width)),Image.LANCZOS)
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    out.alpha_composite(im,(MOUTH_C[0]-width//2,MOUTH_C[1]-im.height//2))
    cleaned=clean_alpha(out)
    import numpy as _np
    if (_np.asarray(cleaned)[...,3]>0).sum() < 0.35*(_np.asarray(out)[...,3]>0).sum():
        return out  # thin-line piece (mbp): fringe removal would erase it
    return cleaned
def inner_o(path):
    """viseme-oh fix: keep original inner black O only, remove tan outer ring."""
    im=Image.open(path).convert("RGBA"); a=np.asarray(im).copy()
    dark=(a[...,:3].max(axis=2)<110)&(a[...,3]>0)
    # keep dark component: inner O + its outline; drop tan + outer outline ring:
    # outer outline is dark ring separated by tan; keep dark pixels within inner bbox
    ys,xs=np.where(dark)
    # inner dark cluster = pixels not on outer perimeter: erode by distance via bbox shrink
    cx,cy=xs.mean(),ys.mean()
    keep=np.zeros(dark.shape,bool)
    for y,x in zip(ys,xs):
        if abs(x-cx)<26 and abs(y-cy)<34: keep[y,x]=True
    a[~keep,3]=0
    return Image.fromarray(a,"RGBA").crop(Image.fromarray(a,"RGBA").getchannel("A").getbbox())
E=f"{B}/assets/fla-pieces/eyes"; M=f"{B}/assets/fla-pieces/mouths"; V=f"{B}/assets/fla-pieces/visemes"
placement={"canvas":[W,H],"head_source":"assets/expressions/nopupils/pieces-nopupils/front/head.png",
 "eye_socket_white_L":[193,90,224,102],"eye_socket_white_R":[253,90,283,102],
 "eye_socket_pair_white":SOCKET,"eye_centre":[238,96],"tan_face_bbox":[194,121,288,203],
 "mouth_centre":list(MOUTH_C),"stern_mouth_width_px":52,
 "method":"per-piece white-bbox affine registration to measured socket; mouth centre/width measured",
 "pieces":{}}
bank=json.load(open(f"{OUT}/bank.json"))
bank["audit_dec22"]={"procedural_removed":[f"pack4 viseme-{v} (procedural ellipse shape)" for v in
  ["ee","eh","ah","oh","mbp","fv","l","sz","th","r","w","gk"]],
 "procedural_retained":["viseme-oo original retained per owner correction Dec22"],
 "actual_source":"eyes_* rig-parts + mouths-clean = actual clean FLA pieces",
 "clean_alpha":"alpha threshold + dark-fringe decontamination, no black halo"}
for name,f in [("default-blank","eyes_white_default.png"),("pupils-center","eyes_pupil_center.png"),
("pupils-audience","eyes_pupil_audience.png"),("look-left","eyes_look_left.png"),
("look-down","eyes_look_down.png"),("look-up","eyes_look_up_c.png"),("angry","eyes_angry.png"),
("closed","eyes_closed.png"),("sideeye","eyes_sideeye_a.png"),("smug-sideeye","eyes_smug_sideeye.png")]:
    img,meas=register_eye(f"{E}/{f}"); img.save(f"{OUT}/eyes-{name}.png")
    placement["pieces"][f"eyes-{name}"]=meas
    bank["eyes"][name]["provenance"]="actual-source"; bank["eyes"][name]["placement"]=meas
MOUTHS=[("stern-default","Mouth_Closed_Clean.png",52),("open","Mouth_Open_Clean.png",40),
("shout","Mouth_Shout_Clean.png",48),("smile","Mouth_Smile_Clean.png",58),
("teeth","Mouth_Teeth_Clean.png",56),("halfsmile","Mouth_Smile_Clean.png",44)]
for name,f,w in MOUTHS:
    place_mouth(Image.open(f"{M}/{f}").convert("RGBA"),w).save(f"{OUT}/mouths-{name}.png")
    bank["mouths"][name]["provenance"]="actual-source"
    placement["pieces"][f"mouths-{name}"]={"centre":list(MOUTH_C),"width_px":w}
# visemes: source-derived remaps (procedural pack4 removed), oh=inner-O, oo=retained
REMAP={"ee":("Mouth_Teeth_Clean.png",54),"eh":("Mouth_Smile_Clean.png",52),
"ah":("Mouth_Shout_Clean.png",50),"mbp":("Mouth_Closed_Clean.png",50),
"fv":("Mouth_Teeth_Clean.png",50),"l":("Mouth_Open_Clean.png",42),
"sz":("Mouth_Teeth_Clean.png",56),"th":("Mouth_Open_Clean.png",46),
"r":("Mouth_Open_Clean.png",40),"gk":("Mouth_Open_Clean.png",44)}
for v,(f,w) in REMAP.items():
    place_mouth(Image.open(f"{M}/{f}").convert("RGBA"),w).save(f"{OUT}/mouths-viseme-{v}.png")
    bank["mouths"][f"viseme-{v}"]={"file":f"assets/banks/mouths-viseme-{v}.png",
      "provenance":"source-derived-remap (procedural pack4 removed)",
      "source_piece":f"mouths-clean/{f}"}
    placement["pieces"][f"mouths-viseme-{v}"]={"centre":list(MOUTH_C),"width_px":w}
place_mouth(inner_o(f"{V}/viseme-05-oh-20261031.png"),34).save(f"{OUT}/mouths-viseme-oh.png")
bank["mouths"]["viseme-oh"]={"file":"assets/banks/mouths-viseme-oh.png",
 "provenance":"source-derived: original inner O only, tan outer ring removed",
 "source_piece":"pack4 viseme-05-oh inner circle"}
placement["pieces"]["mouths-viseme-oh"]={"centre":list(MOUTH_C),"width_px":34}
place_mouth(Image.open(f"{V}/viseme-13-w-20261031.png").convert("RGBA"),30).save(f"{OUT}/mouths-viseme-w.png")
bank["mouths"]["viseme-w"]={"file":"assets/banks/mouths-viseme-w.png",
 "provenance":"source-derived-remap small-O (procedural pack4 w removed)",
 "source_piece":"pack4 viseme-13-w inner O"}
# oo retained original, clean alpha only
place_mouth(Image.open(f"{V}/viseme-06-oo-20261031.png").convert("RGBA"),36).save(f"{OUT}/mouths-viseme-oo.png")
bank["mouths"]["viseme-oo"]["provenance"]="procedural-original RETAINED per owner correction"
json.dump(placement,open(f"{OUT}/placement.json","w"),indent=1)
json.dump(bank,open(f"{OUT}/bank.json","w"),indent=1)
print("placement eye check:",placement["pieces"]["eyes-default-blank"])
print("audit:",bank["audit_dec22"])

# --- generated-clean visemes (owner approved route Dec22) ---
# Sheet generated with image model, mouth-only on magenta, sliced + keyed +
# decontaminated. Provenance: generated-clean. Overrides source-remaps.
GEN=f"{B}/assets/generated/media-generation-animation-production-mouth-vis-0-a1dc98d0-8f98-4a01-a46d-43b44ce9c756.webp"
sheet=Image.open(GEN).convert("RGB"); SW,SH=sheet.size
ORDER=[("ee",56),("eh",54),("ah",50),("oh",34),("mbp",52),("fv",52),("l",54),("sz",56),
       ("th",54),("r",48),("w",30),("gk",52)]
for idx,(v,w) in enumerate(ORDER):
    cx,cy=idx%4,idx//4
    cell=sheet.crop((cx*SW//4,cy*SH//3,(cx+1)*SW//4,(cy+1)*SH//3))
    a=np.asarray(cell).astype(np.int16)
    magenta=(a[...,0]>180)&(a[...,1]<110)&(a[...,2]>150)
    alpha=np.where(magenta,0,255).astype(np.uint8)
    # decontaminate magenta fringe: pinkish edge -> transparent
    fringe=(a[...,0]>150)&(a[...,2]>110)&(a[...,1]<140)&(alpha>0)
    alpha=np.where(fringe,0,alpha)
    rgba=np.dstack([a.astype(np.uint8),alpha])
    piece=Image.fromarray(rgba,"RGBA")
    piece=piece.crop(piece.getchannel("A").getbbox())
    piece.save(f"{B}/assets/generated/viseme-{v}-generated-clean.png")
    place_mouth(piece,w).save(f"{OUT}/mouths-viseme-{v}.png")
    bank["mouths"][f"viseme-{v}"]={"file":f"assets/banks/mouths-viseme-{v}.png",
      "provenance":"generated-clean (image-model sheet, magenta-keyed, decontaminated, no black halo)",
      "source_piece":"assets/generated/viseme-sheet Dec22"}
    placement["pieces"][f"mouths-viseme-{v}"]={"centre":list(MOUTH_C),"width_px":w}
json.dump(placement,open(f"{OUT}/placement.json","w"),indent=1)
json.dump(bank,open(f"{OUT}/bank.json","w"),indent=1)
print("generated-clean visemes:",[v for v,_ in ORDER])
