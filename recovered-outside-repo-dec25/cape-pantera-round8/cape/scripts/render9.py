"""Round8 proof: C rasterizer, before=r7 final after=round8, video + sheet."""
import sys, os, json, subprocess, ctypes, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from skin import Model
from PIL import Image, ImageDraw, ImageFont
OUT='/home/hatch/workspace/cape-pantera-round8/cape'
lib=ctypes.CDLL('/home/hatch/workspace/cape-pantera-round8/cape/reports/raster.so')
lib.raster.argtypes=[ctypes.c_void_p]*2+[ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
LIGHT=np.array([0.45,0.75,-0.55]); LIGHT/=np.linalg.norm(LIGHT)
t0=time.time()
def prep(m):
    for d in m.meshes:
        d['pos32']=d['pos'].astype(np.float32); d['nor32']=d['nor'].astype(np.float32)
        d['W32']=d['W'].astype(np.float32); d['color32']=d['color'].astype(np.float32)
        d['targets32']=[t.astype(np.float32) for t in d['targets']]
    return m
m_new=prep(Model(OUT+'/cape-jones-tripo-rigged-round8.glb'))
m_old=prep(Model(OUT+'/reports/backup_pre_residual/cape-jones-tripo-rigged-round8-pre-residual.glb'))
print('loaded',round(time.time()-t0),flush=True)
def skin_fast(m,mi,JM32,weights):
    d=m.meshes[mi]; pos=d['pos32'].copy()
    if weights is not None and d['targets32']:
        for w,delta in zip(weights,d['targets32']):
            if abs(w)>1e-6: pos=pos+np.float32(w)*delta
    J,W,nor=d['J'],d['W32'],d['nor32']
    out=np.empty_like(pos); nout=np.empty_like(nor)
    for s0 in range(0,len(pos),16384):
        e=min(s0+16384,len(pos))
        M=np.einsum('nc,ncij->nij',W[s0:e],JM32[J[s0:e]])
        ph=np.concatenate([pos[s0:e],np.ones((e-s0,1),np.float32)],1)
        out[s0:e]=np.einsum('nij,nj->ni',M,ph)[:,:3]
        nout[s0:e]=np.einsum('nij,nj->ni',M[:,:3,:3],nor[s0:e])
    nout/=np.linalg.norm(nout,axis=1,keepdims=True)+1e-12
    return out,nout
def render(m,clip,t,cam,tgt=(0,0.95,0),W=440,H=508):
    world,mw=m.pose_at(clip,t)
    cam=np.array(cam,float); tgt=np.array(tgt,float)
    fwd=tgt-cam; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,1,0]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
    focal=(H/2)*42/12.0
    JM=m.joint_matrices(world).astype(np.float32)
    tris_list,cols_list=[],[]
    for node,mi in m.node_mesh.items():
        d=m.meshes[mi]; pos,nor=skin_fast(m,mi,JM,mw.get(node) if mw else None)
        rel=pos-cam; cz=rel@fwd; cx=rel@right; cy=rel@up; idx=d['idx']
        keep=cz[idx].min(1)>0.05
        if mi==0:
            p0,p1,p2=pos[idx[:,0]],pos[idx[:,1]],pos[idx[:,2]]
            fn=np.cross(p1-p0,p2-p0)
            keep&=np.einsum('ij,ij->i',fn,cam-(p0+p1+p2)/3)>0
        idx=idx[keep]
        sx=W/2+focal*cx/np.maximum(cz,1e-6); sy=H/2-focal*cy/np.maximum(cz,1e-6)
        shade=0.38+0.72*np.clip(nor@LIGHT,0,1)
        vcol=np.clip(d['color32']*shade[:,None].astype(np.float32),0,1)
        cols_list.append((vcol[idx].mean(1)*255).astype(np.uint8))
        tri=np.empty((len(idx),9),np.float32)
        for k in range(3):
            tri[:,3*k]=sx[idx[:,k]]; tri[:,3*k+1]=sy[idx[:,k]]; tri[:,3*k+2]=cz[idx[:,k]]
        tris_list.append(tri)
    gx=np.linspace(-1.2,1.2,25); gz=np.linspace(-1.6,1.6,33)
    pts=np.array([[[x,0.0,z] for x in gx] for z in gz])
    rel=pts-cam; cz=rel@fwd; cx=rel@right; cy=rel@up
    sx=W/2+focal*cx/np.maximum(cz,1e-6); sy=H/2-focal*cy/np.maximum(cz,1e-6)
    gtris,gcols=[],[]
    for i in range(len(gz)-1):
        for j in range(len(gx)-1):
            quad=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            if min(cz[q] for q in quad)<=0.05: continue
            base=92 if (i+j)%2==0 else 78
            for tq in (quad[:3],[quad[0],quad[2],quad[3]]):
                gtris.append([v for q in tq for v in (sx[q],sy[q],cz[q])]); gcols.append([base,base+3,base+8])
    tris_list.append(np.array(gtris,np.float32)); cols_list.append(np.array(gcols,np.uint8))
    tris=np.concatenate(tris_list); cols=np.concatenate(cols_list)
    img=np.empty((H,W,3),np.uint8); img[:]=(38,42,52)
    lib.raster(tris.ctypes.data,cols.ctypes.data,len(tris),img.ctypes.data,W,H)
    return Image.fromarray(img)
