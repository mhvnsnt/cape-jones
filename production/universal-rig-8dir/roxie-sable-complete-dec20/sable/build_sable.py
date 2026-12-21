#!/usr/bin/env python3
"""Sable spherical 40 cells. Catsuit variant (approved outfit swap Dec20 16:55)
for generated cells; pitch0/front = approved cold-open front exact unchanged.
Sheet1 5yaw x rows +60/+30/0/-30; sheet2 -60 row (sheet1 -60 row rejected:
yaw collapsed to front). Left yaws = baked vertical-axis mirrors."""
import os, json, hashlib, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
W=os.path.expanduser('~/workspace'); BASE=f'{W}/cape-roxie-sable-complete-dec20/sable'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; H=1000
YAW=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
PITCH=[60,30,0,-30,-60]
PAL={'outline':(0,200,255),'inner':(255,46,166),'shadow':(51,85,255),'highlight':(255,140,0),'medial':(0,200,90)}
for d in ['cells','gp','proof','refs']: os.makedirs(f'{BASE}/{d}',exist_ok=True)

def figures(path, rows, cols):
    """Segment figures by connected components on non-white; assign row/col by centroid bands."""
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(int)
    fg=a.min(2)<232
    fg=ndimage.binary_closing(fg,iterations=2)
    lab,k=ndimage.label(fg)
    comps=[]
    for i in range(1,k+1):
        ys,xs=np.where(lab==i)
        if len(ys)<3000: continue
        comps.append((ys.mean(),xs.mean(),ys.min(),ys.max(),xs.min(),xs.max()))
    print(path.split('/')[-1],'components',len(comps),'expected',rows*cols)
    assert len(comps)==rows*cols, comps
    comps.sort(key=lambda c:c[0])
    out={}
    for r in range(rows):
        row=sorted(comps[r*cols:(r+1)*cols],key=lambda c:c[1])
        for c,(cy,cx,y0,y1,x0,x1) in enumerate(row):
            pad=6
            crop=im.crop((max(0,x0-pad),max(0,y0-pad),min(im.width,x1+pad+1),min(im.height,y1+pad+1)))
            out[(r,c)]=crop
    return out

def key_white(im):
    im=im.convert('RGB'); a=np.asarray(im).astype(int); white=a.min(2)>232
    lab,k=ndimage.label(white)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border)); alpha=np.where(bg,0,255).astype(np.uint8)
    alpha=ndimage.binary_erosion(alpha>0,iterations=1).astype(np.uint8)*255
    lab2,k2=ndimage.label(alpha>0)
    if k2>1:
        sizes=ndimage.sum(alpha>0,lab2,range(1,k2+1))
        keep=np.isin(lab2,[i+1 for i,s in enumerate(sizes) if s>=0.02*sizes.max()])
        alpha=np.where(keep,alpha,0).astype(np.uint8)
    return Image.fromarray(np.dstack([np.asarray(im),alpha]),'RGBA')

def normalize(im):
    a=np.array(im); a[...,3]=np.where(a[...,3]>40,255,0); im=Image.fromarray(a,'RGBA')
    im=im.crop(im.split()[3].getbbox()); s=H/im.height
    im=im.resize((round(im.width*s),H),Image.LANCZOS)
    out=Image.new('RGBA',(im.width+16,H+16),(0,0,0,0)); out.alpha_composite(im,(8,8)); return out

sheet1=f'{BASE}/refs/media-generation-animation-production-model-she-0-e3566899-511a-44ae-b500-7f8ddb3cda55.webp'
sheet2=f'{BASE}/refs/media-generation-animation-production-model-she-0-beada108-bffa-46bc-9607-2eec4cf19935.webp'
figs=figures(sheet1,5,5); figs2=figures(sheet2,1,5)
cells={}  # (pitch,yaw)->(im,source)
for r,pd in enumerate([60,30,0,-30]):
    for c in range(5):
        cells[(pd,YAW[c])]=(normalize(key_white(figs[(r,c)])),
          f'generated catsuit sheet1 row pitch{pd:+d} col {YAW[c]}, identity-locked from approved front, eye-checked standalone')
