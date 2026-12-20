import build_clean as bc, json, subprocess, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=bc.ROOT; bc.META=json.load(open(f"{ROOT}/pieces/meta.json"))
poses=[("BEFORE arm up: pants hole",None),("AFTER arm up: clean pants",{"upper_arm_near":160,"forearm_near":0}),
 ("AFTER clothesline",bc.POSES['side_clothesline']),("AFTER punch",bc.POSES['side_punch']),("AFTER big boot",bc.POSES['side_big_boot'])]
sheet=Image.new('RGB',(2000,980),(18,14,40));d=ImageDraw.Draw(sheet)
old=Image.open(f'{ROOT}/proof/side-torso-clean-before-after.jpg');before=old.crop((395,55,790,760));before.thumbnail((380,860));sheet.paste(before,(10,60))
for i,(n,p) in enumerate(poses):
 d.text((i*400+12,14),n,fill=(255,255,0),font=bc.font(25))
 if p is None:continue
 im=bc.render('side',p);bg=Image.new('RGBA',im.size,(245,245,245,255));bg.alpha_composite(im);bg.thumbnail((380,860));sheet.paste(bg.convert('RGB'),(i*400+10,60))
sheet.save(f'{ROOT}/proof/side-lower-clean-before-after.jpg',quality=92)
names=['pelvis','thigh_near','forearm_near','hand_near']
sheet=Image.new('RGB',(1600,760),(30,24,60));d=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
 im=Image.open(f'{ROOT}/pieces/side/{n}.png').convert('RGBA');im.thumbnail((370,660));sheet.paste(im,(i*400+15,60),im);d.text((i*400+14,14),n+" CLEAN FLA",fill=(255,255,255),font=bc.font(27))
sheet.save(f'{ROOT}/proof/side-lower-clean-pieces.jpg',quality=92)
sheet=Image.new('RGB',(1600,900),(245,245,245));d=ImageDraw.Draw(sheet)
for i,(n,p) in enumerate([("arm up zoom lower",poses[1][1]),("clothesline zoom lower",poses[2][1])]):
 im=bc.render('side',p);crop=im.crop((430,650,1070,1450));bg=Image.new('RGBA',crop.size,(245,245,245,255));bg.alpha_composite(crop);bg=bg.resize((760,830));sheet.paste(bg.convert('RGB'),(i*800+20,55));d.text((i*800+20,14),n,fill=(0,0,0),font=bc.font(30))
sheet.save(f'{ROOT}/proof/side-lower-clean-zoom.jpg',quality=92)
# gate on piece art itself
def mat(a):
 rgb=a[:,:,:3].astype(int);R,G,B=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2];alpha=a[:,:,3]>20
 skin=(R>140)&(R>G+20)&(G>B+5)&(B<195)&alpha&~((np.abs(R-150)<10)&(np.abs(G-118)<10)&(np.abs(B-70)<10))  # gold belt trim excluded
 pants=(((B>115)&(R>75)&(G<175))|((B>R+35)&(G>R+10)&(B>110)))&alpha&~skin&((np.maximum(np.maximum(R,G),B)-np.minimum(np.minimum(R,G),B))>42)
 return skin,pants,alpha
gate={"owner":"Dec20 16:58 CST side lower body pants missing spots arm move clean FLA alpha pants arms no square crop Gumball standard","pieces":{},"poses":{}}
for n in names+['thigh_far','forearm_far','hand_far']:
 a=np.array(Image.open(f'{ROOT}/pieces/side/{n}.png').convert('RGBA'));skin,pants,alpha=mat(a)
 holes=int((ndimage.binary_fill_holes(alpha)&~alpha).sum())
 gate["pieces"][n]={"alpha_px":int(alpha.sum()),"holes_px":holes,
  "border_alpha_max":int(max(a[0,:,3].max(),a[-1,:,3].max(),a[:,0,3].max(),a[:,-1,3].max())),
  "skin_px":int(skin.sum()),"pants_px":int(pants.sum())}
for n,p in [("rest",{}),("arm_up",poses[1][1]),("clothesline",poses[2][1]),("punch",poses[3][1]),("big_boot",poses[4][1])]:
 im=bc.render('side',p);a=np.array(im)[:,:,3]
 gate["poses"][n]={"border_alpha_max":int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))}
gate["pass"]=all(v["holes_px"]==0 and v["border_alpha_max"]==0 for v in gate["pieces"].values()) and \
 gate["pieces"]["pelvis"]["skin_px"]<=80 and gate["pieces"]["thigh_near"]["skin_px"]<=80 and \
 gate["pieces"]["forearm_near"]["pants_px"]<=80 and gate["pieces"]["hand_near"]["pants_px"]<=80 and \
 all(v["border_alpha_max"]==0 for v in gate["poses"].values())
json.dump(gate,open(f'{ROOT}/proof/gate-side-lower-clean.json','w'),indent=1);print(json.dumps(gate,indent=1))
# video: rest -> arm up -> clothesline -> punch -> big boot, side only, big in frame
seq=[("rest",{}),("arm up: clean pants, no hole",poses[1][1]),("clothesline",poses[2][1]),("punch",poses[3][1]),("big boot",poses[4][1]),("arm up: clean pants, no hole",poses[1][1])]
frames=f"{ROOT}/frames-lower";os.makedirs(frames,exist_ok=True);idx=0
for si in range(len(seq)-1):
 for i in range(12):
  t=i/11;e=t*t*(3-2*t);pose=bc.lerp(seq[si][1],seq[si+1][1],e)
  canvas=Image.new('RGBA',(1280,720),(36,18,72,255));d=ImageDraw.Draw(canvas,'RGBA')
  d.rectangle([70,540,1210,680],fill=(30,20,70,200),outline=(255,210,80,255),width=4)
  for y,c in [(270,(255,70,90,255)),(330,(255,255,255,255)),(390,(80,160,255,255))]:d.line([70,y,1210,y],fill=c,width=6)
  bm=bc.render('side',pose);bm.thumbnail((560,660));canvas.alpha_composite(bm,(360,20))
  d=ImageDraw.Draw(canvas);d.rectangle([0,660,1280,720],fill=(0,0,0))
  d.text((26,676),seq[si+1][0]+"  |  BROTHERMAN side clean pelvis/pants/thigh/forearm/hand FLA",fill=(255,255,255),font=bc.font(27))
  canvas.convert('RGB').save(f"{frames}/f{idx:04d}.jpg",quality=90);idx+=1
subprocess.run(["ffmpeg","-y","-framerate","6","-i",frames+"/f%04d.jpg","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",
 f"{ROOT}/renders/brotherman-side-lower-clean-proof.mp4"],check=True,capture_output=True)
print("video frames",idx)
