#!/usr/bin/env python3
"""Cape Jones 8-direction rig v2 (Dec20 rebuild). Whole-figure identity-locked
references keyed clean-alpha, canonical height, baked mirrors, FLA pieces,
dual GP GUIDE overlays, 360 head unit, proof + gate. No procedural art:
every pixel from approved front or generated whole-figure reference."""
import os, json, hashlib, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
L=os.path.expanduser('~/workspace/cape-jones-8dir-v2-dec20')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TARGET_H=1400  # canonical figure height px, all 8 directions

def key_white(path):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(int)
    white=a.min(axis=2)>232
    lab,k=ndimage.label(white)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    alpha=np.where(bg,0,255).astype(np.uint8)
    alpha=ndimage.binary_erosion(alpha>0,iterations=1).astype(np.uint8)*255  # kill white fringe
    out=np.dstack([np.asarray(im),alpha])
    return Image.fromarray(out,'RGBA')

def normalize(im):
    bb=im.split()[3].getbbox(); im=im.crop(bb)
    s=TARGET_H/im.height
    im=im.resize((round(im.width*s),TARGET_H),Image.LANCZOS)
    out=Image.new('RGBA',(im.width+16,im.height+16),(0,0,0,0)); out.alpha_composite(im,(8,8))
    return out

SRC={'3q-front-right':'gen-3q-front-right.webp','side-right':'gen-side-right.webp',
     '3q-back-right':'gen-3q-back-right.webp','back':'gen-back.webp'}
dirs={}
front=Image.open(f'{L}/refs/approved-front-base.png').convert('RGBA')
dirs['front']=normalize(front)
for n,f in SRC.items(): dirs[n]=normalize(key_white(f'{L}/refs/{f}'))
dirs['3q-front-left']=dirs['3q-front-right'].transpose(Image.FLIP_LEFT_RIGHT)
dirs['side-left']=dirs['side-right'].transpose(Image.FLIP_LEFT_RIGHT)
dirs['3q-back-left']=dirs['3q-back-right'].transpose(Image.FLIP_LEFT_RIGHT)
ORDER=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
LAYER={'front':'cape BEHIND body; arms front of torso/cape','3q-front-right':'cape BEHIND body; near arm front',
 'side-right':'cape BEHIND back silhouette; near arm front','3q-back-right':'cape TOP layer over back/torso; near arm+leg+head edge peek outside cape',
 'back':'cape TOP layer full back; arms outside cape edges, lower legs below hem',
 '3q-back-left':'cape TOP layer over back/torso (baked mirror)','side-left':'cape BEHIND (baked mirror)','3q-front-left':'cape BEHIND (baked mirror)'}
for n in ORDER: dirs[n].save(f'{L}/directions/cape-jones-{n}.png')

# ---- landmarks: measured from silhouette (row width profile + head/neck rows)
def landmarks(im):
    a=np.array(im)[:,:,3]>128; h,w=a.shape
    rows=np.where(a.any(axis=1))[0]; top,bot=rows.min(),rows.max(); H=bot-top
    def cx_at(f):
        r=top+int(f*H); xs=np.where(a[r])[0]
        return int(xs.mean()) if len(xs) else w//2
    def edges(f):
        r=top+int(f*H); xs=np.where(a[r])[0]
        return (int(xs.min()),int(xs.max())) if len(xs) else (0,w)
    lm={'head_top':[cx_at(0.02),int(top)],'neck_pivot':[cx_at(0.145),int(top+0.145*H)],
        'shoulder_y':int(top+0.19*H),'elbow_y':int(top+0.375*H),'wrist_y':int(top+0.535*H),
        'hip_y':int(top+0.50*H),'knee_y':int(top+0.695*H),'ankle_y':int(top+0.945*H),
        'feet_baseline':int(bot),'figure_height':int(H),'center_x':cx_at(0.4),
        'shoulder_edges':edges(0.20),'hip_edges':edges(0.50)}
    return lm
LM={n:landmarks(dirs[n]) for n in ORDER}

# ---- FLA exploded pieces: shaped-alpha slices of the reference itself
# bands (fraction of figure height) x side split at center; cape = dark region
BANDS={'head':(0.0,0.155),'torso':(0.145,0.455),'pelvis':(0.445,0.545),
       'upper_arm':(0.19,0.385),'forearm_hand':(0.375,0.60),'thigh':(0.50,0.705),
       'shin_boot':(0.695,1.001)}
