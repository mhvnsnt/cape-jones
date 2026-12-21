# Recolor/design-swap attires 4 Snow Leopard, 5 Crimson Rage, 6 T7 P2 from fixed classic 8-dir.
# Uses actual texture colors/designs: blue tights + snow leopard decal (decal library),
# crimson tights + black panther red-scratch decal, black tights + bronze tribal (P2 diffuse).
from PIL import Image, ImageFilter
import numpy as np, os, json, colorsys
from scipy import ndimage
BASE=os.path.expanduser('~/workspace/cape-pantera-attires-dec20')
SRC=BASE+'/fixed/classic-purple'; WH=BASE+'/source-wh'

def purple_mask(arr):
    r,g,b,al=[arr[:,:,i].astype(int) for i in range(4)]
    return (al>128)&(b>120)&(b>r)&(g<110)&(r>40)

def legs_of(pm):
    lab,n=ndimage.label(pm); comps=[]
    for i in range(1,n+1):
        ys,xs=np.where(lab==i)
        if len(ys)>3000 and 550<ys.mean()<1100: comps.append((xs.mean(),xs.min(),xs.max(),ys.min(),ys.max()))
    return sorted(comps)

FACTORS={'01-front':(0.42,0.42),'02-3q-front-right':(0.55,0.85),'03-side-right':(1.0,),
'04-3q-back-right':(0.55,0.85),'05-back':(0.42,0.42),'06-3q-back-left':(0.85,0.55),
'07-side-left':(1.0,),'08-3q-front-left':(0.85,0.55)}

