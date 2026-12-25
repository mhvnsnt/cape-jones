import importlib.util, os, sys, math, shutil, json, hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-scale-dec20')
OUT=f'{ROOT}/proof'
sys.path.insert(0,os.path.expanduser('~/workspace/cape-dance-cutscene-dec19'))
import dances
def load(n):
 spec=importlib.util.spec_from_file_location(n+'_rig_scale',f'{ROOT}/{n}/rig.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
RIGS={n:load(n) for n in ('velvet','roxie','sable')}
# GATE: measured cold-open scale + screen-fixed + outside outfit
gate={}
for n,mod in RIGS.items():
    frames=[]
    for dx in (-110,110):
        pose=mod.Pose(); pose.pelvis=(pose.pelvis[0]+dx,pose.pelvis[1])
        base,mask,pat,W,ang=mod.render_character(pose,canvas=(820,1080),return_mask=True)
        off=mod.render_character(pose,canvas=(820,1080),chowder=False)
        diff=np.abs(base[...,:3]-off[...,:3]).max(axis=2)>1
        ys,xs=np.where(mask)
        frames.append(dict(pat_hash=hashlib.sha256(pat.tobytes()).hexdigest(),cx=float(xs.mean()),
            pat_on=int((pat&mask).sum()),outside=int((diff&~mask).sum())))
    def stats(p):
        lab,num=ndimage.label(p); objs=ndimage.find_objects(lab)
        ws=np.array([o[1].stop-o[1].start for o in objs]); hs=np.array([o[0].stop-o[0].start for o in objs])
        return round(float(p.mean()),3), float(np.median(ws)), float(np.median(hs))
    dflt=stats(mod.chowder_pattern((820,1080)))
    scene_scale={'velvet':500/971*0.82,'roxie':530/967*0.78,'sable':470/940*0.92}[n]
    scene=stats(mod.chowder_pattern((820,1080),scale=scene_scale))
    gate[n]=dict(pattern=mod.SPEC['chowder_outfit']['pattern'],default_scale=mod.SPEC['scale'],
        coverage_default=dflt[0],spot_med_w_default=dflt[1],spot_med_h_default=dflt[2],
        scene_scale=round(scene_scale,3),coverage_scene=scene[0],spot_med_w_scene=scene[1],
        pattern_identical_screen_fixed=frames[0]['pat_hash']==frames[1]['pat_hash'],
        outfit_cx_travel=round(frames[1]['cx']-frames[0]['cx'],1),
        pat_on_outfit=[f['pat_on'] for f in frames],outside_outfit=[f['outside'] for f in frames])
    print(n,gate[n],flush=True)
assert all(g['pattern_identical_screen_fixed'] and max(g['outside_outfit'])==0 and min(g['pat_on_outfit'])>300 for g in gate.values())
# spot width at default must be cold-open scale (~8-13px), not old 16-34
assert gate['velvet']['spot_med_w_default']<=13 and gate['sable']['spot_med_w_default']<=13
json.dump(gate,open(f'{OUT}/gate.json','w'),indent=1); print('GATE PASS')
# VIDEO dance + travel, pattern generated AT SCENE SCALE, fixed to final frame
W,H,SW,NF=1280,720,640,36
lib=dances.LIBRARY['original-party-dance']
NEUTRAL_H={'velvet':(971,0.82),'roxie':(967,0.78),'sable':(940,0.92)}
LAYOUT=[('sable',300,470),('velvet',640,500),('roxie',980,530)]
WIDE={}
for name,cx,height in LAYOUT:
    mod=RIGS[name]; nh,ns=NEUTRAL_H[name]; scale=height/nh*ns
    WIDE[name]=mod.chowder_pattern((W+440,H),scale=scale)
shutil.rmtree(f'{OUT}/frames',ignore_errors=True); os.makedirs(f'{OUT}/frames')
for k in range(NF):
    beat=k/6.0; yy,xx=np.mgrid[0:H,0:W].astype(float); u=(yy/H)[...,None]
    img=np.array([70,26,86.])*(1-u)+np.array([38,14,58.])*u
    travel=95*math.sin(2*math.pi*k/NF)
    for name,cx,height in LAYOUT:
        mod=RIGS[name]; nh,ns=NEUTRAL_H[name]; scale=height/nh*ns
        base_p=tuple(mod.SPEC.get('pelvis_default',(540/0.82,1215/0.82-565)))
        py=660-(1207-ns*base_p[1])*(scale/ns)
        p=dances.dance_pose(beat,phase=lib['phases'][name],style=lib['styles'][name])
        pose=dances.retarget(mod,p,((SW/2+travel)/scale,py/scale))
        saved=mod.SPEC['scale']; mod.SPEC['scale']=scale
        dx=cx-SW//2; spots=WIDE[name][:,220+dx:220+dx+SW]
        c=mod.render_character(pose,canvas=(SW,H),spots=spots); mod.SPEC['scale']=saved
        full=np.zeros((H,W,4)); sx=max(-dx,0); ddx=max(dx,0); w=min(SW-sx,W-ddx)
        full[:,ddx:ddx+w]=c[:,sx:sx+w]; a=full[...,3:4]/255; img=full[...,:3]+img*(1-a)
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f'{OUT}/frames/f{k:02d}.png')
    print('frame',k,flush=True)
# compare sheet: OLD too-big zoom (top) vs NEW frame (bottom), labels
old=Image.open(os.path.expanduser('~/workspace/cape-dancers-chowder-moving-dec20/proof/zoom-outfits-moving.jpg')).convert('RGB')
new=Image.open(f'{OUT}/frames/f09.png').convert('RGB')
sheet=Image.new('RGB',(1280,720*2+64),(20,8,32)); d=ImageDraw.Draw(sheet)
d.text((16,8),'OLD Dec20 moving pattern - TOO BIG (owner 15:13 CST)',fill=(255,220,120))
sheet.paste(old.resize((1280,720)),(0,32))
d.text((16,760),'NEW cold-open scale, rig-units x character scale, still screen-fixed moving Chowder',fill=(160,255,180))
sheet.paste(new,(0,784))
sheet.save(f'{OUT}/compare-old-big-vs-coldopen-scale.jpg',quality=88)
# zoom outfits from new frame (torsos)
z=new.crop((120,180,1160,620)).resize((1560,660),Image.LANCZOS)
z.save(f'{OUT}/zoom-outfits-coldopen-scale.jpg',quality=90)
print('done')