os.makedirs(f'{L}/pieces',exist_ok=True)
piece_gate={}
for n in ORDER:
    im=dirs[n]; a=np.array(im); h,w=a.shape[:2]; lm=LM[n]
    top=8; H=TARGET_H; cx=lm['center_x']
    os.makedirs(f'{L}/pieces/{n}',exist_ok=True)
    side='side' in n
    def save_piece(name,mask):
        p=np.zeros_like(a); p[mask]=a[mask]
        pim=Image.fromarray(p,'RGBA'); bb=pim.split()[3].getbbox()
        if not bb: return
        pim=pim.crop(bb)
        out=Image.new('RGBA',(pim.width+8,pim.height+8),(0,0,0,0)); out.alpha_composite(pim,(4,4))
        out.save(f'{L}/pieces/{n}/{name}.png')
        ba=np.array(out)[:,:,3]
        piece_gate[f'{n}/{name}']={'size':list(out.size),'offset_in_assembly':[bb[0]-4,bb[1]-4],
          'border_alpha_max':int(max(ba[0].max(),ba[-1].max(),ba[:,0].max(),ba[:,-1].max()))}
    alpha=a[:,:,3]>10
    dark=(a[:,:,:3].astype(int).max(axis=2)<70)&alpha  # black cape/collar/outline
    yy=np.arange(h)[:,None]; xx=np.arange(w)[None,:]
    # cape piece: dark pixels below neck, excluding thin outline via erosion core grown back
    cape_mask=dark&(yy>top+0.15*H)
    cape_mask=ndimage.binary_opening(cape_mask,iterations=2)
    cape_mask=ndimage.binary_dilation(cape_mask,iterations=2)&alpha
    save_piece('cape',cape_mask)
    for pname,(f0,f1) in BANDS.items():
        band=(yy>=top+f0*H)&(yy<top+f1*H)
        if pname in ('head','torso','pelvis'):
            save_piece(pname,alpha&band&~cape_mask if pname!='head' else alpha&band)
        elif side:
            save_piece(pname+'_near',alpha&band&~cape_mask)
        else:
            save_piece(pname+'_L',alpha&band&~cape_mask&(xx<cx))
            save_piece(pname+'_R',alpha&band&~cape_mask&(xx>=cx))

# ---- head 360 unit: head+neck crops, canonical head height, neck pivot
HEAD_H=300
heads={}
for n in ORDER:
    im=dirs[n]; lm=LM[n]; cx,py=lm['neck_pivot']
    crop=im.crop((max(0,cx-260),0,min(im.width,cx+260),py+30))
    bb=crop.split()[3].getbbox(); crop=crop.crop(bb)
    # pivot relative to crop before resize: neck pivot x, y=py+30-? keep ratio
    px=(cx-max(0,cx-260)-bb[0]); piv_y=(py-bb[1])
    s=HEAD_H/crop.height
    crop=crop.resize((round(crop.width*s),HEAD_H),Image.LANCZOS)
    heads[n]=(crop,(px*s,piv_y*s))
    os.makedirs(f'{L}/pieces/head-360',exist_ok=True)
    out=Image.new('RGBA',(crop.width+8,crop.height+8),(0,0,0,0)); out.alpha_composite(crop,(4,4))
    out.save(f'{L}/pieces/head-360/head-{n}.png')
json.dump({n:{'pivot_in_head_piece':[round(heads[n][1][0]+4),round(heads[n][1][1]+4)],
  'size':list(heads[n][0].size)} for n in ORDER},open(f'{L}/pieces/head-360/head-pivots.json','w'),indent=1)

