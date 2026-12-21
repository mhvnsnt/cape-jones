from PIL import Image, ImageFilter
import numpy as np, os, json
from scipy import ndimage

SRC=os.path.expanduser('~/workspace/cape-cast-8dir-dec20/afrobeatz-pantera/pantera-2d/directions')
OUT=os.path.expanduser('~/workspace/cape-pantera-attires-dec20/fixed/classic-purple')
os.makedirs(OUT,exist_ok=True)
WH=os.path.expanduser('~/workspace/cape-pantera-attires-dec20/source-wh')

# clean decal: keep largest alpha component
dec=Image.open(f'{WH}/customization__decal-library__pantera__pantera-logo-red-scratches.png').convert('RGBA')
a=np.array(dec)[:,:,3]>40
lab,n=ndimage.label(a)
sizes=ndimage.sum(a,lab,range(1,n+1)); keep=np.argmax(sizes)+1
arr=np.array(dec); cents=ndimage.center_of_mass(a,lab,range(1,n+1)); keepmask=np.isin(lab,[i+1 for i,sz in enumerate(sizes) if sz>15 and cents[i][0]>100]); arr[~keepmask,3]=0
dec=Image.fromarray(arr); dec=dec.crop(dec.getchannel('A').getbbox())
dec.save(os.path.expanduser('~/workspace/cape-pantera-attires-dec20/zoom/panther-decal-clean.png'))
print('decal',dec.size)

# PANTERA wordmark: crop red letters from GLB logo texture, key black
logo=Image.open(os.path.expanduser('~/workspace/cape-pantera-attires-dec20/glb-textures/38-Image-Image.png')).convert('RGBA')
la=np.array(logo).astype(int)
red=(la[:,:,0]>90)&(la[:,:,0]>la[:,:,1]*1.8)
ys,xs=np.where(red); print('logo red bbox',xs.min(),ys.min(),xs.max(),ys.max())
crop=logo.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
ca=np.array(crop); m=(ca[:,:,0].astype(int)>60)&(ca[:,:,0].astype(int)>ca[:,:,1].astype(int)*1.5)
ca[~m,3]=0; word=Image.fromarray(ca)
word.save(os.path.expanduser('~/workspace/cape-pantera-attires-dec20/zoom/pantera-wordmark.png'))
print('word',word.size)

# view factors: (near-leg width factor, far factor) by direction index
# legs sorted by x center; outer edge = left for left leg, right for right leg
FACTORS={'01-front':(0.42,0.42),'02-3q-front-right':(0.55,0.85),'03-side-right':(1.0,),
'04-3q-back-right':(0.55,0.85),'05-back':(0.42,0.42),'06-3q-back-left':(0.85,0.55),
'07-side-left':(1.0,),'08-3q-front-left':(0.85,0.55)}

def purple_mask(arr):
    r,g,b,al=[arr[:,:,i].astype(int) for i in range(4)]
    return (al>128)&(b>120)&(b>r)&(g<110)&(r>40)

