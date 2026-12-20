import os,sys,shutil,json,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.expanduser('~/workspace/cape-ep1-nearfoot-dec20')
SRC=os.path.expanduser('~/workspace/cape-pantera-round8/scene/duet-rig/sliced')
# fixed piece: existing grafted full-toe piece, padded bottom/right, anchor coords unchanged
g=Image.open(f'{SRC}/Leg_Back_GRAFTED.png').convert('RGBA')
fixed=Image.new('RGBA',(g.width+6,g.height+10),(0,0,0,0)); fixed.alpha_composite(g,(0,0))
os.makedirs(f'{ROOT}/piece',exist_ok=True)
fixed.save(f'{ROOT}/piece/Leg_Back_NEARFOOT_CLEAN.png')
# sliced copy with only Leg_Back replaced
SL=f'{ROOT}/sliced-fixed'
if os.path.exists(SL): shutil.rmtree(SL)
shutil.copytree(SRC,SL)
fixed.save(f'{SL}/Leg_Back.png')
# gate numbers on piece
def stats(im):
 a=np.array(im)[...,3]; ys,xs=np.nonzero(a>128)
 # longest straight vertical alpha edge run in toe zone (bottom 90 rows): maxx constant run
 maxx=[int(np.nonzero(a[y]>128)[0].max()) for y in range(a.shape[0]-90,a.shape[0]) if (a[y]>128).any()]
 run=best=1
 for i in range(1,len(maxx)):
  run=run+1 if maxx[i]==maxx[i-1] else 1; best=max(best,run)
 return dict(size=list(im.size),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],
  margins=[int(xs.min()),int(ys.min()),int(a.shape[1]-xs.max()-1),int(a.shape[0]-ys.max()-1)],
  border_alpha_max=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())),
  toe_straight_run_rows=int(best),toe_max_x=int(max(maxx)))
orig=Image.open(f'{SRC}/Leg_Back.png').convert('RGBA')
gate={'orig_cropped':stats(orig),'fixed_grafted_padded':stats(fixed)}
print(json.dumps(gate,indent=1))
# render before/after figure (GUARD) zoom feet
sys.path.insert(0,os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
import jones_common as jc
fig_before,_ax,_fy=jc.jones_fig_a(jc.GUARD)
jc.duet.SL=SL; jc.duet._cache.clear(); jc.duet._limbs.clear()
fig_after,_ax2,_fy2=jc.jones_fig_a(jc.GUARD)
# align by anchor/feet: paste both on dark canvas at same anchor
def canvas(fig,ax,fy):
 c=Image.new('RGBA',(520,560),(28,18,66,255)); c.alpha_composite(fig,(round(240-ax),round(540-fy))); return c
b=canvas(fig_before,_ax,_fy); a=canvas(fig_after,_ax2,_fy2)
sheet=Image.new('RGB',(1040,560),(10,8,24)); sheet.paste(b.convert('RGB'),(0,0)); sheet.paste(a.convert('RGB'),(520,0))
d=ImageDraw.Draw(sheet); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
d.text((16,12),'BEFORE near toe square-cut',font=f,fill=(255,220,220)); d.text((536,12),'AFTER clean alpha full toe',font=f,fill=(220,255,220))
sheet.save(f'{ROOT}/proof/before-after-nearfoot.jpg',quality=93)
# zoom feet crop
zb=b.crop((180,380,520,560)).resize((680,360)); za=a.crop((180,380,520,560)).resize((680,360))
zs=Image.new('RGB',(1360,360),(10,8,24)); zs.paste(zb.convert('RGB'),(0,0)); zs.paste(za.convert('RGB'),(680,0))
zs.save(f'{ROOT}/proof/zoom-nearfoot-before-after.jpg',quality=93)
# diff confined?
ba=np.array(b).astype(int); aa=np.array(a).astype(int); diff=np.abs(ba-aa).max(2)>12
ys,xs=np.nonzero(diff); gate['figure_diff_px']=int(diff.sum()); gate['figure_diff_bbox']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
json.dump(gate,open(f'{ROOT}/proof/gate.json','w'),indent=1); print(gate)
# rebuild Ep01 8s proof frames 0-191 via fight-v2 builder, patched rig, fresh cache
sys.path.insert(0,os.path.expanduser('~/workspace/cape-fight-v2-dec19/tekken2d/scripts'))
import build_fight_v2 as bf
bf.JCACHE=f'{ROOT}/cache_jones_fixed'; os.makedirs(bf.JCACHE,exist_ok=True)
frames=f'{ROOT}/frames'; os.makedirs(frames,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
for fr in range(192):
 img,info=bf.composite(fr)
 d=ImageDraw.Draw(img); txt="I don't even want to be here..."
 tw=d.textlength(txt,font=font); d.text(((1280-tw)/2,648),txt,font=font,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
 img.save(f'{frames}/f{fr:04d}.jpg',quality=94)
 if fr%48==0: print('frame',fr,flush=True)
out=f'{ROOT}/proof/ep01-arena-arrival-nearfoot-clean-proof.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',f'{frames}/f%04d.jpg','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
# contact sheet 8
sheet=Image.new('RGB',(1280,450),(12,8,24))
for j,fr in enumerate([0,30,60,90,120,150,180,191]):
 im=Image.open(f'{frames}/f{fr:04d}.jpg').resize((320,180)); sheet.paste(im,((j%4)*320,(j//4)*225))
sheet.save(f'{ROOT}/proof/contact-sheet.jpg',quality=92)
print('DONE',out,os.path.getsize(out))