# head strip + rotating-on-same-body video (front body, head swapped on pivot)
strip=Image.new('RGB',(360*4,430*2),(24,18,44)); d=ImageDraw.Draw(strip); f=ImageFont.truetype(FONT,24)
for i,n in enumerate(ORDER):
    hd,piv=heads[n]; x,y=(i%4)*360,(i//4)*430
    strip.paste(hd,(x+(360-hd.width)//2,y+10),hd)
    d.ellipse([x+(360-hd.width)//2+piv[0]-7,y+10+piv[1]-7,x+(360-hd.width)//2+piv[0]+7,y+10+piv[1]+7],outline=(255,220,0),width=3)
    d.text((x+12,y+430-40),f'{i*45}deg {n}',font=f,fill=(255,255,255))
strip.save(f'{L}/proof/cape-jones-head-360-strip.jpg',quality=92)

body=dirs['front'].copy(); blm=LM['front']; bcx,bpy=blm['neck_pivot']
# erase front head above neck pivot line (body unit), keep collar/cape
ba=np.array(body); ba[:bpy-6,:,:]=0; body=Image.fromarray(ba,'RGBA')
frames=f'{L}/proof/frames'; os.makedirs(frames,exist_ok=True)
VW,VH=760,1560; fi=0
for i,n in enumerate(ORDER):
    hd,piv=heads[n]
    # scale head so pivot-to-top matches front head height
    fr=Image.new('RGBA',(VW,VH),(24,18,44,255))
    bx=(VW-body.width)//2
    fr.alpha_composite(body,(bx,40))
    fr.alpha_composite(hd,(round(bx+bcx-piv[0]),round(40+bpy-piv[1])))
    d=ImageDraw.Draw(fr); d.text((24,VH-64),f'HEAD {i*45}deg {n} (body fixed)',font=ImageFont.truetype(FONT,32),fill=(255,255,255))
    for k in range(18): fr.convert('RGB').save(f'{frames}/h{fi:04d}.jpg',quality=90); fi+=1
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',f'{frames}/h%04d.jpg','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',f'{L}/proof/cape-jones-head-360-turn.mp4'],check=True)

# ---- GP GUIDE overlays skeleton / full-linework / combined
for n in ORDER:
    im=dirs[n]; w,h=im.size; lm=LM[n]; cx=lm['center_x']
    se,he=lm['shoulder_edges'],lm['hip_edges']
    pts={'head':(lm['head_top'][0],lm['head_top'][1]+60),'neck':tuple(lm['neck_pivot']),
      'shL':(se[0]+40,lm['shoulder_y']),'shR':(se[1]-40,lm['shoulder_y']),
      'elL':(se[0]+30,lm['elbow_y']),'elR':(se[1]-30,lm['elbow_y']),
      'wrL':(se[0]+50,lm['wrist_y']),'wrR':(se[1]-50,lm['wrist_y']),
      'hipL':(he[0]+60,lm['hip_y']),'hipR':(he[1]-60,lm['hip_y']),
      'knL':(he[0]+70,lm['knee_y']),'knR':(he[1]-70,lm['knee_y']),
      'anL':(he[0]+70,lm['ankle_y']),'anR':(he[1]-70,lm['ankle_y']),'pelvis':(cx,lm['hip_y'])}
    bones=[('head','neck'),('neck','pelvis'),('neck','shL'),('neck','shR'),('shL','elL'),('elL','wrL'),
      ('shR','elR'),('elR','wrR'),('pelvis','hipL'),('pelvis','hipR'),('hipL','knL'),('knL','anL'),('hipR','knR'),('knR','anR')]
    skel=Image.new('RGBA',(w,h),(0,0,0,0)); ds=ImageDraw.Draw(skel)
    for a1,b1 in bones: ds.line([pts[a1],pts[b1]],fill=(255,60,60,255),width=6)
    for p in pts.values(): ds.ellipse([p[0]-10,p[1]-10,p[0]+10,p[1]+10],fill=(255,220,0,255),outline=(0,0,0,255),width=3)
    edge=im.split()[3].filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>40 else 0)
    line=Image.new('RGBA',(w,h),(0,0,0,0)); line.paste((40,200,255,255),(0,0),edge)
    for suffix,ovs in [('skeleton',[skel]),('full-linework',[line]),('combined',[line,skel])]:
        bg=Image.new('RGBA',(w,h),(255,255,255,255)); bg.alpha_composite(im)
        for ov in ovs: bg.alpha_composite(ov)
        dd=ImageDraw.Draw(bg); dd.text((12,10),f'GUIDE {n} {suffix}',font=ImageFont.truetype(FONT,30),fill=(200,0,0))
        bg.convert('RGB').save(f'{L}/grease-pencil/gp-{n}-{suffix}.jpg',quality=90)
    LM[n]['gp_points']={k:list(v) for k,v in pts.items()}

# ---- proof sheets: 8dir, zoom, GP sheet, turntable
CW,CH=460,760
sheet=Image.new('RGB',(CW*4,CH*2),(24,18,44)); d=ImageDraw.Draw(sheet); f=ImageFont.truetype(FONT,26)
for i,n in enumerate(ORDER):
    im=dirs[n].copy(); im.thumbnail((CW-24,CH-64))
    x,y=(i%4)*CW,(i//4)*CH
    sheet.paste(im,(x+(CW-im.width)//2,y+6),im)
    d.text((x+12,y+CH-44),f'{i+1}. {n}',font=f,fill=(255,255,255))
sheet.save(f'{L}/proof/cape-jones-8dir-v2-contact-sheet.jpg',quality=92)
# zoom: 3q-back cape-top + back + front head
zoom=Image.new('RGB',(1500,900),(24,18,44)); d=ImageDraw.Draw(zoom)
for i,n in enumerate(['3q-back-right','back','front']):
    im=dirs[n].crop((0,0,dirs[n].width,900)); im.thumbnail((480,820))
    zoom.paste(im,(i*500+(500-im.width)//2,8),im)
    d.text((i*500+14,850),n+' zoom',font=f,fill=(255,255,255))
zoom.save(f'{L}/proof/cape-jones-8dir-v2-zoom.jpg',quality=92)
gps=Image.new('RGB',(CW*4,CH*2),(255,255,255)); d=ImageDraw.Draw(gps)
for i,n in enumerate(ORDER):
    im=Image.open(f'{L}/grease-pencil/gp-{n}-combined.jpg'); im.thumbnail((CW-16,CH-56))
    x,y=(i%4)*CW,(i//4)*CH; gps.paste(im,(x+(CW-im.width)//2,y+4))
    d.text((x+12,y+CH-44),f'GUIDE {n}',font=f,fill=(200,0,0))
gps.save(f'{L}/proof/cape-jones-8dir-v2-gp-sheet.jpg',quality=90)
fi=0
for i,n in enumerate(ORDER):
    im=dirs[n].copy(); im.thumbnail((VW-60,VH-140))
    fr=Image.new('RGB',(VW,VH),(24,18,44)); fr.paste(im,((VW-im.width)//2,16),im)
    d=ImageDraw.Draw(fr); d.text((26,VH-66),f'Cape Jones {n}',font=ImageFont.truetype(FONT,38),fill=(255,255,255))
    for k in range(20): fr.save(f'{frames}/t{fi:04d}.jpg',quality=90); fi+=1
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',f'{frames}/t%04d.jpg','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',f'{L}/proof/cape-jones-8dir-v2-turntable.mp4'],check=True)

# ---- gate
def cowl_sample(im):
    a=np.array(im).astype(int); h=a.shape[0]
    reg=a[int(h*0.02):int(h*0.10)]
    purple=(reg[:,:,2]>70)&(reg[:,:,0]>40)&(reg[:,:,0]<170)&(reg[:,:,1]<110)&(reg[:,:,3]>200)
    if purple.sum()<50: return None
    return [int(x) for x in reg[:,:,:3][purple].mean(axis=0)]
gate={'canonical_height_px':TARGET_H,'approved_colors_sampled':{'cowl_purple_rgb':[86,40,105],'cape_black_rgb':[24,22,27],'suit':'white'},
 'directions':{},'pieces_border0_fail':[k for k,v in piece_gate.items() if v['border_alpha_max']!=0],
 'piece_count':len(piece_gate)}
SRCNOTE={'front':'approved 2D Jones front rig assembly (existing material)',
 '3q-front-right':'generated whole-figure ref identity-locked from approved front, eye-checked',
 'side-right':'generated whole-figure ref identity-locked from approved front, eye-checked',
 '3q-back-right':'generated whole-figure ref, true ~45deg, cape TOP layer, eye-checked',
 'back':'generated whole-figure ref v2 (v1 knee-pads-on-cape rejected+regenerated), full cape, eye-checked',
 '3q-front-left':'baked vertical-axis mirror of 3q-front-right','side-left':'baked mirror of side-right',
 '3q-back-left':'baked mirror of 3q-back-right'}
for n in ORDER:
    im=dirs[n]; a=np.array(im)[:,:,3]
    gate['directions'][n]={'size':list(im.size),'border_alpha_max':int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())),
      'figure_height_px':LM[n]['figure_height'],'height_deviation_pct':round(abs(LM[n]['figure_height']-TARGET_H)/TARGET_H*100,3),
      'feet_baseline_y':LM[n]['feet_baseline'],'cowl_sample_rgb':cowl_sample(im),'layer_law':LAYER[n],
      'source':SRCNOTE[n],'landmarks':LM[n],
      'sha256':hashlib.sha256(open(f'{L}/directions/cape-jones-{n}.png','rb').read()).hexdigest()[:16]}
json.dump(gate,open(f'{L}/proof/gate-8dir-v2.json','w'),indent=1)
json.dump(piece_gate,open(f'{L}/proof/pieces-gate.json','w'),indent=1)
print(json.dumps({n:{k:v for k,v in gate['directions'][n].items() if k!='landmarks'} for n in ORDER},indent=1))
print('pieces',len(piece_gate),'border fails',gate['pieces_border0_fail'])
