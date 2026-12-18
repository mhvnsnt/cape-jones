# Proof renders from the exported GLB itself (what Savi and the world build get): stills + video frames.
import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy,math,os
from cj_common import reset,setup_render,camera,aim,still
glb,out,mode=sys.argv[-3],sys.argv[-2],sys.argv[-1]
os.makedirs(out,exist_ok=True)
reset(); bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.context.scene.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
eyes=bpy.data.objects['CapeJones_Eyes']; kb=eyes.data.shape_keys.key_blocks
sc=bpy.context.scene
def use(clip):
    a=bpy.data.actions[clip]; arm.animation_data.action=a
    if a.slots: arm.animation_data.action_slot=a.slots[0]
    return int(a.frame_range[1]-a.frame_range[0])+1
def blink(v): kb['blink_L'].value=v; kb['blink_R'].value=v
def blink_at(t):  # blink curve: closes over 3 frames, opens over 4, every ~2.6 s
    ph=t%78
    return 1.0 if 3<=ph<=4 else (ph/3 if ph<3 else (max(0,1-(ph-4)/4) if ph<8 else 0))
def res(w,h): sc.render.resolution_x=w; sc.render.resolution_y=h
if mode=='stills':
    setup_render(900,1200,48); cam=camera((0,3.2,1.0),(0,0,0.92),50)
    use('idle'); sc.frame_set(1); blink(0)
    for name,loc,tgt,lens in (('front',(0,3.4,1.0),(0,0,0.9),45),('three_quarter',(2.3,2.5,1.1),(0,0,0.9),45),
                              ('back_cape',(-1.2,-3.2,1.2),(0,0,0.85),45),('side',(3.4,0.1,1.0),(0,0,0.9),45)):
        aim(cam,loc,tgt); cam.data.lens=lens; still(f'{out}/still_{name}.png')
    res(900,900); aim(cam,(0.25,1.15,1.62),(0,0,1.58)); cam.data.lens=85
    for name,clip,f,bl in (('face_neutral','idle',1,0),('face_blink','idle',1,1),('face_talk','talk_gesture',None,0)):
        n=use(clip)
        if f is None:   # pick the frame where the jaw is most open
            best=(0,1)
            for fr in range(1,n+1):
                sc.frame_set(fr); q=arm.pose.bones['Jaw'].rotation_quaternion; ang=2*math.degrees(math.acos(min(1,abs(q.w))))
                best=max(best,(ang,fr))
            f=best[1]
        sc.frame_set(f); blink(bl); still(f'{out}/still_{name}.png')
    for clip in ('walk','run','wave'):
        n=use(clip); res(900,1200); aim(cam,(2.6,2.4,1.15),(0,0,0.92)); cam.data.lens=45; blink(0)
        sc.frame_set(n//3); still(f'{out}/still_{clip}.png')
else:
    # video: shots list (clip, frames, camera start, camera end, target, lens)
    W,H=960,540; setup_render(W,H,int(os.environ.get('CJ_SPP','12'))); cam=camera((0,3,1),(0,0,1),40)
    shots=[('walk',90,(2.8,2.6,1.2),(0.3,3.6,1.1),(0,0,0.95),40),
           ('run',75,(3.6,0.2,1.1),(3.0,-1.8,1.2),(0,0,0.9),40),
           ('talk_gesture',105,(0.9,2.9,1.35),(-0.6,3.0,1.35),(0,0,1.1),45),
           ('wave',75,(1.8,2.8,1.25),(2.4,2.2,1.25),(0,0,1.0),40),
           ('react_laugh',60,(0.6,3.0,1.35),(-0.4,3.0,1.35),(0,0,1.1),45)]
    i0,i1=int(os.environ.get('CJ_F0','0')),int(os.environ.get('CJ_F1','99999')); g=0
    for clip,nf,c0,c1,tgt,lens in shots:
        n=use(clip); cam.data.lens=lens
        for k in range(nf):
            if i0<=g<i1 and not os.path.exists(f'{out}/f{g:04d}.png'):
                u=k/(nf-1); s=u*u*(3-2*u)
                aim(cam,tuple(c0[j]+(c1[j]-c0[j])*s for j in range(3)),tgt)
                sc.frame_set(1+k%n); blink(blink_at(g+20)); still(f'{out}/f{g:04d}.png')
            g+=1
    print('total frames',g)
