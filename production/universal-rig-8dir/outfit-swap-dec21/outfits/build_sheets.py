#!/usr/bin/env python3
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont
W=os.path.expanduser("~/workspace/"); OUT=W+"cape-outfit-swap-dec21/outfits/"
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT,s)
def bg(w,h):
 im=Image.new('RGB',(w,h),(42,18,64)); d=ImageDraw.Draw(im)
 for y in range(h): d.line([(0,y),(w,y)],fill=(64-int(30*y/h),24-int(12*y/h),84-int(32*y/h)))
 return im
def panel(sheet,img,x,y,cw,ch,label,sub='',fs=21):
 spr=img.convert('RGBA'); spr.thumbnail((cw-16,ch-64),Image.LANCZOS)
 sheet.paste(spr,(x+(cw-spr.width)//2,y+4),spr); d=ImageDraw.Draw(sheet)
 d.text((x+cw//2,y+ch-38),label,font=font(fs),fill=(255,255,255),anchor='mm')
 if sub: d.text((x+cw//2,y+ch-14),sub,font=font(15),fill=(255,210,120),anchor='mm')
CUTS=['cold-open','spy-catsuit','detective-trench','disco-dress','evening-gown','varsity-cheer']
SUB={('sable','spy-catsuit'):'DEFECT strip only',('sable','detective-trench'):'DEFECT skirt only',('sable','disco-dress'):'DEFECT skirt only',('sable','evening-gown'):'DEFECT column overlay',('sable','varsity-cheer'):'DEFECT skirt only',('roxie','evening-gown'):'square chest panel',('roxie','spy-catsuit'):'sleeveless+thigh-high',('roxie','cold-open'):'DEFAULT ref 1/40',('sable','cold-open'):'DEFAULT ref 1/40',('velvet','cold-open'):'DEFAULT 40/40'}
# 1. outfit rig sheets from re-rendered held pieces
os.makedirs(OUT+'sheets/renders',exist_ok=True)
sys.path.insert(0,W+'cape-dancers-outfit-rigs-dec20')
import proof_build as pb
from multiprocessing import Pool
jobs=[('contact',g,c,f"{OUT}sheets/renders/{g}-{c}.png") for g in ('roxie','sable','velvet') for c in CUTS]
with Pool(4) as p: print(p.map(pb.job_render,jobs))
for girl in ('roxie','sable','velvet'):
 cw,ch=340,620; sheet=bg(cw*6,ch+70); d=ImageDraw.Draw(sheet)
 d.text((20,18),f"{girl.upper()} other-outfit rig cuts (held pieces, front rig pose only) - NOT APPROVED pending verdict",font=font(26),fill=(255,255,255))
 for i,c in enumerate(CUTS):
  panel(sheet,Image.open(f"{OUT}sheets/renders/{girl}-{c}.png"),i*cw,70,cw,ch,f"{girl} {c}",SUB.get((girl,c),'front pose only'))
 sheet.save(f"{OUT}sheets/{girl}-other-outfits-sheet.jpg",quality=90); print(girl,sheet.size)
# 2. catsuit 40-cell sheets from held cells
YAW=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
for girl in ('roxie','sable'):
 cw,ch=250,430; sheet=bg(cw*8,ch*5+70); d=ImageDraw.Draw(sheet)
 d.text((20,18),f"{girl.upper()} spy-catsuit 40-cell SWAP ONLY never default - NOT APPROVED pack"+(" - level-front = cold-open DEFAULT" if girl=='sable' else ''),font=font(26),fill=(255,255,255))
 for r,pitch in enumerate(['+60','+30','+0','-30','-60']):
  for c,yaw in enumerate(YAW):
   f=f"{W}cape-roxie-sable-complete-dec20/{girl}/cells/pitch{pitch}_{yaw}.png"
   sub='DEFAULT cold-open' if (girl=='sable' and pitch=='+0' and yaw=='front') else ''
   panel(sheet,Image.open(f),c*cw,70+r*ch,cw,ch,f"pitch{pitch} {yaw}",sub,fs=16)
 sheet.save(f"{OUT}sheets/{girl}-spy-catsuit-40cell-sheet.jpg",quality=88); print(girl,'40',sheet.size)
# 3. Tip Jar recolor sheet from held renders
names=['cold-open','spy-catsuit','spy-point','detective-trench','detective-point','disco-dress','disco-dance1']
for girl in ('roxie','sable','velvet'):
 cw,ch=300,560; sheet=bg(cw*len(names),ch+70); d=ImageDraw.Draw(sheet)
 d.text((20,18),f"{girl.upper()} Tip Jar outfits-system recolors (same silhouette, superseded) - NOT APPROVED",font=font(26),fill=(255,255,255))
 for i,n in enumerate(names):
  panel(sheet,Image.open(f"{W}cape-dancers-outfits-dec20/proof/renders/{girl}-{n}.png"),i*cw,70,cw,ch,f"{girl} {n}",'held render')
 sheet.save(f"{OUT}sheets/{girl}-tipjar-recolor-sheet.jpg",quality=90); print(girl,'tipjar')
# 4. proof: roxie+sable cuts + catsuit level rows
cw,ch=320,580; sheet=bg(cw*6,ch*2+560); d=ImageDraw.Draw(sheet)
d.text((20,16),"ROXIE + SABLE other outfits from held material - NOT APPROVED, defects labeled, catsuit swap-only",font=font(28),fill=(255,255,255))
for r,girl in enumerate(('roxie','sable')):
 for i,c in enumerate(CUTS):
  panel(sheet,Image.open(f"{OUT}sheets/renders/{girl}-{c}.png"),i*cw,60+r*ch,cw,ch,f"{girl} {c}",SUB.get((girl,c),'front pose only'))
y=60+2*ch+10
d.text((20,y),"Spy-catsuit 40-cell level row (swap only): Roxie top row / Sable bottom row (Sable front = cold-open default)",font=font(24),fill=(255,210,120))
for r,girl in enumerate(('roxie','sable')):
 for c,yaw in enumerate(YAW):
  f=f"{W}cape-roxie-sable-complete-dec20/{girl}/cells/pitch+0_{yaw}.png"
  spr=Image.open(f).convert('RGBA'); spr.thumbnail((220,190),Image.LANCZOS)
  x=c*240+10; sheet.paste(spr,(x,y+40+r*210),spr)
  d.text((x+110,y+40+r*210+196),f"{girl} {yaw}",font=font(15),fill=(255,255,255),anchor='mm')
sheet.save(OUT+'proof/outfit-swap-proof.jpg',quality=90); print('proof',sheet.size)