def label(img,text):
    d=ImageDraw.Draw(img); d.rectangle([0,img.height-26,img.width,img.height],fill=(10,10,14))
    d.text((8,img.height-22),text,fill=(255,255,255),font=FONT); return img
BACK=(1.7,1.35,2.9); SIDE=(3.1,1.2,0.3); FRONT=(1.2,1.3,-3.0); BACKCLOSE=(0.9,1.55,1.9)
os.makedirs(OUT+'/proof/frames',exist_ok=True)
frames=[]; segments=[]
def add(name,imgs):
    s=len(frames); frames.extend(imgs)
    segments.append({'label':name,'start':s,'end':len(frames)-1})
    print(name,len(imgs),'elapsed',round(time.time()-t0),flush=True)
add('walk_default_r7 back resid',[label(render(m_new,'walk_default_r7',fi/30,BACK),'walk_default_r7 BACK resid') for fi in range(0,33,2)])
add('walk_default_r7 side resid',[label(render(m_new,'walk_default_r7',fi/30,SIDE),'walk_default_r7 SIDE resid') for fi in range(0,33,2)])
add('idle clothsim back close resid',[label(render(m_new,'idle_r6_clothsim',fi/30,BACKCLOSE,(0,1.25,0)),'idle BACK CLOSE collar resid') for fi in range(0,90,3)])
add('talk back resid',[label(render(m_new,'talk_gesture_r7',fi/30,BACK),'talk BACK resid') for fi in range(0,120,3)])
add('talk back close resid',[label(render(m_new,'talk_gesture_r7',fi/30,BACKCLOSE,(0,1.25,0)),'talk BACK CLOSE resid') for fi in range(0,120,4)])
add('run back resid',[label(render(m_new,'run_r7',fi/30,BACK),'run BACK resid') for fi in range(0,24,2)])
add('wave back resid',[label(render(m_new,'wave_r7',fi/30,BACK),'wave BACK resid') for fi in range(0,120,4)])
add('campy walk back resid',[label(render(m_new,'campy walk',fi/30,BACK),'campy walk BACK resid') for fi in range(0,33,2)])
add('heroic back resid',[label(render(m_new,'stance_heroic_hands_on_hips_r7',fi/30,BACK),'heroic BACK resid') for fi in range(0,90,3)])
add('idle_default_r7 back resid',[label(render(m_new,'idle_default_r7',fi/30,BACK),'idle_default_r7 BACK resid') for fi in range(0,90,3)])
add('walk_default_r7 front resid',[label(render(m_new,'walk_default_r7',fi/30,FRONT),'walk_default_r7 FRONT resid') for fi in range(0,33,2)])
for i,img in enumerate(frames): img.save(f'{OUT}/proof/frames/f_{i:04d}.png')
json.dump(segments,open(OUT+'/proof/segments.json','w'),indent=1)
subprocess.run(['ffmpeg','-y','-framerate','6','-i',OUT+'/proof/frames/f_%04d.png',
 '-c:v','libx264','-pix_fmt','yuv420p','-crf','20',OUT+'/proof/cape-jones-round8-cape-proof.mp4'],
 check=True,capture_output=True)
print('video frames',len(frames),flush=True)
cells=[]
for clip,t,lab,cam,tgt in [
 ('walk_default_r7',0.5,'walk_r7 BEFORE r8pre',BACK,(0,0.95,0)),
 ('walk_default_r7',0.5,'walk_r7 AFTER resid',BACK,(0,0.95,0)),
 ('idle_r6_clothsim',1.0,'idle BEFORE r8pre',BACKCLOSE,(0,1.25,0)),
 ('idle_r6_clothsim',1.0,'idle AFTER resid',BACKCLOSE,(0,1.25,0)),
 ('talk_gesture_r7',1.9,'talk BEFORE r8pre',BACKCLOSE,(0,1.25,0)),
 ('talk_gesture_r7',1.9,'talk AFTER resid',BACKCLOSE,(0,1.25,0)),
 ('wave_r7',1.5,'wave BEFORE r8pre',BACK,(0,0.95,0)),
 ('wave_r7',1.5,'wave AFTER resid',BACK,(0,0.95,0)),
 ('idle_default_r7',1.0,'idle_r7 BEFORE',BACK,(0,0.95,0)),
 ('idle_default_r7',1.0,'idle_r7 AFTER resid',BACK,(0,0.95,0)),
 ('run_r7',0.4,'run AFTER resid',BACK,(0,0.95,0)),
 ('walk_default_r7',0.5,'walk_r7 FRONT resid',FRONT,(0,0.95,0)),
 ('campy walk',0.5,'campy BEFORE r8pre',BACK,(0,0.95,0)),
 ('campy walk',0.5,'campy AFTER resid',BACK,(0,0.95,0)),
 ('stance_heroic_hands_on_hips_r7',1.0,'heroic BEFORE r8pre',BACK,(0,0.95,0)),
 ('stance_heroic_hands_on_hips_r7',1.0,'heroic AFTER resid',BACK,(0,0.95,0)) ]:
    m=m_old if 'BEFORE' in lab else m_new
    cells.append(label(render(m,clip,t,cam,tgt,W=400,H=462),lab))
    print('cell',lab,round(time.time()-t0),flush=True)
sheet=Image.new('RGB',(400*4,462*4),(18,18,22))
for i,c in enumerate(cells): sheet.paste(c,((i%4)*400,(i//4)*462))
sheet.save(OUT+'/proof/contact_sheet.png')
print('done',round(time.time()-t0))
