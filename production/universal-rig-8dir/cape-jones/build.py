#!/usr/bin/env python3
import os, json, hashlib, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
LANE=os.path.expanduser('~/workspace/cape-universal-8dir-cast-dec20')
GEN=os.path.join(LANE,'generated')
SRC={
 '3q-front-left':'media-generation-exact-same-cartoon-superhero-c-0-56a7823d-e060-4f7d-8165-e3c036eee076.webp',
 'back':'media-generation-exact-same-cartoon-superhero-c-0-609616ec-239b-4f9e-ae14-a8128bb3ce88.webp',
 'side-right':'media-generation-exact-same-cartoon-superhero-c-0-80259fcf-c5e4-4d58-b438-0d8c6b43faa6.webp',
 '3q-back-right':'media-generation-exact-same-cartoon-superhero-c-0-8720ddb6-a625-48c0-b031-18de656af538.webp',
}
TARGET_H=1057  # approved front bbox height px
def key_magenta(path):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(np.int16)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    # magenta-ness: min(r,b)-g
    m=np.minimum(r,b)-g
    alpha=np.clip((90-m)/70.0,0,1)  # m>=90 bg, m<=20 fg
    alpha=(alpha*255).astype(np.uint8)
    # despill: where magenta fringe, pull r,b toward g
    out=np.asarray(im).copy().astype(np.int16)
    spill=np.where(alpha<250,np.clip(m-10,0,None),0)  # fringe only: never darken purple cowl
    out[:,:,0]-=spill; out[:,:,2]-=spill
    out=np.clip(out,0,255).astype(np.uint8)
    rgba=np.dstack([out,alpha])
    return Image.fromarray(rgba,'RGBA')
def clean_back_belt(im):
    """Generated back sheet drew white belt plate ON black cape. Fill that
    measured bright rectangle region (center, waist band) with cape black,
    keep center seam. Returns (im, px_filled)."""
    a=np.array(im); h,w=a.shape[:2]
    # waist band search: bright px in central column region
    band=a[int(h*0.40):int(h*0.52), int(w*0.30):int(w*0.70)]
    bright=(band[:,:,:3].mean(axis=2)>180)&(band[:,:,3]>200)
    ys,xs=np.nonzero(bright)
    if len(ys)==0: return im,0
    y0,y1=ys.min()+int(h*0.40),ys.max()+int(h*0.40)
    x0,x1=xs.min()+int(w*0.30),xs.max()+int(w*0.30)
    print('back belt plate bbox',x0,y0,x1,y1)
    y0-=6;y1+=6;x0-=6;x1+=6
    a[y0:y1+1,x0:x1+1,:3]=[22,20,26]
    cx=(x0+x1)//2; a[y0:y1+1,cx-1:cx+2,:3]=[14,13,18]  # cape center seam
    return Image.fromarray(a,'RGBA'), int((y1-y0+1)*(x1-x0+1))
def normalize(im):
    bb=im.split()[3].getbbox(); im=im.crop(bb)
    s=TARGET_H/im.height
    im=im.resize((round(im.width*s),TARGET_H),Image.LANCZOS)
    # re-assert border alpha 0 with 8px transparent pad (no square crop: pad follows figure bbox)
    out=Image.new('RGBA',(im.width+16,im.height+16),(0,0,0,0)); out.alpha_composite(im,(8,8))
    return out
os.makedirs(f'{LANE}/directions',exist_ok=True)
dirs={}
# front from approved rig assembly
front=Image.open(f'{LANE}/proof/jones-front-base.png').convert('RGBA')
dirs['front']=normalize(front)
filled=0
for name,fn in SRC.items():
    im=key_magenta(os.path.join(GEN,fn))
    if name=='back': im,filled=clean_back_belt(im)
    dirs[name]=normalize(im)
# baked mirrors (never runtime negative scale)
dirs['3q-front-right']=dirs['3q-front-left'].transpose(Image.FLIP_LEFT_RIGHT)
dirs['side-left']=dirs['side-right'].transpose(Image.FLIP_LEFT_RIGHT)
dirs['3q-back-left']=dirs['3q-back-right'].transpose(Image.FLIP_LEFT_RIGHT)
ORDER=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
gate={}
for name in ORDER:
    im=dirs[name]; im.save(f'{LANE}/directions/cape-jones-{name}.png')
    a=np.array(im)[:,:,3]
    border=max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())
    gate[name]={'size':list(im.size),'border_alpha_max':int(border),
      'opaque_px':int((a>128).sum()),
      'sha256':hashlib.sha256(open(f'{LANE}/directions/cape-jones-{name}.png','rb').read()).hexdigest()[:16],
      'source':('approved front rig assembly (duet sliced pieces)' if name=='front' else
                'baked mirror of '+{'3q-front-right':'3q-front-left','side-left':'side-right','3q-back-left':'3q-back-right'}[name] if name in ('3q-front-right','side-left','3q-back-left') else
                'generated FLA sheet from approved front reference, magenta-key clean alpha')}
