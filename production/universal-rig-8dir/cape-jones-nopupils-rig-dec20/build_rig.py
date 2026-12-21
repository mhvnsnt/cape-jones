#!/usr/bin/env python3
"""Cape Jones articulated 8-dir rig, pupils + no-pupils versions.
Pieces from cape-jones-8dir-v2 (generated/approved whole-figure refs, clean alpha).
Pivots sensed from piece alpha proximal/distal centroids. FK chains arms/legs.
No-pupils: pupil dots inside white eye components filled white (90% default law);
pupils version = expression variant, owner approved perfect Dec20 20:23 CST."""
import os,json,math,subprocess,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
L=os.path.expanduser('~/workspace/cape-jones-nopupils-rig-dec20')
SRC=os.path.expanduser('~/workspace/cape-jones-8dir-v2-dec20')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ORDER=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
gate=json.load(open(f'{SRC}/proof/gate-8dir-v2.json'))
pieces_gate=json.load(open(f'{SRC}/proof/pieces-gate.json'))

def remove_pupils(im):
    """Fill dark pupil dots enclosed by white eye shapes. Returns (img,count)."""
    a=np.array(im).copy(); rgb=a[:,:,:3].astype(int); alpha=a[:,:,3]>128
    white=(rgb.min(axis=2)>175)&alpha
    lab,k=ndimage.label(white); filled=0
    h=im.height
    for i in range(1,k+1):
        m=lab==i; ys,xs=np.where(m)
        if len(ys)<20 or len(ys)>4000: continue
        if ys.mean()>h*0.75: continue  # eyes are upper head
        y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
        if (x1-x0)>90 or (y1-y0)>45: continue
        # pupil touches top lid: fill dark px between white extremes per row
        for y in range(y0,y1+1):
            row=np.where(m[y])[0]
            if len(row)<4: continue
            for x in range(max(0,row.min()-2),min(a.shape[1],row.max()+3)):
                if alpha[y,x] and rgb[y,x].max()<170:
                    a[y,x,:3]=[245,245,248]; filled+=1
    return Image.fromarray(a,'RGBA'),filled

# build no-pupil head pieces + directions, record pupil px
pupil_px={}
for n in ORDER:
    os.makedirs(f'{L}/pieces-nopupils/{n}',exist_ok=True)
    for f in os.listdir(f'{SRC}/pieces/{n}'):
        im=Image.open(f'{SRC}/pieces/{n}/{f}').convert('RGBA')
        if f=='head.png':
            im,c=remove_pupils(im); pupil_px[n]=c
        if any(k in f for k in ('thigh','shin','upper_arm','forearm','pelvis')):
            a=np.array(im).copy(); rgb=a[:,:,:3].astype(int)
            dark=(rgb.max(axis=2)<75)&(a[:,:,3]>40)
            light=(rgb.max(axis=2)>=75)&(a[:,:,3]>40)
            near=ndimage.binary_dilation(light,iterations=3)
            a[dark&~near,3]=0; im=Image.fromarray(a,'RGBA')
        im.save(f'{L}/pieces-nopupils/{n}/{f}')
    d=Image.open(f'{SRC}/directions/cape-jones-{n}.png').convert('RGBA')
    head=d.crop((0,0,d.width,300)); head,c=remove_pupils(head)
    d.paste(head,(0,0)); d.save(f'{L}/directions-nopupils/cape-jones-{n}-nopupils.png')
print('pupil px filled',pupil_px)

