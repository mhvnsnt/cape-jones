import json, numpy as np
from PIL import Image, ImageFilter
rep={}
im=Image.open('pieces/torso.png').convert('RGBA'); a=np.array(im).astype(int)
H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
# strap bands measured: teal strap x82-106 / 284-312, top y~65
strap=np.zeros((H,W),bool); strap[55:145,78:110]=True; strap[55:145,280:316]=True
# 1) teal ticks/patches on skin outside strap bands, above neckline y<145
teal=(a[:,:,2]>a[:,:,0]+12)&(a[:,:,1]>a[:,:,0]+8)&(a[:,:,3]>40)  # incl light teal ticks
tick=teal&~strap&(yy<145)&((xx<78)|(xx>316))  # lateral skin wedges only
t=np.clip(np.abs(xx-195)/195,0,1)
grad=np.stack([240-30*t,172-26*t,122-22*t],axis=2)
a[tick,:3]=grad[tick].astype(int); rep['teal_patches_on_skin_removed']=int(tick.sum())
# 2) flat procedural skin rectangles chest (exact 232,160,110) -> gradient
flat=(np.abs(a[:,:,:3]-[232,160,110]).sum(axis=2)<10)&(a[:,:,3]>40)&(yy<150)
a[flat,:3]=grad[flat].astype(int); rep['flat_skin_patch_regraded']=int(flat.sum())
# scoop neckline: flat rectangle bottom straight edge -> concept scoop curve,
# tank teal below curve, ink on curve
scoop=0
for x in range(100,292):
    u=(x-195)/102
    if abs(u)>=1: continue
    yb=int(52+88*(1-u*u)**0.5)
    for y in range(yb,152):
        if a[y,x,3]>40 and not (a[y,x,1]>a[y,x,0]+25):
            shade=0.94+0.06*((y-yb)/60)
            a[y,x,:3]=(np.array([56,186,204])*min(shade,1.02)).astype(int); scoop+=1
    if 0<=yb<H: a[yb-2:yb+1,x,:3]=[25,18,14]
rep['scoop_tank_restored_px']=scoop
# feather straight bottom edge of patch rows 100-125 chest zones
sub=Image.fromarray(a.astype(np.uint8)).crop((95,95,300,135)).filter(ImageFilter.GaussianBlur(2))
orig=np.array(Image.fromarray(a.astype(np.uint8)).crop((95,95,300,135))).astype(float)
blend=np.array(sub).astype(float); m=np.zeros(orig.shape[:2]); m[5:30,:]=0.55
out=orig*(1-m[:,:,None])+blend*m[:,:,None]
full=np.array(Image.fromarray(a.astype(np.uint8))); full[95:135,95:300]=out.astype(np.uint8); a=full.astype(int)
# 3) strap continuity: fill alpha holes inside strap band between teal runs
tank=np.array([56,186,204])
filled=0
for x0,x1 in [(82,106),(284,312)]:
    for x in range(x0,x1):
        col=np.where(teal[:,x]& (yy[:,x]<160))[0]
        if len(col)<10: continue
        for y in range(col.min(),145):
            if a[y,x,3]<=40:
                a[y,x,:3]=tank; a[y,x,3]=255; filled+=1
rep['strap_holes_filled']=filled
rep['strap_teal_px']=int((teal&strap).sum())
# strap extends over trap shoulder (concept): teal band above torso top,
# ink edges, sloped top; removes skin patch interrupting strap
ext=0
for x0,x1 in [(84,105),(285,311)]:
    for x in range(x0,x1):
        t=(x-x0)/(x1-x0)
        ytop=int(58-8*t) if x0<195 else int(50+8*t)
        for y in range(ytop,145):
            a[y,x,:3]=[56,186,204]; a[y,x,3]=255; ext+=1
    a[40:80,x0:x0+2,:3]=[25,18,14]; a[40:80,x1-2:x1,:3]=[25,18,14]
rep['strap_extension_px']=ext
# exact flat skin remaining -> gradient
flat=(np.abs(a[:,:,:3]-[232,160,110]).sum(axis=2)==0)&(a[:,:,3]>40)&(yy<150)
a[flat,:3]=grad[flat].astype(int); rep['flat_exact_cleared']=int(flat.sum())
Image.fromarray(a.astype(np.uint8)).save('pieces/torso.png')
meta=json.load(open('pieces/meta.json'))
for side in 'RL':
    n=f'thigh_{side}'; im=Image.open(f'pieces/{n}.png').convert('RGBA')
    a=np.array(im); px,py=meta[n]['pivot']; h,w=a.shape[:2]
    yy,xx=np.mgrid[0:h,0:w]
    peg=(a[:,:,0]>150)&(a[:,:,1]<110)&(a[:,:,2]>110)&(yy<py-35)&(a[:,:,3]>40)
    outside=((xx-px)**2+(yy-py)**2>108**2)&(yy<py-10)
    kill=(peg|outside)&(a[:,:,3]>0); a[kill,3]=0
    alpha=Image.fromarray(a[:,:,3]).filter(ImageFilter.GaussianBlur(1.2))
    a[:,:,3]=np.minimum(a[:,:,3],np.array(alpha))
    Image.fromarray(a).save(f'pieces/{n}.png')
    rep[n]={'peg_px':int(peg.sum()),'cap_clipped_px':int(kill.sum()),'pivot':[px,py],'cap_r':108}
json.dump(rep,open('proof/fix-v13-report.json','w'),indent=1); print(rep)