gate['back_belt_plate_cleanup_px']=filled
# contact sheet
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CW,CH=420,640
sheet=Image.new('RGB',(CW*4,CH*2),(24,18,44)); d=ImageDraw.Draw(sheet); f=ImageFont.truetype(FONT,24)
for i,name in enumerate(ORDER):
    im=dirs[name].copy(); im.thumbnail((CW-30,CH-70))
    x,y=(i%4)*CW,(i//4)*CH
    sheet.paste(im,(x+(CW-im.width)//2,y+8),im)
    d.text((x+14,y+CH-42),f'{i+1}. {name}',font=f,fill=(255,255,255))
sheet.save(f'{LANE}/proof/cape-jones-8dir-contact-sheet.jpg',quality=92)
# GP overlays: skeleton (measured proportions) + full linework (alpha contour), separate+combined, all 8
os.makedirs(f'{LANE}/grease-pencil',exist_ok=True)
for name in ORDER:
    im=dirs[name]; w,h=im.size; cx=w//2
    # landmark fractions of height (head top=pad, feet=pad+TARGET_H)
    def P(fx,fy): return (cx+fx*h*0.28, 8+fy*TARGET_H)
    side='side' in name; sgn=1 if name.endswith('right') else -1
    if side:
        pts={'head':P(0.10*sgn,0.07),'neck':P(0.02*sgn,0.16),'shoulder':P(0,0.20),'elbow':P(-0.02*sgn,0.38),
             'wrist':P(0.02*sgn,0.55),'hip':P(-0.02*sgn,0.50),'knee':P(0.05*sgn,0.72),'ankle':P(0.02*sgn,0.95)}
    else:
        pts={'head':P(0,0.07),'neck':P(0,0.16),'shL':P(-0.62,0.20),'shR':P(0.62,0.20),
             'elL':P(-0.72,0.38),'elR':P(0.72,0.38),'wrL':P(-0.68,0.55),'wrR':P(0.68,0.55),
             'hipL':P(-0.34,0.50),'hipR':P(0.34,0.50),'knL':P(-0.38,0.72),'knR':P(0.38,0.72),
             'anL':P(-0.40,0.95),'anR':P(0.40,0.95),'pelvis':P(0,0.50)}
    bones=[('head','neck'),('neck','pelvis')] if not side else [('head','neck'),('neck','hip')]
    if side: bones+=[('neck','shoulder'),('shoulder','elbow'),('elbow','wrist'),('hip','knee'),('knee','ankle')]
    else:
        bones+=[('neck','shL'),('neck','shR'),('shL','elL'),('elL','wrL'),('shR','elR'),('elR','wrR'),
                ('pelvis','hipL'),('pelvis','hipR'),('hipL','knL'),('knL','anL'),('hipR','knR'),('knR','anR')]
    skel=Image.new('RGBA',(w,h),(0,0,0,0)); ds=ImageDraw.Draw(skel)
    for a1,b1 in bones: ds.line([pts[a1],pts[b1]],fill=(255,60,60,255),width=7)
    for p in pts.values(): ds.ellipse([p[0]-11,p[1]-11,p[0]+11,p[1]+11],fill=(255,220,0,255),outline=(0,0,0,255),width=3)
    alpha=im.split()[3]
    edge=alpha.filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>40 else 0)
    line=Image.new('RGBA',(w,h),(0,0,0,0)); line.paste((40,200,255,255),(0,0),edge)
    for suffix,ov in [('skeleton',skel),('full-linework',line)]:
        bg=Image.new('RGBA',(w,h),(255,255,255,255)); bg.alpha_composite(im); bg.alpha_composite(ov)
        bg.convert('RGB').save(f'{LANE}/grease-pencil/gp-{name}-{suffix}.jpg',quality=90)
    bg=Image.new('RGBA',(w,h),(255,255,255,255)); bg.alpha_composite(im); bg.alpha_composite(line); bg.alpha_composite(skel)
    bg.convert('RGB').save(f'{LANE}/grease-pencil/gp-{name}-combined.jpg',quality=90)
    gate[name]['landmarks']={k:[round(v[0]),round(v[1])] for k,v in pts.items()}
# turntable video: hold each direction, crossfade 6f between (turntable proof only, not animation claim)
frames=f'{LANE}/frames'; os.makedirs(frames,exist_ok=True)
VW,VH=960,1280; seq=[]
for name in ORDER:
    im=dirs[name].copy(); im.thumbnail((VW-80,VH-140))
    fr=Image.new('RGB',(VW,VH),(24,18,44)); fr.paste(im,((VW-im.width)//2,20),im)
    d=ImageDraw.Draw(fr); d.text((30,VH-70),f'Cape Jones - {name}',font=ImageFont.truetype(FONT,40),fill=(255,255,255))
    seq.append(fr)
out_i=0
for i,fr in enumerate(seq):
    nxt=seq[(i+1)%len(seq)]
    for k in range(24):
        if k>=18: fr2=Image.blend(fr,nxt,(k-17)/7)
        else: fr2=fr
        fr2.save(f'{frames}/f{out_i:04d}.jpg',quality=90); out_i+=1
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',f'{frames}/f%04d.jpg',
 '-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',
 f'{LANE}/proof/cape-jones-8dir-turntable.mp4'],check=True)
json.dump(gate,open(f'{LANE}/proof/gate-8dir.json','w'),indent=1)
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!='landmarks'} if isinstance(v,dict) else v for k,v in gate.items()},indent=1))
print('video',os.path.getsize(f'{LANE}/proof/cape-jones-8dir-turntable.mp4'))
