import os,json,math
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-dec19")
# --- split turnaround into saved views ---
ta=Image.open(f"{ROOT}/sheets/turnaround-all-angles.webp").convert("RGB")
views={"front":(0,597),"three-quarter":(597,1129),"side":(1129,1445),"back":(1445,2048)}
for n,(a,b) in views.items(): ta.crop((a,0,b,1152)).save(f"{ROOT}/sheets/turnaround-{n}.png")
# --- Grease Pencil overlay landmarks measured on concept (front view coords in full sheet) ---
# joints: head,neck,shoulders,elbows,wrists,waist,hips,knees,ankles,toes per view (approx measured)
LM={
 "front":dict(head=(298,110),neck=(298,205),sh_R=(118,285),sh_L=(478,285),el_R=(82,505),el_L=(518,505),wr_R=(68,610),wr_L=(532,610),waist=(298,545),hip_R=(215,600),hip_L=(382,600),knee_R=(198,815),knee_L=(402,815),ank_R=(180,1055),ank_L=(418,1055),toe_R=(98,1118),toe_L=(502,1118)),
 "three-quarter":dict(head=(850,110),neck=(848,205),sh_R=(700,285),sh_L=(985,300),el_R=(665,510),el_L=(1015,515),wr_R=(670,620),wr_L=(1005,625),waist=(850,545),hip_R=(790,600),hip_L=(925,600),knee_R=(765,815),knee_L=(920,815),ank_R=(745,1055),ank_L=(925,1055),toe_R=(700,1118),toe_L=(1010,1118)),
 "side":dict(head=(1285,110),neck=(1270,210),sh_R=(1215,295),el_R=(1205,530),wr_R=(1215,640),waist=(1270,545),hip_R=(1255,605),knee_R=(1265,820),ank_R=(1255,1055),toe_R=(1365,1118)),
 "back":dict(head=(1755,110),neck=(1755,215),sh_R=(1585,295),sh_L=(1925,295),el_R=(1545,520),el_L=(1965,520),wr_R=(1540,630),wr_L=(1970,630),waist=(1755,545),hip_R=(1665,605),hip_L=(1845,605),knee_R=(1660,820),knee_L=(1850,820),ank_R=(1650,1055),ank_L=(1860,1055),toe_R=(1585,1118),toe_L=(1925,1118)),
}
BONES=[("head","neck"),("neck","sh_R"),("neck","sh_L"),("sh_R","el_R"),("sh_L","el_L"),("el_R","wr_R"),("el_L","wr_L"),("neck","waist"),("waist","hip_R"),("waist","hip_L"),("hip_R","knee_R"),("hip_L","knee_L"),("knee_R","ank_R"),("knee_L","ank_L"),("ank_R","toe_R"),("ank_L","toe_L")]
ov=ta.convert("RGBA"); d=ImageDraw.Draw(ov,"RGBA")
for view,lm in LM.items():
 for a,b in BONES:
  if a in lm and b in lm: d.line([lm[a],lm[b]],fill=(255,0,180,230),width=6)
 for k,(x,y) in lm.items():
  d.ellipse([x-13,y-13,x+13,y+13],outline=(0,220,255,255),width=5)
  d.ellipse([x-3,y-3,x+3,y+3],fill=(255,220,0,255))
 # foot direction arrows (anatomy rule)
 for s in ("R","L"):
  if f"ank_{s}" in lm and f"toe_{s}" in lm:
   ax,ay=lm[f"ank_{s}"];tx,ty=lm[f"toe_{s}"]
   d.line([(ax,ay-28),(tx,ty-28)],fill=(0,255,120,255),width=7)
   d.polygon([(tx,ty-28),(tx-(18 if tx>ax else -18),ty-40),(tx-(18 if tx>ax else -18),ty-16)],fill=(0,255,120,255))
ov.convert("RGB").save(f"{ROOT}/grease-pencil/turnaround-grease-pencil-overlay.png")
json.dump({"landmarks":LM,"bones":BONES,"note":"Grease Pencil overlay strokes; pivots in rig data only, never drawn on FLA art"},open(f"{ROOT}/grease-pencil/landmarks.json","w"),indent=1)
print("overlay+views done")
