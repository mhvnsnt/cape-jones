"""V26 proof: Cape Jones cape cloth (verlet bone-grid) on v25 King chain
grapple poses. Also fixes painter rainbow: v24/v25 render() passed
np.ascontiguousarray(cols[keep]).ctypes.data -- temporary freed before
raster() read it -> intermittent rainbow speckle (v25 749 f48 tile).
Here array references are held across the ctypes call. Muse Fringe."""
import ctypes,json,os,sys,time
import numpy as np
from PIL import Image,ImageDraw
V25=os.path.expanduser('~/workspace/cape-ep1-v25-dec27'); V24=os.path.expanduser('~/workspace/cape-ep1-v24-dec27')
V23=os.path.expanduser('~/workspace/cape-ep1-v23-dec27'); V26=os.path.expanduser('~/workspace/cape-ep1-v26-dec27')
sys.path.insert(0,V25); sys.path.insert(0,V26)
from wh_anim_applier import Rig,load_skeleton,pose_pair,fix_orientation,t7_pair_world
from cape_cloth import CapeCloth,body_capsules,cape_tris_subdivided,fast_patch
fast_patch()
PAN=os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/models/pantera.glb')
CAPE=os.path.expanduser('~/workspace/cape-fight-v2-dec19/cape/cape-jones-tripo-rigged-idlefix-collider-dec19.glb')
_lib=ctypes.CDLL(os.path.join(V24,'raster.so'))
_lib.raster.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
def render(parts,center,cam_dir,W=640,H=640,dist=3.2):
    cam=np.asarray(center,float)+np.asarray(cam_dir,float)*dist
    fwd=np.asarray(center,float)-cam; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,1,0]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
    img=np.tile(np.array([38,34,52],np.uint8),(H,W,1)).copy()
    all_t=np.concatenate([t for t,c in parts]); all_c=np.concatenate([c for t,c in parts])
    n=np.cross(all_t[:,1]-all_t[:,0],all_t[:,2]-all_t[:,0])
    ln=np.linalg.norm(n,axis=1); ln[ln==0]=1; n=n/ln[:,None]
    shade=0.5+0.5*np.abs(n@np.array([0.35,0.85,0.4]))
    cols=np.clip(all_c*shade[:,None],0,255).astype(np.uint8)
    rel=all_t-cam; cz=rel@fwd; cx=rel@right; cy=rel@up; focal=H*1.05
    sx=W/2+cx/np.maximum(cz,0.05)*focal; sy=H/2-cy/np.maximum(cz,0.05)*focal
    keep=cz.min(1)>0.2
    tris_arr=np.ascontiguousarray(np.stack([sx,sy,cz],-1)[keep].astype(np.float32))  # held
    cols_arr=np.ascontiguousarray(cols[keep])                                          # held (rainbow fix)
    _lib.raster(tris_arr.ctypes.data,cols_arr.ctypes.data,len(tris_arr),img.ctypes.data,W,H)
    pil=Image.fromarray(img); dr=ImageDraw.Draw(pil)
    for gx in np.arange(-2,2.01,0.5):
        pts=[]
        for gz in (-2,2):
            r=np.array([center[0]+gx,0,center[2]+gz])-cam
            pts.append((W/2+(r@right)/(r@fwd)*focal,H/2-(r@up)/(r@fwd)*focal))
        dr.line(pts,fill=(90,85,120))
    return pil
skel=load_skeleton(V25+'/king_skeleton.json'); pan,cape=Rig(PAN),Rig(CAPE); cloth=CapeCloth(cape)
CLIPS={}
def clip(n):
    if n not in CLIPS: CLIPS[n]=json.load(open(f'{V23}/rotsm_{n}.json'))
    return CLIPS[n]
def pose(a,b,f):
    ca,cb=clip(a),clip(b); m=pose_pair(skel,pan,cape,ca,cb,f)
    _,GA,_=t7_pair_world(skel,ca,f,cb['root_t'][0],m['scale']); _,GB,_=t7_pair_world(skel,cb,f,cb['root_t'][0],m['scale'])
    fix_orientation(pan,GA,m['atk']['targets'],m['wA']); fix_orientation(cape,GB,m['rec']['targets'],m['wB'])
    return m
def parts_cloth():
    cloth.apply_to_bones()
    return [pan.skinned_tris(),cape.skinned_tris(skip_meshes=(1,)),cape_tris_subdivided(cape,2)]
def sat(img):
    a=np.asarray(img).astype(int); return round(float(np.mean((a.max(2)-a.min(2))>100)),4)
def main():
    t0=time.time(); tiles=[]; metrics={}
    for a,b,fcap in [(741,742,32),(743,744,82),(745,746,65),(747,748,95),(749,750,48),(751,752,2)]:
        for f in range(fcap+1):
            m=pose(a,b,f)
            if f==0: cloth.reset()
            cloth.step(body_capsules(cape,pan),substeps=3)
        center=(m['wA']['Hips']+m['wB']['Hips'])/2; center[1]=0.85
        img=render(parts_cloth(),center,[1,0.18,0.12])
        tiles.append(img); metrics[f'{a}/{b} f{fcap}']={**cloth.metrics(),'sat_frac':sat(img)}
        print(a,b,fcap,metrics[f'{a}/{b} f{fcap}'],'t',round(time.time()-t0,1),flush=True)
        if (a,b)==(747,748):  # rigid vs cloth, back 3/4
            cloth_img=render(parts_cloth(),center,[-0.7,0.25,-0.7])
            pose(a,b,fcap)  # reset cape bones rigid (delta_pose reset)
            rigid_parts=[pan.skinned_tris(),cape.skinned_tris(skip_meshes=()),]
            # rigid cape subdivided too for fair texture
            rigid_parts=[pan.skinned_tris(),cape.skinned_tris(skip_meshes=(1,)),cape_tris_subdivided(cape,2)]
            rigid_img=render(rigid_parts,center,[-0.7,0.25,-0.7])
            metrics['747 rigid sat_frac']=sat(rigid_img); metrics['747 cloth back sat_frac']=sat(cloth_img)
    # rest drape tile
    cape.reset(); pan.reset(); cloth.reset()
    for _ in range(90): cloth.step(body_capsules(cape),substeps=3)
    cloth.apply_to_bones()
    rest_img=render([cape.skinned_tris(skip_meshes=(1,)),cape_tris_subdivided(cape,2)],[0,0.9,0],[0.45,0.15,1],dist=3.0)
    metrics['rest settle']={**cloth.metrics(),'sat_frac':sat(rest_img)}
    tiles += [rigid_img,cloth_img,rest_img]
    sheet=Image.new('RGB',(640*3,640*3))
    for i,t in enumerate(tiles): sheet.paste(t,((i%3)*640,(i//3)*640))
    sheet.save(V26+'/proof-v26.jpg',quality=90)
    json.dump(metrics,open(V26+'/metrics-v26.json','w'),indent=1)
    print(json.dumps(metrics,indent=1)); print('total',round(time.time()-t0,1))
if __name__=='__main__': main()