for c in range(5):
    cells[(-60,YAW[c])]=(normalize(key_white(figs2[(0,c)])),
      f'generated catsuit sheet2 pitch-60 row col {YAW[c]} (sheet1 -60 row rejected, yaw collapsed), eye-checked standalone')
# catsuit level front kept as alt; approved cold-open front is the pitch0/front cell, exact file
cells[(0,'front')][0].save(f'{BASE}/refs/pitch+0_front-catsuit-alt.png')
approved=Image.open(f'{W}/cape-spherical-all-dec20/dancers/sable/cells/pitch+0_front.png').convert('RGBA')
cells[(0,'front')]=(normalize(approved),'APPROVED cold-open front exact content, similarity-scaled only to canonical height (cold-open outfit, thin straps+choker); catsuit level-front alt in refs/pitch+0_front-catsuit-alt.png')
for pd in PITCH:
    for src,dst in [('3q-front-right','3q-front-left'),('side-right','side-left'),('3q-back-right','3q-back-left')]:
        cells[(pd,dst)]=(cells[(pd,src)][0].transpose(Image.FLIP_LEFT_RIGHT),
          f'baked vertical-axis mirror of {src} pitch{pd:+d}, never runtime negative scale')

def gp(name,im):
    a=np.array(im); alpha=a[...,3]>16; lum=a[...,:3].astype(float).mean(2)
    inkfill=alpha&(lum<70); ink=inkfill&~ndimage.binary_erosion(inkfill,iterations=2)
    shadow=alpha&(lum>=70)&(lum<140); hi=alpha&(lum>205)
    edge=np.array(im.split()[3].filter(ImageFilter.FIND_EDGES))>40
    full=np.zeros(im.size[::-1]+(4,),np.uint8)
    full[shadow]=PAL['shadow']+(110,); full[hi]=PAL['highlight']+(110,); full[ink]=PAL['inner']+(255,)
    er=alpha.copy()
    for _ in range(60):
        nxt=ndimage.binary_erosion(er)
        if not nxt.any(): break
        er=nxt
    ys,xs=np.where(er); full[ys,xs]=PAL['medial']+(255,)
    full[edge]=PAL['outline']+(255,); full=Image.fromarray(full,'RGBA')
    for suf,ovs in [('full-linework',[full]),('combined',[full])]:
        bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
        for ov in ovs: bg.alpha_composite(ov)
        dd=ImageDraw.Draw(bg); dd.text((12,10),f'GP sable {name} {suf}',font=ImageFont.truetype(FONT,28),fill=(200,0,0))
        lx=12
        for kk,c in PAL.items():
            dd.rectangle([lx,im.height-34,lx+22,im.height-12],fill=c,outline=(0,0,0))
            dd.text((lx+26,im.height-32),kk,font=ImageFont.truetype(FONT,16),fill=(0,0,0)); lx+=30+11*len(kk)
        bg.convert('RGB').save(f'{BASE}/gp/gp-{name}-{suf}.jpg',quality=88)

records=[]
for pd in PITCH:
    for yi,yc in enumerate(YAW):
        im,src=cells[(pd,yc)]; name=f'pitch{pd:+d}_{yc}'
        im.save(f'{BASE}/cells/{name}.png'); gp(name,im)
        a=np.array(im); alpha=a[...,3]>16; ys,xs=np.where(alpha)
        lab,k=ndimage.label(~alpha)
        border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
        holes=sorted([int((lab==i).sum()) for i in range(1,k+1) if i not in border],reverse=True)[:8]
        ba=a[...,3]
        records.append({'cell':name,'yaw':yc,'yaw_index':yi,'pitch_deg':pd,'present':True,'source':src,
          'outfit':'cold-open approved exact' if (pd,yc)==(0,'front') else 'spy catsuit full-coverage (approved outfit swap Dec20 16:55)',
          'file':f'cells/{name}.png','gp':[f'gp/gp-{name}-{s}.jpg' for s in ['full-linework','combined']],
          'sha256':hashlib.sha256(open(f'{BASE}/cells/{name}.png','rb').read()).hexdigest()[:16],
          'size':list(im.size),'figure_height_px':int(ys.max()-ys.min()+1),
          'border_alpha_max':int(max(ba[0].max(),ba[-1].max(),ba[:,0].max(),ba[:,-1].max())),
          'enclosed_transparent_holes_px':holes})
