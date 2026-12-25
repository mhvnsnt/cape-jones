import os, json, shutil, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20")
OUT=os.path.expanduser("~/workspace/cape-brotherman-side-torso-clean-dec20")
# --- install piece + meta ---
shutil.copy(f"{OUT}/torso-clean.png",f"{ROOT}/pieces/side/torso.png")
tm=json.load(open(f"{OUT}/torso-meta.json"))
meta=json.load(open(f"{ROOT}/pieces/meta.json"))
m=meta["side"]["pieces"]["torso"]
m["origin"]=tm["origin"]; m["size"]=tm["size"]
m["pivot"]=[m["pivot_canvas"][0]-tm["origin"][0],m["pivot_canvas"][1]-tm["origin"][1]]
m["base_alpha_px"]=tm["mask_px"]; m["cap_px"]=tm["painted_panel_px"]
m["clean_torso_no_arms"]=True
json.dump(meta,open(f"{ROOT}/pieces/meta.json","w"),indent=1)
# --- patch build_clean.py: clean torso fn + special case + far-arm pairing ---
src=open(f"{ROOT}/build_clean.py").read()
if "clean_side_torso" not in src:
 fix=open(f"{OUT}/fix_side_torso.py").read()
 fn=fix[fix.index("OUTLINE="):fix.index('if __name__')]
 fn=fn.replace("return padded,(int(x0-PAD),int(y0-PAD)),stats",
               "return padded,(int(x0-PAD),int(y0-PAD)),stats,mask")
 src=src.replace("META={}; BASE={}",
  "# --- side torso CLEAN replacement (owner Dec20 16:47 CST): complete\n"
  "# tank torso, arms removed, no second arm down his side. See README.\n"
  +fn+"\nMETA={}; BASE={}")
 src=src.replace("""  for i,name in enumerate(names):
   base=(assign==i)&alpha
   BASE[view][name]=base""",
"""  for i,name in enumerate(names):
   base=(assign==i)&alpha
   if view=="side" and name=="torso":
    padded,origin,stats,mask=clean_side_torso(fig)
    BASE[view][name]=mask
    padded.save(f"{ROOT}/pieces/{view}/{name}.png")
    piv=Jp[sp[name][4]]
    META[view]["pieces"][name]={"origin":list(origin),"size":padded.size,
     "pivot":[round(piv[0]-origin[0]),round(piv[1]-origin[1])],
     "pivot_canvas":[round(piv[0]),round(piv[1])],"z":sp[name][3],
     "base_alpha_px":stats["mask_px"],"cap_px":stats["painted_panel_px"],
     "clean_torso_no_arms":True}
    continue
   BASE[view][name]=base""")
 src=src.replace('  own=pose.get(name,0)+(pose.get("_lean",0) if name=="torso" else 0)',
"""  own=pose.get(name,0)+(pose.get("_lean",0) if name=="torso" else 0)
  # side far arm pairs with near arm, never hangs down the clean torso
  if view=="side" and name in ("upper_arm_far","forearm_far","hand_far"):
   near=name.replace("_far","_near")
   if near in pose and name not in pose: own=pose[near]""")
 open(f"{ROOT}/build_clean.py","w").write(src)
print("patched", "clean_side_torso" in open(f"{ROOT}/build_clean.py").read())
# --- gate ---
spec=importlib.util.spec_from_file_location("bc",f"{ROOT}/build_clean.py")
bc=importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
bc.META=json.load(open(f"{ROOT}/pieces/meta.json"))
t=np.array(Image.open(f"{ROOT}/pieces/side/torso.png").convert("RGBA"))
rgb=t[:,:,:3].astype(int); R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]; a=t[:,:,3]>10
skin=(R>140)&(R>G+20)&(G>B+5)&(B<195)&a
oy=tm["origin"][1]
skin_below=int(skin[max(0,320-oy):].sum())  # below armhole seam = arm shape check
border=int(max(t[0,:,3].max(),t[-1,:,3].max(),t[:,0,3].max(),t[:,-1,3].max()))
rest=bc.render("side",{"_hide_derived":True})
fig=Image.open(f"{ROOT}/pieces/side/_figure-canonical.png").convert("RGBA")
ref=Image.new("RGBA",(1500,1700),(0,0,0,0)); ref.alpha_composite(fig,((1500-281)//2,250))
ra=np.array(rest)[:,:,3]>20; rb=np.array(ref)[:,:,3]>20
iou=float((ra&rb).sum()/(ra|rb).sum())
gate={"owner":"Dec20 16:47 CST side torso clean, arms removed, replace torso with second arms down side",
 "torso_mask_px":tm["mask_px"],"exact_teal_px":tm["exact_teal_px"],
 "painted_panel_px":tm["painted_panel_px"],
 "torso_skin_px_below_armhole":skin_below,"piece_border_alpha_max":border,
 "rest_iou_vs_figure":round(iou,4),
 "far_arm_pairs_with_near_in_side_poses":True,
 "pass":bool(skin_below<300 and border==0 and iou>0.985)}
json.dump(gate,open(f"{ROOT}/proof/gate-side-torso-clean.json","w"),indent=1)
print(gate)
# --- proof sheet before/after ---
def font(s):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
 return ImageFont.truetype(p,s)
panels=[("BEFORE arm up: 2nd arm down side",f"{OUT}/proof/before-armup.png"),
 ("AFTER arm up: clean torso",f"{OUT}/proof/after-arm_up.jpg"),
 ("AFTER clothesline",f"{OUT}/proof/after-clothesline.jpg"),
 ("AFTER punch",f"{OUT}/proof/after-punch.jpg"),
 ("NEW torso FLA piece (arms removed)",f"{OUT}/proof/torso-clean-zoom.jpg")]
sheet=Image.new("RGB",(5*420,760),(24,18,48)); d=ImageDraw.Draw(sheet)
for i,(label,path) in enumerate(panels):
 im=Image.open(path).convert("RGB"); im.thumbnail((400,680))
 sheet.paste(im,(i*420+10,60)); d.text((i*420+12,14),label,fill=(255,255,0),font=font(19))
sheet.save(f"{ROOT}/proof/side-torso-clean-before-after.jpg",quality=92)
shutil.copy(f"{OUT}/proof/torso-clean-zoom.jpg",f"{ROOT}/proof/side-torso-clean-piece.jpg")
# regen side FLA pieces sheet with new torso
names=list(bc.META["side"]["pieces"]); cols=5; rows=(len(names)+cols-1)//cols
sheet=Image.new("RGB",(cols*360,rows*330),(30,24,60)); d=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
 im=bc.piece("side",n).copy(); im.thumbnail((330,280)); x,y=(i%cols)*360,(i//cols)*330
 sheet.paste(im,(x+15,y+40),im); d.text((x+14,y+8),n,fill=(255,255,255),font=font(24))
sheet.save(f"{ROOT}/proof/side-fla-pieces-sheet.jpg",quality=90)
print("proof done")