def place_decal(base, dec, pm, name, height_frac=0.90):
    arr=np.array(base); region=ndimage.binary_fill_holes(pm)
    # expand region to leg silhouette rows
    comps=legs_of(pm); factors=FACTORS[name]
    if len(comps)==1: factors=(1.0,)
    for idx,(_,x0,x1,y0,y1) in enumerate(comps):
        f=factors[min(idx,len(factors)-1)]; legw,legh=x1-x0,y1-y0
        dh=int(legh*height_frac); dw=int(dh*dec.size[0]/dec.size[1])
        d=dec.resize((dw,dh),Image.LANCZOS)
        is_right=(idx==len(comps)-1 and len(comps)>1) or name=='07-side-left'
        if name=='03-side-right': is_right=False
        if is_right: d=d.transpose(Image.FLIP_LEFT_RIGHT)
        cx=(x0+x1)//2
        if len(comps)>1 and f<0.95:
            cx=int(x0+dw*(f-0.5)) if idx==0 else int(x1-dw*(f-0.5))
        if len(comps)==1: cx+=-int(legw*0.13) if name=='03-side-right' else int(legw*0.13)
        layer=Image.new('RGBA',base.size,(0,0,0,0))
        layer.alpha_composite(d,(cx-dw//2,y0+int(legh*0.09)))
        la=np.array(layer); la[~region,3]=0
        base.alpha_composite(Image.fromarray(la))
    return base

def hue_shift_purple(arr, pm, target_h, sat_scale=1.0, val_scale=1.0):
    # vectorized HSV shift for purple pixels preserving shading
    out=arr.copy(); rgb=arr[:,:,:3].astype(float)/255
    mx=rgb.max(axis=2); mn=rgb.min(axis=2); v=mx; s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    # build new rgb from target hue, scaled s/v (only where pm)
    h=np.full_like(v,target_h); ss=np.clip(s*sat_scale,0,1); vv=np.clip(v*val_scale,0,1)
    i=np.floor(h*6).astype(int)%6; f=h*6-np.floor(h*6)
    p=vv*(1-ss); q=vv*(1-f*ss); t=vv*(1-(1-f)*ss)
    conds=[i==0,i==1,i==2,i==3,i==4,i==5]
    r=np.select(conds,[vv,q,p,p,t,vv]); g=np.select(conds,[t,vv,vv,q,p,p]); b=np.select(conds,[p,p,t,vv,vv,q])
    new=(np.stack([r,g,b],axis=2)*255).astype(np.uint8)
    out[:,:,:3]=np.where(pm[:,:,None],new,out[:,:,:3])
    return out

# decals
snow=Image.open(f'{WH}/customization__decal-library__pantera__pantera-logo-snow-leopard-owner.png').convert('RGBA')
snow=snow.crop(snow.getchannel('A').getbbox()); snow.thumbnail((420,420))
print('snow decal',snow.size)
# bronze tribal from P2 lower diffuse: key bronze pixels
p2=Image.open(f'{WH}/roster__pantera__attires__p2__King_PantsLower_P2_D.png').convert('RGB')
pa=np.array(p2).astype(int)
bronze=(pa[:,:,0]>70)&(pa[:,:,0]>pa[:,:,2]*1.6)&(pa[:,:,1]>pa[:,:,2])
ys,xs=np.where(bronze); print('bronze bbox',xs.min(),ys.min(),xs.max(),ys.max(),bronze.sum())
lab,n=ndimage.label(bronze); sizes=ndimage.sum(bronze,lab,range(1,n+1))
bronze=np.isin(lab,[i+1 for i,sz in enumerate(sizes) if sz>60])
ys,xs=np.where(bronze)
bimg=np.zeros((512,512,4),dtype=np.uint8); bimg[:,:,:3]=(np.array(p2).astype(int)*1.6).clip(0,255).astype(np.uint8); bimg[:,:,3]=np.where(bronze,255,0)
tribal=Image.fromarray(bimg).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
tribal.save(BASE+'/zoom/p2-bronze-tribal.png'); print('tribal',tribal.size)

for attire in ['snow-leopard','crimson-rage','t7-p2-bronze']:
    os.makedirs(f'{BASE}/attires/{attire}',exist_ok=True)
    for fn in sorted(os.listdir(SRC)):
        if os.path.exists(f'{BASE}/attires/{attire}/{fn}') and os.path.getsize(f'{BASE}/attires/{attire}/{fn}')>10000: continue
        name=fn[:-4]
        im=Image.open(os.path.join(SRC,fn)).convert('RGBA'); arr=np.array(im); pm=purple_mask(arr)
        rgb0=arr[:,:,:3].astype(int)
        halo=(arr[:,:,3]>128)&(rgb0[:,:,2]>85)&(rgb0[:,:,2]>=rgb0[:,:,0]-5)&(rgb0[:,:,1]<rgb0[:,:,0])
        halo[:640]=False; halo[1030:]=False
        pm=pm| (halo & ndimage.binary_dilation(pm,iterations=40))
        if attire=='crimson-rage':
            out=hue_shift_purple(arr,pm,0.995,1.05,0.82)  # deep crimson-red tights, panther decal already on
            Image.fromarray(out).save(f'{BASE}/attires/{attire}/{fn}')
        elif attire=='snow-leopard':
            # remove black panther decal: repaint decal-dark pixels in thigh with blue gradient, then blue tights + snow decal
            out=arr.copy(); v=arr[:,:,:3].astype(float).max(axis=2)
            blue_rgb=np.stack([v*0.12,v*0.30,v*1.02],axis=2).clip(0,255).astype(np.uint8)
            out[:,:,:3]=np.where(pm[:,:,None],blue_rgb,out[:,:,:3])
            base=Image.fromarray(out)
            # cover old panther: dark pixels inside filled purple region -> nearest blue (row interp)
            oa=np.array(base); rgb=oa[:,:,:3].astype(int)
            region=ndimage.binary_fill_holes(pm)
            dark=(rgb.max(axis=2)<150)&region&(oa[:,:,3]>128)&(ndimage.distance_transform_edt(oa[:,:,3]>128)>3)
            blue=(rgb[:,:,2]>150)&(rgb[:,:,2]>rgb[:,:,0]+40)
            _,inds=ndimage.distance_transform_edt(~blue,return_indices=True)
            nearest=oa[inds[0],inds[1]]
            oa[:,:,:3]=np.where(dark[:,:,None],nearest[:,:,:3],oa[:,:,:3])
            base=Image.fromarray(oa)
            base=place_decal(base,snow,pm,name,height_frac=0.78)
            # white head + pink nose + white armbands/gloves: recolor black head region (y<300 dark) to white-gray, red gear to white
            ba=np.array(base); rgb=ba[:,:,:3].astype(int)
            head=np.zeros(pm.shape,bool); head[:290]=True
            darkhead=head&(rgb.max(axis=2)<120)&(ba[:,:,3]>128)
            # keep eyes/mouth: only large component
            lab,n=ndimage.label(darkhead)
            if n:
                sizes=ndimage.sum(darkhead,lab,range(1,n+1)); big=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s>800])
                shade=(rgb.max(axis=2).astype(float)/120*70+165).clip(165,240).astype(np.uint8)
                for c in range(3): ba[:,:,c]=np.where(big,shade,ba[:,:,c])
            red=(rgb[:,:,0]>110)&(rgb[:,:,0]>rgb[:,:,1]*1.8)&(rgb[:,:,2]<130)&(ba[:,:,3]>128)
            gear=red&(rgb[:,:,0]>150)&(rgb[:,:,1]<85); gear[620:]=False; gear[:300]=False
            for c in range(3): ba[:,:,c]=np.where(gear,225,ba[:,:,c])
            base=Image.fromarray(ba)
            base.save(f'{BASE}/attires/{attire}/{fn}')
        else:  # p2 bronze: black tights + bronze tribal, remove panther (dark on dark ok, cover with black)
            out=arr.copy(); rgb=arr[:,:,:3].astype(int)
            shade=(rgb.max(axis=2).astype(float)*0.16+14).clip(14,60).astype(np.uint8)
            for c in range(3): out[:,:,c]=np.where(pm,shade,out[:,:,c])
            # cover old black panther decal with tights shade
            oa=out; rgb2=oa[:,:,:3].astype(int); region=ndimage.binary_fill_holes(pm)
            dark=region&(oa[:,:,3]>128)&(ndimage.distance_transform_edt(oa[:,:,3]>128)>2)
            dark[:640]=False
            vv=rgb2.max(axis=2).astype(float)
            shade2=(vv*0.14+16).clip(16,58).astype(np.uint8)
            for c in range(3): oa[:,:,c]=np.where(dark,shade2,oa[:,:,c])
            base=Image.fromarray(oa)
            base=place_decal(base,tribal,pm,name,height_frac=0.92)
            base.save(f'{BASE}/attires/{attire}/{fn}')
    print(attire,'done')