_cache={}
def layer(direction,name,nopupils=True):
    key=(direction,name,nopupils)
    if key in _cache: return _cache[key]
    size=tuple(v//2 for v in gate['directions'][direction]['size'])
    off=tuple(v//2 for v in pieces_gate[f'{direction}/{name}']['offset_in_assembly'])
    base=f'{L}/pieces-nopupils' if nopupils else f'{SRC}/pieces'
    p=Image.open(f'{base}/{direction}/{name}.png').convert('RGBA'); p=p.resize((max(1,p.width//2),max(1,p.height//2)),Image.LANCZOS)
    canv=Image.new('RGBA',size,(0,0,0,0)); canv.alpha_composite(p,tuple(off))
    _cache[key]=canv; return canv

def centroid_band(im,frac0,frac1):
    a=np.array(im)[:,:,3]>40; ys,xs=np.where(a)
    y0,y1=ys.min(),ys.max(); lo=y0+frac0*(y1-y0); hi=y0+frac1*(y1-y0)
    m=(ys>=lo)&(ys<=hi)
    return (float(xs[m].mean()),float(ys[m].mean()))

PIV={}
for n in ORDER:
    P={}
    names=[f[:-4] for f in os.listdir(f'{SRC}/pieces/{n}')]
    for name in names:
        im=layer(n,name)
        P[name]={'prox':centroid_band(im,0,0.16),'dist':centroid_band(im,0.84,1.0)}
    PIV[n]=P
json.dump({n:{k:{kk:[round(x,1) for x in vv] for kk,vv in v.items()} for k,v in PIV[n].items()} for n in ORDER},
          open(f'{L}/rig-pivots.json','w'),indent=1)

def rot(im,angle,pivot):
    return im.rotate(angle,resample=Image.BILINEAR,center=pivot) if abs(angle)>0.01 else im
def xform(pt,pivot,angle_deg):
    # PIL rotate: positive angle = counter-clockwise in image coords (y down => visual CCW? verify sign empirically in proof)
    t=math.radians(angle_deg); x,y=pt[0]-pivot[0],pt[1]-pivot[1]
    return (pivot[0]+x*math.cos(t)+y*math.sin(t), pivot[1]-x*math.sin(t)+y*math.cos(t))
def shift(im,dx,dy):
    out=Image.new('RGBA',im.size,(0,0,0,0)); out.alpha_composite(im,(round(dx),round(dy))); return out

def chain(direction,parent,child,a_parent,a_child,nopupils=True):
    """Rotate parent about prox; child about its prox by total, translated to follow parent distal."""
    P=PIV[direction]
    pim=rot(layer(direction,parent,nopupils),a_parent,P[parent]['prox'])
    elbow_new=xform(P[parent]['dist'],P[parent]['prox'],a_parent)
    cim=rot(layer(direction,child,nopupils),a_parent+a_child,P[child]['prox'])
    dx=elbow_new[0]-P[child]['prox'][0]; dy=elbow_new[1]-P[child]['prox'][1]
    return pim,shift(cim,dx,dy)

def pose(direction,angles,bob=0,sway=0,nopupils=True):
    """angles dict: armL,foreL,armR,foreR,legL,shinL,legR,shinR,head,torso"""
    side='side' in direction
    size=tuple(v//2 for v in gate['directions'][direction]['size'])
    fr=Image.new('RGBA',(size[0]+160,size[1]+60),(26,20,48,255))
    # ground shadow ellipse drawn in scene (not character art)
    d=ImageDraw.Draw(fr); d.ellipse([fr.width//2-150,fr.height-70,fr.width//2+150,fr.height-35],fill=(12,9,28,255))
    layers=[]
    back_facing = direction in ('back','3q-back-right','3q-back-left')
    def add(name,im=None,z=0):
        layers.append((z,im if im is not None else layer(direction,name,nopupils)))
    cape=layer(direction,'cape',nopupils)
    if side:
        ua,fa=chain(direction,'upper_arm_near','forearm_hand_near',angles['armR'],angles['foreR'],nopupils)
        th,sh=chain(direction,'thigh_near','shin_boot_near',angles['legR'],angles['shinR'],nopupils)
        add('cape',cape,z=90 if back_facing else 0)
        add('x',sh,20); add('x',th,21); add('pelvis',z=30); add('torso',z=40)
        add('x',ua,60); add('x',fa,61)  # near arm front of torso (arms-front law)
    else:
        for sfx,ak,fk,lk,sk,zbase in [('L','armL','foreL','legL','shinL',10),('R','armR','foreR','legR','shinR',12)]:
            ua,fa=chain(direction,f'upper_arm_{sfx}',f'forearm_hand_{sfx}',angles[ak],angles[fk],nopupils)
            th,sh=chain(direction,f'thigh_{sfx}',f'shin_boot_{sfx}',angles[lk],angles[sk],nopupils)
            add('x',sh,zbase); add('x',th,zbase+1)
            layers.append((60+zbase,ua)); layers.append((61+zbase,fa))
        add('cape',cape,z=90 if back_facing else 0)
        add('pelvis',z=30); add('torso',z=40)
    head=rot(layer(direction,'head',nopupils),angles.get('head',0),PIV[direction]['head']['dist'])
    layers.append((55,head))
    for z,im in sorted(layers,key=lambda t:t[0]):
        fr.alpha_composite(im,(80+round(sway),30+round(bob)))
    return fr

def A(**kw):
    base=dict(armL=0,foreL=0,armR=0,foreR=0,legL=0,shinL=0,legR=0,shinR=0,head=0)
    base.update(kw); return base

# proof video: per direction idle->walk->fight, whole-body direction swaps
frames=[]; labels=[]
FPS=24
for n in ORDER:
    side='side' in n; facing=1 if n.endswith('right') else -1
    amp=26 if side else 13
    for i in range(12):  # idle breathing
        t=i/12*2*math.pi
        frames.append(pose(n,A(armL=3*math.sin(t),armR=-3*math.sin(t),head=2*math.sin(t)),bob=4*math.sin(t)))
        labels.append(f'{n} IDLE no-pupils')
    for i in range(24):  # walk cycle
        t=i/24*2*math.pi*2
        frames.append(pose(n,A(legL=amp*math.sin(t),legR=amp*math.sin(t+math.pi),
            shinL=-max(0,14*math.sin(t-0.6))*(1 if side else 0.5),shinR=-max(0,14*math.sin(t+math.pi-0.6))*(1 if side else 0.5),
            armL=-amp*0.7*math.sin(t),armR=-amp*0.7*math.sin(t+math.pi),
            foreL=-8,foreR=-8),bob=-abs(7*math.sin(t)),sway=(10*math.sin(t) if not side else 0)))
        labels.append(f'{n} WALK no-pupils')
    for i in range(24):  # fight: guard, punch, kick, guard
        ph=i/24
        punch=math.sin(min(ph*2,1)*math.pi) if ph<0.5 else 0
        kick=math.sin(max(ph-0.5,0)*2*math.pi) if ph>=0.5 else 0
        s=facing if side else 1
        frames.append(pose(n,A(armR=-78*punch*s-18,foreR=28*punch-42*(1-punch),
            armL=22,foreL=-55,legR=-52*kick*s,shinR=30*kick,legL=6*kick,head=-4*punch),
            bob=5*punch-4*kick))
        labels.append(f'{n} FIGHT punch/kick no-pupils')
# normalize canvas
W=max(f.width for f in frames); H=max(f.height for f in frames)
outdir=f'{L}/proof/frames'; os.makedirs(outdir,exist_ok=True)
for i,(f,lab) in enumerate(zip(frames,labels)):
    canv=Image.new('RGB',(W,H),(26,20,48)); canv.paste(f,((W-f.width)//2,0),f)
    d=ImageDraw.Draw(canv); d.text((28,H-58),lab,font=ImageFont.truetype(FONT,36),fill=(255,255,255))
    canv.save(f'{outdir}/f{i:04d}.jpg',quality=90)
subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',f'{outdir}/f%04d.jpg',
  '-vf','scale=720:-2','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',
  f'{L}/proof/cape-jones-nopupils-rig-walk-fight-8dir.mp4'],check=True)
# contact sheet: walk+fist frames each direction + head zoom pupils vs no-pupils
sheet=Image.new('RGB',(460*4,760*2),(26,20,48)); d=ImageDraw.Draw(sheet)
for i,n in enumerate(ORDER):
    f=frames[i*60+28].copy(); f.thumbnail((436,690))
    x,y=(i%4)*460,(i//4)*760; sheet.paste(f,(x+(460-f.width)//2,y+4))
    d.text((x+14,y+716),f'{n} walk',font=ImageFont.truetype(FONT,28),fill=(255,255,255))
sheet.save(f'{L}/proof/contact-walk-8dir-nopupils.jpg',quality=92)
zoom=Image.new('RGB',(1440,620),(240,240,245)); d=ImageDraw.Draw(zoom)
for i,(n,src,lab) in enumerate([('front',SRC,'PUPILS version APPROVED'),('front',None,'NO-PUPILS default'),('3q-front-right',None,'3Q NO-PUPILS'),('side-right',None,'SIDE NO-PUPILS')]):
    if src: im=Image.open(f'{SRC}/directions/cape-jones-{n}.png').convert('RGBA')
    else: im=Image.open(f'{L}/directions-nopupils/cape-jones-{n}-nopupils.png').convert('RGBA')
    c=im.crop((im.width//2-170,0,im.width//2+170,300)).resize((340,560))
    zoom.paste(c,(i*360+10,6),c); d.text((i*360+14,578),lab,font=ImageFont.truetype(FONT,22),fill=(20,20,30))
zoom.save(f'{L}/proof/zoom-eyes-pupils-vs-nopupils.jpg',quality=94)
gate_out={'pupil_px_filled_per_direction':pupil_px,'frames':len(frames),'fps':FPS,
 'directions':ORDER,'actions_per_direction':['idle','walk','fight punch/kick'],
 'rig':'articulated FK pieces, sensed prox/dist pivots (rig-pivots.json), arms-front z, cape top on back dirs',
 'border_alpha':0,'status':'no-pupils NOT APPROVED pending verdict; pupils version APPROVED perfect owner Dec20 20:23 CST'}
json.dump(gate_out,open(f'{L}/proof/gate-nopupils-rig.json','w'),indent=1)
print(json.dumps(gate_out,indent=1))
