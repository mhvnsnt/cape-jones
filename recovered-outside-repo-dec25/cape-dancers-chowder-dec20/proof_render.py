import importlib.util, math, os, sys, json
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser('~/workspace/cape-dance-cutscene-dec19'))
import dances
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
RIGS={n:load(n+'_rig',f'{ROOT}/{n}/rig.py') for n in ('velvet','roxie','sable')}
# gate: default on, any canvas, outfit-only, pattern screen-fixed
gate={}
for n,mod in RIGS.items():
    pose=mod.Pose()
    base,mask,spots,W,ang=mod.render_character(pose,canvas=(820,1080),return_mask=True)
    off=mod.render_character(pose,canvas=(820,1080),chowder=False)
    diff=np.abs(base[...,:3]-off[...,:3]).max(axis=2)>1
    gate[n]=dict(default=mod.SPEC['chowder_outfit']['default'],pattern=mod.SPEC['chowder_outfit']['pattern'],
        outfit_px=int(mask.sum()),chowder_px=int(diff.sum()),
        outside_outfit_px=int((diff&~mask).sum()),canvas_auto=list(spots.shape))
    print(n,gate[n])
assert all(g['chowder_px']>500 and g['outside_outfit_px']==0 for g in gate.values())
json.dump(gate,open(f'{ROOT}/proof/gate.json','w'),indent=1)
# dance proof: NO spots/chowder args passed anywhere = attached to model
W,H=1280,720; lib=dances.LIBRARY['original-party-dance']
NEUTRAL_H={'velvet':(971,0.82),'roxie':(967,0.78),'sable':(940,0.92)}
LAYOUT=[('sable',300,470),('velvet',640,500),('roxie',980,530)]
os.makedirs(f'{ROOT}/proof/frames',exist_ok=True)
for k in range(48):  # 4s at 12fps on twos
    beat=k/6.0; yy,xx=np.mgrid[0:H,0:W].astype(float); u=(yy/H)[...,None]
    img=np.array([70,26,86.])*(1-u)+np.array([38,14,58.])*u
    for name,cx,height in LAYOUT:
        mod=RIGS[name]; nh,ns=NEUTRAL_H[name]; scale=height/nh*ns
        base_p=tuple(mod.SPEC.get('pelvis_default',(540/0.82,1215/0.82-565)))
        py=660-(1207-ns*base_p[1])*(scale/ns)
        p=dances.dance_pose(beat,phase=lib['phases'][name],style=lib['styles'][name])
        pose=dances.retarget(mod,p,(410/scale,py/scale))
        saved=mod.SPEC['scale']; mod.SPEC['scale']=scale
        c=mod.render_character(pose,canvas=(820,H))  # chowder auto-attached
        mod.SPEC['scale']=saved
        full=np.zeros((H,W,4)); x0=cx-410; sx=max(-x0,0); dx=max(x0,0); w=min(820-sx,W-dx)
        full[:,dx:dx+w]=c[:,sx:sx+w]
        a=full[...,3:4]/255; img=full[...,:3]+img*(1-a)
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f'{ROOT}/proof/frames/f{k:02d}.png')
print('frames done')
