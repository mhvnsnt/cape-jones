# Shoulder helper bones (Dec 18, after Marq's coordinator saw the chest/shoulder squash on high arm raises).
# Linear blend skinning collapses the deltoid, armpit and upper chest when the upper arm swings far from its
# T-pose rest. Standard fix (as in UE/2K-style rigs): a helper bone at the shoulder joint that follows the upper
# arm at half rotation. Skin near the joint rides the helper, so the joint bends over two half-steps instead of
# one hard crease. The helper's keys are baked into every clip, so any glTF player gets them with no drivers.
import bpy,sys,numpy as np
from mathutils import Quaternion
inp,out=sys.argv[-2],sys.argv[-1]
RAD=float(__import__('os').environ.get('CJ_HELPER_RAD','0.14')); SHARE=float(__import__('os').environ.get('CJ_HELPER_SHARE','0.55'))
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']; me=body.data; n=len(me.vertices)
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); eb=arm.data.edit_bones
for s in ('Left','Right'):
    a=eb[s+'Arm']; h=eb.get(s+'ShoulderHelper') or eb.new(s+'ShoulderHelper')
    h.head=a.head.copy(); h.tail=a.head+(a.tail-a.head)*0.5; h.roll=a.roll; h.parent=eb[s+'Shoulder']; h.use_deform=True; h.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT')
for s in ('Left','Right'): arm.pose.bones[s+'ShoulderHelper'].rotation_mode='QUATERNION'
# --- weights: near the joint, move a share of Arm + Shoulder (+ half the Spine2) weight to the helper
AM=np.array(arm.matrix_world); MW=np.array(body.matrix_world)
co=np.zeros(n*3); me.vertices.foreach_get('co',co); P=(np.c_[co.reshape(-1,3),np.ones(n)]@MW.T)[:,:3]
ed=np.zeros(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); deg=np.bincount(ed.ravel(),minlength=n)+1e-9
gi={g.name:g.index for g in body.vertex_groups}
def wget(name):
    w=np.zeros(n); i=gi.get(name)
    if i is None: return w
    for v in me.vertices:
        for g in v.groups:
            if g.group==i: w[v.index]=g.weight
    return w
names=[g.name for g in body.vertex_groups]; W={nm:wget(nm) for nm in names}
report={}
for s in ('Left','Right'):
    J=(AM@np.append(np.array(arm.data.bones[s+'Arm'].head_local),1))[:3]
    d=np.linalg.norm(P-J,axis=1); z=np.clip(1-d/RAD,0,1); z=z*z*(3-2*z)
    take={s+'Arm':1.0,s+'Shoulder':1.0,'Spine2':0.5}
    pool=sum(W.get(k,np.zeros(n))*f for k,f in take.items())
    h=z*SHARE*pool
    for it in range(6):  # smooth the helper share along the surface
        S=np.zeros(n); np.add.at(S,ed[:,0],h[ed[:,1]]); np.add.at(S,ed[:,1],h[ed[:,0]]); h=0.5*h+0.5*S/deg
    h=np.minimum(h,pool*0.95)
    for k,f in take.items():
        if k in W: W[k]=W[k]-h*(W[k]*f/np.maximum(pool,1e-9))
    W[s+'ShoulderHelper']=h; report[s]={'verts':int((h>0.01).sum()),'max':round(float(h.max()),3)}
# renormalise, keep top 4
nms=list(W); M=np.stack([np.maximum(W[k],0) for k in nms],1)
o=np.argsort(-M,1); r=np.arange(n)[:,None]; M2=np.zeros_like(M); M2[r,o[:,:4]]=M[r,o[:,:4]]; M2[M2<0.01]=0
jaw=W.get('Jaw',np.zeros(n)); tot=M2.sum(1,keepdims=True)
M2=np.where(tot>0,M2/np.maximum(tot,1e-9),0)*np.maximum(tot,0).clip(max=1)/np.maximum(tot,1e-9).clip(max=1)
M2=M2/np.maximum(M2.sum(1,keepdims=True),1e-9)*M.sum(1,keepdims=True).clip(max=1)
for j,nm in enumerate(nms):
    g=body.vertex_groups.get(nm) or body.vertex_groups.new(name=nm)
    g.remove(list(range(n)))
    idx=np.nonzero(M2[:,j])[0]
    for k in idx: g.add([int(k)],float(M2[k,j]),'REPLACE')
# --- bake helper keys: helper = slerp(identity, upper-arm local rotation, 0.5)
sc=bpy.context.scene
for a in bpy.data.actions:
    arm.animation_data.action=a
    if a.slots: arm.animation_data.action_slot=a.slots[0]
    f0,f1=int(a.frame_range[0]),int(a.frame_range[1])
    for f in range(f0,f1+1):
        sc.frame_set(f)
        for s in ('Left','Right'):
            q=arm.pose.bones[s+'Arm'].rotation_quaternion.copy(); hb=arm.pose.bones[s+'ShoulderHelper']
            hb.rotation_quaternion=Quaternion((1,0,0,0)).slerp(q,0.5); hb.keyframe_insert('rotation_quaternion',frame=f,group=s+'ShoulderHelper')
print('helpers',report)
bpy.ops.wm.save_as_mainfile(filepath=out)
