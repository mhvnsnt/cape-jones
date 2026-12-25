import importlib.util, os, sys, json, hashlib
import numpy as np
from PIL import Image, ImageDraw
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')
OUT=os.path.expanduser('~/workspace/cape-dancers-chowder-exact-dec20/proof')
sys.path.insert(0, os.path.expanduser('~/workspace/cape-dance-cutscene-dec19'))
import dances
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
RIGS={n:load(n+'_rig_exact',f'{ROOT}/{n}/rig.py') for n in ('velvet','roxie','sable')}
# exact cold-open layer reference: golden rig _spots params seed19/300/7-16/5-11
def ref_spots(canvas):
    im=Image.new('L',canvas,0); dr=ImageDraw.Draw(im); rng=np.random.default_rng(19)
    for _ in range(int(300*canvas[0]*canvas[1]/(1080*1350))+60):
        cx,cy=rng.uniform(0,canvas[0]),rng.uniform(0,canvas[1])
        rx,ry=rng.uniform(7,16),rng.uniform(5,11)
        dr.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=255)
    return np.asarray(im)>0
gate={}
for n,mod in RIGS.items():
    pose=mod.Pose()
    base,mask,spots,W,ang=mod.render_character(pose,canvas=(820,1080),return_mask=True)
    off=mod.render_character(pose,canvas=(820,1080),chowder=False)
    diff=np.abs(base[...,:3]-off[...,:3]).max(axis=2)>1
    ref=ref_spots((820,1080))
    gate[n]=dict(pattern=mod.SPEC['chowder_outfit']['pattern'],strength=mod.SPEC['chowder_outfit']['strength'],
        identity_locked=mod.SPEC['chowder_outfit'].get('identity_locked'),
        layer_exact_vs_coldopen=bool((spots==ref).all()),
        layer_sha256=hashlib.sha256(spots.tobytes()).hexdigest(),
        outfit_px=int(mask.sum()),chowder_px=int(diff.sum()),outside_outfit_px=int((diff&~mask).sum()))
    print(n,gate[n],flush=True)
assert all(g['layer_exact_vs_coldopen'] and g['outside_outfit_px']==0 and g['chowder_px']>100 for g in gate.values())
json.dump(gate,open(f'{OUT}/gate.json','w'),indent=1)
# extracted exact pattern layer asset (screen-space, shared cold-open layer)
sp=ref_spots((1080,1350)); Image.fromarray((sp*255).astype(np.uint8)).save(f'{OUT}/cold-open-exact-pattern-layer.png')
W,H=1280,720; lib=dances.LIBRARY['original-party-dance']
NEUTRAL_H={'velvet':(971,0.82),'roxie':(967,0.78),'sable':(940,0.92)}
LAYOUT=[('sable',300,470),('velvet',640,500),('roxie',980,530)]
os.makedirs(f'{OUT}/frames',exist_ok=True)
for k in range(48):
    beat=k/6.0; yy,xx=np.mgrid[0:H,0:W].astype(float); u=(yy/H)[...,None]
    img=np.array([70,26,86.])*(1-u)+np.array([38,14,58.])*u
    for name,cx,height in LAYOUT:
        mod=RIGS[name]; nh,ns=NEUTRAL_H[name]; scale=height/nh*ns
        base_p=tuple(mod.SPEC.get('pelvis_default',(540/0.82,1215/0.82-565)))
        py=660-(1207-ns*base_p[1])*(scale/ns)
        p=dances.dance_pose(beat,phase=lib['phases'][name],style=lib['styles'][name])
        pose=dances.retarget(mod,p,(410/scale,py/scale))
        saved=mod.SPEC['scale']; mod.SPEC['scale']=scale
        c=mod.render_character(pose,canvas=(820,H))
        mod.SPEC['scale']=saved
        full=np.zeros((H,W,4)); x0=cx-410; sx=max(-x0,0); dx=max(x0,0); w=min(820-sx,W-dx)
        full[:,dx:dx+w]=c[:,sx:sx+w]
        a=full[...,3:4]/255; img=full[...,:3]+img*(1-a)
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f'{OUT}/frames/f{k:02d}.png')
print('frames done')
