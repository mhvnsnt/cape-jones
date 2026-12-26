from PIL import Image, ImageFilter, ImageDraw
import os, json, hashlib, math
SRC=os.path.expanduser('~/workspace/cape-jones-rig/assets/drawn-pieces-8dir/3qBR')
OUT=os.path.expanduser('~/workspace/cape-jones-rig/assets/back-3q-rig/pieces')
def clean(im):
    im=im.convert('RGBA')
    # keep largest alpha component (removes contaminated hand under leg_near etc)
    import numpy as np
    a=np.array(im); mask=a[:,:,3]>20
    # BFS components via scipy if avail else flood
    try:
        from scipy import ndimage
        lab,n=ndimage.label(mask)
        if n>1:
            sizes=ndimage.sum(mask,lab,range(1,n+1)); keep=np.argmax(sizes)+1
            a[lab!=keep,3]=0
    except Exception as e: print('comp',e)
    im=Image.fromarray(a)
    # despill magenta fringe + erode alpha 1px
    a=np.array(im).astype(int)
    r,g,b,al=a[:,:,0],a[:,:,1],a[:,:,2],a[:,:,3]
    fringe=(((r>140)&(b>140))|((al<225)&(r>g+18)&(b>g+18)))&(g<r-18)&(g<b-18)&(al>0)
    a[fringe,3]=0
    im=Image.fromarray(a.astype('uint8'))
    alpha=im.split()[3].filter(ImageFilter.MinFilter(3))
    im.putalpha(alpha)
    bbox=im.split()[3].getbbox()
    return im.crop(bbox) if bbox else im

names=['head_cowl','torso','pelvis','cape','cape_collar','arm_near','arm_far','hand_near','hand_far','leg_near','leg_far','boots']
pieces={}
for n in names:
    im=clean(Image.open(f'{SRC}/{n}.png')); im.save(f'{OUT}/{n}.png'); pieces[n]=im; print(n,im.size)

# placements: name -> (x,y,scale_x,scale_y,rot)
P={
 'leg_far':(330,700,1.25,1.25,0),
 'arm_far':(200,330,1.2,1.2,0),
 'hand_far':(205,695,1.1,1.1,0),
 'pelvis':(320,610,1.5,1.5,0),
 'torso':(295,235,1.55,1.55,0),
 'leg_near':(475,715,1.32,1.32,0),
 'cape':(175,225,1.75,1.68,0),
 'head_cowl':(385,55,1.35,1.35,0),
 'arm_near':(555,265,1.35,1.35,0),
 'hand_near':(615,720,1.15,1.15,0),
 'boots':(340,1175,0.95,0.95,0),
 
}
ORDER=['leg_far','arm_far','hand_far','pelvis','torso','leg_near','cape','head_cowl','arm_near','hand_near','boots']
def render(pose=None,bg=(42,42,52,255),joints=False):
    pose=pose or {}
    canvas=Image.new('RGBA',(900,1400),bg)
    placed={}
    for n in ORDER:
        x,y,sx,sy,rot=P[n]; dx,dy,drot=pose.get(n,(0,0,0))
        im=pieces[n].resize((int(pieces[n].width*sx),int(pieces[n].height*sy)),Image.LANCZOS)
        if rot+drot: im=im.rotate(rot+drot,expand=True,resample=Image.BICUBIC)
        canvas.alpha_composite(im,(int(x+dx),int(y+dy))); placed[n]=(x+dx,y+dy,im.width,im.height)
    if joints:
        d=ImageDraw.Draw(canvas)
        J={'neck':(470,260),'shoulder_near':(625,305),'elbow_near':(645,505),'wrist_near':(635,745),'shoulder_far':(275,335),'elbow_far':(255,500),'wrist_far':(260,705),'waist':(465,665),'hip_near':(540,770),'knee_near':(545,1010),'hip_far':(405,765),'knee_far':(400,990),'cape_top':(465,250)}
        for k,(x,y) in J.items():
            d.ellipse([x-9,y-9,x+9,y+9],outline=(255,60,60),width=3); d.text((x+12,y-6),k,fill=(255,220,80))
    return canvas
