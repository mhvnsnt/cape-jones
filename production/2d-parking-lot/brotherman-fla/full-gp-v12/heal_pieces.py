"""v8 square-crop heal (owner Dec19 19:11 CST, 5th rig): pad every base
piece (border alpha 0), pixel-stretch tapered underlap beyond interior
partition cuts (hidden under overlapping piece), inpaint interior
cap-arc ink so no hand-tooled skin circle/pivot shows. Shaped clean
alpha attach only - square crops banned, gate in gate_v8.py."""
import json
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
PAD=48; EXT=30
# partition cuts per piece: side -> extension (all hidden under overlap)
CUTS={'head':['bottom'],'neck':['bottom'],'torso':['bottom'],'pelvis':['top'],
 
 'forearm_R':['top'],'forearm_L':['top'],'hand_R':['top'],'hand_L':['top'],
 'thigh_R':['top'],'thigh_L':['top'],
 'shin_R':['bottom'],'shin_L':['bottom'],
 'boot_R':['top'],'boot_L':['top']}
meta=json.load(open('pieces/meta.json'))
for name,m in meta.items():
    im=Image.open(f'pieces/{name}.png').convert('RGBA'); a=np.array(im); alpha=a[:,:,3]
    dist=distance_transform_edt(alpha>10)
    ink=(a[:,:,:3].max(axis=2)<70)&(alpha>10)  # incl cap boundary arc ink
    zone=np.zeros_like(ink); zone[:55,:]=True; zone[-55:,:]=True
    bad=ink&zone
    if bad.any():
        good=(alpha>10)&~ink&zone
        col=np.median(a[good][:,:3],axis=0) if good.any() else [232,160,110]
        a[bad]=[*col.astype(int),255]
    canvas=np.zeros((im.height+2*PAD,im.width+2*PAD,4),np.uint8)
    canvas[PAD:PAD+im.height,PAD:PAD+im.width]=a
    al=a[:,:,3]>10
    for side in CUTS.get(name,[]):
        for t in range(1,EXT+1):
            shrink=t/EXT*0.35; fade=255
            if side=='bottom':
                row=a[-1].copy(); idx=np.where(al[-1])[0]
                if len(idx)<8: continue
                lo,hi=idx.min(),idx.max(); c=(lo+hi)/2; half=(hi-lo)/2*(1-shrink)
                if name=='head': half*=0.42
                y=PAD+im.height+t-1
                for x in range(int(c-half),int(c+half)+1):
                    if al[-1,x]: canvas[y,PAD+x]=[*row[x,:3],fade]
            elif side=='top':
                row=a[0].copy(); idx=np.where(al[0])[0]
                if len(idx)<8: continue
                lo,hi=idx.min(),idx.max(); c=(lo+hi)/2; half=(hi-lo)/2*(1-shrink)
                y=PAD-t
                for x in range(int(c-half),int(c+half)+1):
                    if al[0,x]: canvas[y,PAD+x]=[*row[x,:3],fade]
    Image.fromarray(canvas).save(f'pieces/{name}.png')
    m['origin']=[m['origin'][0]-PAD,m['origin'][1]-PAD]
    m['size']=[im.width+2*PAD,im.height+2*PAD]
    m['pivot']=[m['pivot'][0]+PAD,m['pivot'][1]+PAD]
    print(name)
json.dump(meta,open('pieces/meta.json','w'),indent=1)
print('healed v2')