report={}
for fn in sorted(os.listdir(SRC)):
    name=fn[:-4]
    im=Image.open(os.path.join(SRC,fn)).convert('RGBA')
    arr=np.array(im)
    pm=purple_mask(arr)
    # thigh components: label, keep big ones in y 600-1050
    lab,n=ndimage.label(pm)
    comps=[]
    for i in range(1,n+1):
        ys,xs=np.where(lab==i)
        if len(ys)>3000 and ys.mean()>550 and ys.mean()<1100:
            comps.append((xs.mean(),i,xs.min(),xs.max(),ys.min(),ys.max(),len(ys)))
    comps.sort()
    print(name,'legs',[(round(c[0]),c[2],c[3],c[4],c[5]) for c in comps])
    # remove splotch: filled thigh region (purple + enclosed dark), interior dark -> row median purple
    filled=ndimage.binary_fill_holes(pm)
    # only within leg bboxes expanded
    region=np.zeros_like(pm)
    for _,i,x0,x1,y0,y1,_ in comps:
        region[y0:y1+1,x0:x1+1]|=filled[y0:y1+1,x0:x1+1]
    rgb=arr[:,:,:3].astype(int); mx=rgb.max(axis=2)
    dist=ndimage.distance_transform_edt(arr[:,:,3]>128)
    near=ndimage.binary_dilation(pm,iterations=55)
    legbox=np.zeros_like(pm)
    for _,i,x0,x1,y0,y1,_ in comps: legbox[y0:y1+1,max(x0-15,0):x1+16]=True
    outer=np.zeros_like(pm)
    for idx,(_,i,x0,x1,y0,y1,_) in enumerate(comps):
        if len(comps)==1: outer[max(y0,880):y1+1,x0:x1+1]=True
        elif idx==0: outer[y0:y1+1,max(x0-10,0):x0+62]=True
        else: outer[y0:y1+1,x1-62:x1+11]=True
    splotch=(mx<=175)&(rgb[:,:,2]>=rgb[:,:,0]-15)&near&legbox&outer&(dist>3)&(arr[:,:,3]>128)&~pm
    out=arr.copy()
    _,inds=ndimage.distance_transform_edt(~pm,return_indices=True)
    nearest=arr[inds[0],inds[1]]
    out[:,:,:3]=np.where(splotch[:,:,None],nearest[:,:,:3],out[:,:,:3])
    print(name,'splotch px',int(splotch.sum()))
    # feather splotch edges
    from PIL import ImageFilter as _IF
    mimg=Image.fromarray((splotch*255).astype(np.uint8)).filter(_IF.GaussianBlur(12))
    mf=np.array(mimg).astype(float)/255.0
    darken=(0.76+0.24*np.clip(dist/42,0,1))
    out[:,:,:3]=(out[:,:,:3].astype(float)*darken[:,:,None]).astype(np.uint8)
    blended=(out[:,:,:3].astype(float)*mf[:,:,None]+arr[:,:,:3].astype(float)*(1-mf[:,:,None])).astype(np.uint8)
    out[:,:,:3]=np.where((mf>0.02)[:,:,None],blended,out[:,:,:3])
    base=Image.fromarray(out)
    # place decals clipped to thigh filled region
    factors=FACTORS[name]
    if len(comps)==1: factors=(1.0,)
    for idx,(_,i,x0,x1,y0,y1,_) in enumerate(comps):
        f=factors[min(idx,len(factors)-1)]
        legw=x1-x0; legh=y1-y0
        dh=int(legh*0.90); dw=int(dh*dec.size[0]/dec.size[1])
        d=dec.resize((max(dw,8),dh),Image.LANCZOS)
        # mirror for right leg so panther faces forward/outward consistently
        is_right = idx==len(comps)-1 and len(comps)>1
        if name in ('03-side-right',): is_right=False
        if name in ('07-side-left',): is_right=True
        if is_right: d=d.transpose(Image.FLIP_LEFT_RIGHT)
        # center: side=leg center; front/back=center on outer edge; 3q=between
        cx=(x0+x1)//2
        if len(comps)>1 and f<0.95:
            # wrap: center pushed outward so only f of decal shows, clipped by thigh
            if idx==0: cx=int(x0+dw*(f-0.5))
            else: cx=int(x1-dw*(f-0.5))
        if len(comps)==1: cx+= -int(legw*0.13) if name=='03-side-right' else int(legw*0.13)
        px,py=cx-d.size[0]//2, y0+int(legh*0.09)
        layer=Image.new('RGBA',base.size,(0,0,0,0)); layer.alpha_composite(d,(px,py))
        la2=np.array(layer); la2[~region,3]=0
        base.alpha_composite(Image.fromarray(la2))
    if name in ('01-front','02-3q-front-right','08-3q-front-left'):
        ba=np.array(base); rgb=ba[:,:,:3].astype(int)
        box={'01-front':(440,648,565,706,502),'02-3q-front-right':(465,648,605,706,535),'08-3q-front-left':(395,648,535,706,465)}[name]
        bx0,by0,bx1,by1,cxw=box
        top=ba[640,bx0:bx1,:3].astype(float)
        for yy in range(by0,by1):
            shade=1.0-(yy-by0)/(by1-by0)*0.25
            ba[yy,bx0:bx1,:3]=(top*shade).astype(np.uint8)
        base=Image.fromarray(ba)
        ww=150 if name=='01-front' else 132; wh=int(ww*word.size[1]/word.size[0])
        w=word.resize((ww,wh),Image.LANCZOS)
        base.alpha_composite(w,(cxw-ww//2,682-wh//2))
    # border alpha gate
    ba=np.array(base); border=np.concatenate([ba[0,:,3],ba[-1,:,3],ba[:,0,3],ba[:,-1,3]])
    report[name]={'legs':len(comps),'splotch_removed_px':int(splotch.sum()),'border_alpha_max':int(border.max())}
    base.save(os.path.join(OUT,fn))
json.dump(report,open(os.path.expanduser('~/workspace/cape-pantera-attires-dec20/fixed/classic-report.json'),'w'),indent=1)
print(report)