gate={'character':'sable','status':'NOT APPROVED pending owner verdict',
 'identity':'tan skin, brown wavy shoulder hair, brown eyes, wider hips, shortest, pink platform heels',
 'outfit_note':'Generated cells wear approved full-coverage spy catsuit (white snow-leopard full bodysuit, outfit swap approved Dec20 16:55) because cold-open-outfit generation was blocked twice; pitch0/front cell is the APPROVED cold-open front exact content, similarity-scaled only to canonical height (thin straps+choker not edited); catsuit level-front alt saved refs/pitch+0_front-catsuit-alt.png. Outfit discontinuity at level-front cell is honest, not hidden.',
 'cells_total':40,'cells_present':40,'cells_missing':0,'count_explicit':'40/40 present, 0/40 missing',
 'per_pitch_present':{f'{pd:+d}':8 for pd in PITCH},'per_yaw_present':{y:5 for y in YAW},
 'border_alpha_all_zero':all(r['border_alpha_max']==0 for r in records),
 'gp_note':'GP color overlays per cell (outline/inner/shadow/highlight/medial); pose-landmark skeleton not run (rtmlib unavailable in this env), medial axis shown instead',
 'defects_eye_check':['sheet1 -60 row rejected (yaw collapsed to front, backs showed face) and replaced by sheet2 -60 row',
   '+60 side-right reads slightly 3q (face turned toward camera)','+30 3q-back-right close to full back',
   'catsuit legs end above ankle on -60 sheet (skin ankles above heels)','generated identity close but not identical face/hair to approved front; owner verdict needed'],
 'cells':records}
json.dump(gate,open(f'{BASE}/proof/gate.json','w'),indent=1)
# chart 8x5
CW,CH=300,470
sh=Image.new('RGB',(CW*8,CH*5),(24,18,44)); d=ImageDraw.Draw(sh)
for ri,pd in enumerate(PITCH):
    for yi,yc in enumerate(YAW):
        x,y=yi*CW,ri*CH; im=Image.open(f'{BASE}/cells/pitch{pd:+d}_{yc}.png').convert('RGBA')
        im.thumbnail((CW-16,CH-52)); sh.paste(im,(x+(CW-im.width)//2,y+4),im)
        d.text((x+8,y+CH-42),f'{pd:+d} {yc}',font=ImageFont.truetype(FONT,19),fill=(255,255,255))
sh.save(f'{BASE}/proof/sable-spherical-40cell-chart.jpg',quality=90)
# turntable frames: level yaw cycle, then front pitch sweep, then +30/-30 yaw cycles
seq=[(0,y) for y in YAW]+[(pd,'front') for pd in PITCH]+[(30,y) for y in YAW]+[(-30,y) for y in YAW]+[(60,y) for y in YAW]+[(-60,y) for y in YAW]
os.makedirs(f'{BASE}/proof/frames',exist_ok=True)
for i,(pd,yc) in enumerate(seq):
    fr=Image.new('RGB',(720,960),(24,18,44)); im=Image.open(f'{BASE}/cells/pitch{pd:+d}_{yc}.png').convert('RGBA')
    im.thumbnail((680,860)); fr.paste(im,((720-im.width)//2,940-im.height),im)
    dd=ImageDraw.Draw(fr); dd.text((20,16),f'Sable pitch{pd:+d} {yc}',font=ImageFont.truetype(FONT,30),fill=(255,255,255))
    fr.save(f'{BASE}/proof/frames/f{i:03d}.png')
subprocess.run(['ffmpeg','-y','-framerate','2','-i',f'{BASE}/proof/frames/f%03d.png',
  '-c:v','libx264','-pix_fmt','yuv420p','-r','24',f'{BASE}/proof/sable-turntable.mp4'],
  check=True,capture_output=True)
print('done 40/40 border0',gate['border_alpha_all_zero'])