render().convert('RGB').save(os.path.expanduser('~/workspace/cape-jones-rig/proof/back-3q-rig/neutral-pose.jpg'),quality=92)
render(joints=True).convert('RGB').save(os.path.expanduser('~/workspace/cape-jones-rig/proof/back-3q-rig/joints-overlay.jpg'),quality=92)
json.dump({'placements':P,'order':ORDER},open('/tmp/back3q.json','w'),indent=1)

# movement proof: rotate near arm/hand + cape sway + head, exact frames no crossfade
import subprocess, math
frames=os.path.expanduser('~/workspace/cape-jones-rig/proof/back-3q-rig/frames'); os.makedirs(frames,exist_ok=True)
for i in range(48):
    t=i/48*2*math.pi; s=math.sin(t)
    pose={'arm_near':(6*s,0,4*s),'hand_near':(10*s,2*abs(s),0),'cape':(4*s,0,0),'head_cowl':(2*s,0,0),'arm_far':(-4*s,0,0)}
    render(pose).convert('RGB').save(f'{frames}/f{i:03d}.jpg',quality=90)
subprocess.run(['ffmpeg','-y','-framerate','24','-i',f'{frames}/f%03d.jpg','-c:v','libx264','-pix_fmt','yuv420p',os.path.expanduser('~/workspace/cape-jones-rig/proof/back-3q-rig/movement-proof.mp4')],capture_output=True)
# manifest + gate
import hashlib
man={'name':'cape-jones-back-3q-rig','status':'CANDIDATE verdict owed NOT locked NOT owner-approved','law':'GOLDEN-RIG-METHOD-LAW drawn separate pieces, no partition/square/band/crossfade/computed assembly','reference':'approved back ff00ea81 + seated 3Q 9aeab9a0 + 360 keys; pieces assets/drawn-pieces-8dir/3qBR drawn separate, contamination component removed + magenta fringe despill flagged','canvas':[900,1400],'placements':P,'layer_order_back_to_front':ORDER,
'joints':{'neck':[470,260],'shoulder_near':[625,305],'elbow_near':[645,505],'wrist_near':[635,745],'shoulder_far':[275,335],'elbow_far':[255,500],'wrist_far':[260,705],'waist':[465,665],'hip_near':[540,770],'knee_near':[545,1010],'hip_far':[405,765],'knee_far':[400,990],'cape_top':[465,250]},
'defects':['far arm pointed top, far hand hidden behind cape','near thigh top square-ish','boots pair piece not separate swaps','arm pieces fused upper+forearm elbow ball, no separate elbow split','leg pieces fused thigh+shin knee ball','generation redraw blocked Dec26, reused drawn 3qBR pieces'],
'signature':'— Muse Cape (back 3Q rig lane)'}
for n in ORDER:
    p=f'{OUT}/{n}.png'; man.setdefault('pieces',{})[n]={'file':f'assets/back-3q-rig/pieces/{n}.png','sha256':hashlib.sha256(open(p,'rb').read()).hexdigest(),'size':list(pieces[n].size)}
# blocklist check
bl=json.load(open(os.path.expanduser('~/workspace/cape-jones-rig/assets/UNUSED-BLOCKLIST.json')))
hashes=set(bl if isinstance(bl,list) else bl.get('hashes',bl.get('unused',[])))
man['gate']={'blocklisted':[n for n in ORDER if man['pieces'][n]['sha256'] in hashes],'pieces':len(ORDER),'clean_alpha_corners':all(pieces[n].split()[3].getpixel((0,0))==0 for n in ORDER)}
json.dump(man,open(os.path.expanduser('~/workspace/cape-jones-rig/master/back-3q-rig/back-3q-rig.json'),'w'),indent=1)
print(man['gate'])
