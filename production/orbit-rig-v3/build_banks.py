"""v4 expression banks from ACTUAL clean FLA pieces only. No hand-painted
pupils/mouths/brows. DEFAULT = all-white eyes, no pupils (owner law Dec 22);
pupil eye pieces swap in ONLY for expressions.
Sources (mhvnsnt/cape-jones): production/2d-parking-lot/v2/rig-parts/eyes_*
(eyes_white_default, eyes_pupil_center/audience, look/angry/closed/sideeye),
cape-jones-rig/pieces/Eye_White_L/R + Eyes_AngryStrip, eyes-normal-superhero-v4
strips, pack4 eye-strips + visemes, apply-donor mouths-clean + pieces/Mouth_*.
Overlays are full head-piece canvas 450x222, pieces scaled/registered only
(transform of actual piece pixels, no redraw). Mouth swap uses a tan patch
sampled from face to erase default mouth under the swapped piece (compositing,
mouth shape itself is the actual piece)."""
from PIL import Image
import numpy as np, json, os, glob
B=os.path.expanduser("~/workspace/cape-jones-rig"); OUT=f"{B}/assets/banks"
os.makedirs(OUT,exist_ok=True)
for f in glob.glob(f"{OUT}/*.png"): os.remove(f)  # remove hand-drawn v4 draft
W,H=450,222
nopup=Image.open(f"{B}/assets/expressions/nopupils/pieces-nopupils/front/head.png").convert("RGBA")
a=np.asarray(nopup).astype(int)
tan=tuple(int(np.median(a[(a[...,0]>200)&(a[...,1]>140)&(a[...,1]<210)&(a[...,2]<170),i])) for i in range(3))
bank={"law":"DEFAULT all-white eyes NO PUPILS; pupil pieces expression-only; actual FLA pieces only, no hand-painted pupils/mouths/brows",
"searched":["cape-jones-rig/pieces/ (Eye_White_L/R, Eyes_AngryStrip, Mouth_*, Hand_*)",
"production/2d-parking-lot/v2/rig-parts/ (eyes_white_default, eyes_pupil_center/audience, eyes_look_*, eyes_angry/closed/sideeye, mouth_*, cape_*, hand_*)",
"cape-jones-rig/eyes-normal-superhero-v4-20261031/ eye strips","cape-jones-rig/pack4-20261031/ eye-strips+visemes+cape-states",
"apply-donor-to-rigs-v2-20261220/mouths-clean/","production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/",
"repo-wide ls-tree: no .fla binaries in cape-jones; pieces above are the clean FLA-derived pieces"],
"eyes":{},"mouths":{},"brows":{}}
def place(piece_path,cx,cy,width):
    im=Image.open(piece_path).convert("RGBA"); im=im.crop(im.getchannel("A").getbbox())
    im=im.resize((width,int(im.height*width/im.width)),Image.LANCZOS)
    out=Image.new("RGBA",(W,H),(0,0,0,0)); out.alpha_composite(im,(int(cx-width/2),int(cy-im.height/2))); return out
def save(kind,name,img,src):
    img.save(f"{OUT}/{kind}-{name}.png"); bank[kind][name]={"file":f"assets/banks/{kind}-{name}.png","source_piece":src}
E=f"{B}/assets/fla-pieces/eyes"; M=f"{B}/assets/fla-pieces/mouths"; V=f"{B}/assets/fla-pieces/visemes"
EYE_C=(238,96)
for name,f in [("default-blank","eyes_white_default.png"),("pupils-center","eyes_pupil_center.png"),
("pupils-audience","eyes_pupil_audience.png"),("look-left","eyes_look_left.png"),
("look-down","eyes_look_down.png"),("look-up","eyes_look_up_c.png"),("angry","eyes_angry.png"),
("closed","eyes_closed.png"),("sideeye","eyes_sideeye_a.png"),("smug-sideeye","eyes_smug_sideeye.png")]:
    save("eyes",name,place(f"{E}/{f}",*EYE_C,98),f"production/2d-parking-lot/v2/rig-parts/{f}"+(" DEFAULT" if name=="default-blank" else " EXPRESSION ONLY" if "pupil" in name else ""))
# mouths over tan erase-patch
from PIL import ImageDraw
def mouth(name,path,width,src):
    out=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.rounded_rectangle([206,140,272,170],8,fill=tan+(255,))
    out.alpha_composite(place(path,239,155,width)); save("mouths",name,out,src)
mouth("stern-default",f"{M}/Mouth_Closed_Clean.png",62,"apply-donor-to-rigs-v2-20261220/mouths-clean/Mouth_Closed_Clean.png DEFAULT")
mouth("open",f"{M}/Mouth_Open_Clean.png",46,"mouths-clean/Mouth_Open_Clean.png")
mouth("shout",f"{M}/Mouth_Shout_Clean.png",52,"mouths-clean/Mouth_Shout_Clean.png")
mouth("smile",f"{M}/Mouth_Smile_Clean.png",66,"mouths-clean/Mouth_Smile_Clean.png")
mouth("teeth",f"{M}/Mouth_Teeth_Clean.png",64,"mouths-clean/Mouth_Teeth_Clean.png")
mouth("halfsmile",f"{M}/mouth_halfsmile.png",60,"production/2d-parking-lot/v2/rig-parts/mouth_halfsmile.png")
for v in ["ee","eh","ah","oh","oo","mbp","fv","l","sz","th","r","w","gk"]:
    f=glob.glob(f"{V}/viseme-*-{v}-*.png")
    if f: mouth(f"viseme-{v}",f[0],54,f"cape-jones-rig/pack4-20261031/visemes/{os.path.basename(f[0])}")
# brows: no separate brow pieces exist; angry brow is in eyes_angry/Face_Angry pieces
save("brows","neutral",Image.new("RGBA",(W,H),(0,0,0,0)),"DEFAULT none (source art)")
# no separate brow piece exists; angry brow lives in eyes_angry piece. Face_Angry is a whole-face strip, kept in fla-pieces/eyes, not used as brow overlay.
json.dump(bank,open(f"{OUT}/bank.json","w"),indent=1)
print({k:list(v) for k,v in bank.items() if isinstance(v,dict)})
