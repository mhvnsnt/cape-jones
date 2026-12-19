import numpy as np, json, os
from PIL import Image, ImageFilter
from scipy import ndimage
root=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19")
im=np.array(Image.open(root+"/sheets/fla-front-1024.png").convert("RGB")).astype(float)
lab=np.load(root+"/labels.npy")
names={1:"head",2:"head_closed",3:"head_laugh",4:"neck",10:"torso",11:"pelvis",
8:"upper_arm_R",6:"upper_arm_L",7:"forearm_R",9:"forearm_L",
28:"hand_fist_R",30:"hand_fist_L",21:"hand_open_R",22:"hand_open_L",
23:"hand_grab_R",24:"hand_grab_L",17:"thigh_R",18:"thigh_L",19:"shin_R",20:"shin_L",
38:"boot_R",39:"boot_L",40:"hand_point"}
# grey pivot dots inpaint globally
mx=im.max(axis=2); mn=im.min(axis=2)
grey=(mx-mn<28)&(mn>75)&(mn<205)
# only small components
gl,gn=ndimage.label(grey)
objs=ndimage.find_objects(gl)
dotmask=np.zeros(grey.shape,bool)
for i,sl in enumerate(objs,1):
    h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
    area=int((gl[sl]==i).sum())
    if 15<area<400 and w<26 and h<26:
        dotmask[sl]|=(gl[sl]==i)
dotmask=ndimage.binary_dilation(dotmask,iterations=7)
print("dot px",int(dotmask.sum()))
# inpaint dots from nearest non-dot
_,inds=ndimage.distance_transform_edt(dotmask,return_indices=True)
im2=im.copy(); im2[dotmask]=im[tuple(inds[:,dotmask])] if False else im[inds[0][dotmask],inds[1][dotmask]]
meta={}
for cid,name in names.items():
    mask=lab==cid
    ys,xs=np.where(mask)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    pad=28
    crop=np.zeros((y1-y0+1+2*pad,x1-x0+1+2*pad,4),np.uint8)
    m=mask[y0:y1+1,x0:x1+1]
    col=im2[y0:y1+1,x0:x1+1]
    # alpha feather: distance inside
    dist=ndimage.distance_transform_edt(m)
    alpha=np.clip(dist/1.6,0,1)*255
    # decontaminate white fringe
    a=alpha[...,None]/255.0
    col=np.clip((col-(1-a)*255)/np.maximum(a,0.15),0,255)
    crop[pad:pad+m.shape[0],pad:pad+m.shape[1],:3]=col.astype(np.uint8)
    crop[pad:pad+m.shape[0],pad:pad+m.shape[1],3]=alpha.astype(np.uint8)
    Image.fromarray(crop).save(f"{root}/pieces/{name}.png")
    meta[name]=dict(sheet_bbox=[int(x0),int(y0),int(x1),int(y1)],size=[int(crop.shape[1]),int(crop.shape[0])],pad=pad)
    print(name,crop.shape)
json.dump(meta,open(root+"/pieces/meta.json","w"),indent=1)
