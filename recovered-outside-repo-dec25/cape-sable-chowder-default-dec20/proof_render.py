import importlib.util, os, sys, math, json, hashlib, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=os.path.expanduser('~/workspace/cape-sable-chowder-default-dec20'); OUT=f'{ROOT}/proof'
sys.path.insert(0,os.path.expanduser('~/workspace/cape-dance-cutscene-dec19')); import dances
spec=importlib.util.spec_from_file_location('sable_rig',f'{ROOT}/sable/rig.py')
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
# GATE
frames=[]
for dx in (-110,110):
    pose=mod.Pose(); pose.pelvis=(pose.pelvis[0]+dx,pose.pelvis[1])
    base,mask,pat,W,ang=mod.render_character(pose,canvas=(820,1080),return_mask=True)
    off=mod.render_character(pose,canvas=(820,1080),chowder=False)
    diff=np.abs(base[...,:3]-off[...,:3]).max(axis=2)>1
    ys,xs=np.where(mask)
    frames.append(dict(pat_hash=hashlib.sha256(pat.tobytes()).hexdigest(),cx=float(xs.mean()),
        pat_on=int((pat&mask).sum()),outside=int((diff&~mask).sum()),
        outfit_px=int(mask.sum()),cov_on_outfit=round(float((pat&mask).sum()/mask.sum()),3)))
def stats(p):
    lab,n=ndimage.label(p); areas=np.bincount(lab.ravel())[1:]; keep=np.where(areas>=2)[0]+1
    objs=ndimage.find_objects(lab)
    ws=[objs[i-1][1].stop-objs[i-1][1].start for i in keep]
    return dict(coverage=round(float(p.mean()),3),dot_med_w=float(np.median(ws)),
                dot_area_med=float(np.median(areas[areas>=2])),comps=len(keep))
gate=dict(sable=dict(pattern='snow-leopard rosette',default_scale=mod.SPEC['scale'],
    **{f'default_{k}':v for k,v in stats(mod.chowder_pattern((820,1080))).items()},
    scene_scale=0.46,**{f'scene_{k}':v for k,v in stats(mod.chowder_pattern((820,1080),scale=0.46)).items()},
    pattern_screen_fixed=frames[0]['pat_hash']==frames[1]['pat_hash'],
    outfit_cx_travel=round(frames[1]['cx']-frames[0]['cx'],1),
    pat_on_outfit=[f['pat_on'] for f in frames],cov_on_outfit=[f['cov_on_outfit'] for f in frames],
    outside_outfit=[f['outside'] for f in frames],
    baked_coldopen_measured=dict(dot_w_px=3,rgb=[141,129,130],core_cov='0.07-0.15'),
    velvet_roxie='UNCHANGED, owner perfect Dec20 15:40 CST'))
print(json.dumps(gate,indent=1))
g=gate['sable']
assert g['pattern_screen_fixed'] and max(g['outside_outfit'])==0 and min(g['pat_on_outfit'])>200
assert g['default_dot_med_w']<=5, 'dots still too big'
json.dump(gate,open(f'{OUT}/gate.json','w'),indent=1); print('GATE PASS')
# VIDEO sable dance travel, pattern fixed to final frame at scene scale
W,H,SW,NF=1280,720,640,36
lib=dances.LIBRARY['original-party-dance']; scale=470/940*0.92
WIDE=mod.chowder_pattern((W+440,H),scale=scale)
shutil.rmtree(f'{OUT}/frames',ignore_errors=True); os.makedirs(f'{OUT}/frames')
for k in range(NF):
    beat=k/6.0; yy,xx=np.mgrid[0:H,0:W].astype(float); u=(yy/H)[...,None]
    img=np.array([70,26,86.])*(1-u)+np.array([38,14,58.])*u
    travel=160*math.sin(2*math.pi*k/NF); cx=640
    base_p=tuple(mod.SPEC['pelvis_default']); py=660-(1207-0.92*base_p[1])*(scale/0.92)
    p=dances.dance_pose(beat,phase=lib['phases']['sable'],style=lib['styles']['sable'])
    pose=dances.retarget(mod,p,((SW/2+travel)/scale,py/scale))
    saved=mod.SPEC['scale']; mod.SPEC['scale']=scale
    dx=cx-SW//2; spots=WIDE[:,220+dx:220+dx+SW]
    c=mod.render_character(pose,canvas=(SW,H),spots=spots); mod.SPEC['scale']=saved
    full=np.zeros((H,W,4)); sx=max(-dx,0); ddx=max(dx,0); w=min(SW-sx,W-ddx)
    full[:,ddx:ddx+w]=c[:,sx:sx+w]; a=full[...,3:4]/255; img=full[...,:3]+img*(1-a)
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f'{OUT}/frames/f{k:02d}.png')
print('frames done')
# COMPARE: cold-open Sable crop | old solid-ellipse | new rosette (same torso crop)
cold=Image.open(os.path.expanduser('~/workspace/cape-dancers-chowder-exact-dec20/proof/compare-coldopen-vs-random-vs-exact.jpg')).convert('RGB')
cold_crop=cold.crop((150,300,470,760)).resize((480,690),Image.LANCZOS)
old=Image.open(os.path.expanduser('~/workspace/cape-dancers-chowder-scale-dec20/proof/zoom-outfits-coldopen-scale.jpg')).convert('RGB')
old_crop=old.crop((180,40,560,620)).resize((480,690),Image.LANCZOS)
new=Image.open(f'{OUT}/frames/f00.png').convert('RGB')
new_crop=new.crop((470,140,810,720)).resize((480,690),Image.LANCZOS)
sheet=Image.new('RGB',(480*3,690+40),(20,8,32)); d=ImageDraw.Draw(sheet)
for i,(im,lab) in enumerate([(cold_crop,'COLD OPEN v6 Sable print (target)'),
        (old_crop,'OLD solid grey ellipses - mismatch (owner 15:40)'),
        (new_crop,'NEW pale rosettes, cold-open scale, moving Chowder')]):
    sheet.paste(im,(i*480,40)); d.text((i*480+12,12),lab,fill=(255,220,120))
sheet.save(f'{OUT}/compare-sable-coldopen-old-new.jpg',quality=90)
new.crop((440,110,840,720)).resize((1040,660),Image.LANCZOS).save(f'{OUT}/zoom-sable-rosette.jpg',quality=90)
print('sheets done')
