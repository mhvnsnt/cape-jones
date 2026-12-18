# Re-skin the body. Tripo's auto weights tie upper-arm verts to the spine, forearm and hand (arms tear),
# and Blender bone-heat fails on this fused scan mesh (thumb weights on the upper arm). So: geometric skin.
#  1. distance from every vertex to every deform bone segment (Head extended to the crown, Hand to the knuckles)
#  2. candidate bones = nearest bone + its parent + its children (no cross-limb bleed)
#  3. Gaussian falloff on (d - dmin), 10 rounds of mesh-Laplacian smoothing restricted to the candidates, top 4, normalised
import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); out=sys.argv[-1]
arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']
# ---- the dark prop in his left hand was caught by the cape colour rule: move it back to the body
cape=bpy.data.objects['CapeJones_Cape']
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active=cape; cape.select_set(True)
cmw=cape.matrix_world
for p in cape.data.polygons: p.select = abs((cmw@p.center).x)>0.5
nsel=sum(p.select for p in cape.data.polygons)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
prop=[o for o in bpy.context.selected_objects if o!=cape][0]
for o in bpy.context.view_layer.objects: o.select_set(False)
prop.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active=body; bpy.ops.object.join()
print('hand prop faces moved to body',nsel)
# ---- refit the skeleton to the mesh. Tripo's joints sit ~10 cm above and behind the mesh arms.
# Joint positions: western-heart's refit landmarks for this exact model (docs/proof/2026-11-01/refit-batch/cape-jones/
# fit_landmarks.json, glTF space facing +Z, left=+X) -> Blender world (-x, z, y). Head raised to the skull base.
import json
from mathutils import Vector
LM={j['name']:Vector((-j['pos'][0],j['pos'][2],j['pos'][1])) for j in json.load(open('/home/user/work/data/wh_fit_landmarks.json'))['joints']}
LM['Head']=Vector((0.0,0.0,1.515))
ami=arm.matrix_world.inverted()
for o in bpy.context.view_layer.objects: o.select_set(False)
arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='EDIT')
eb=arm.data.edit_bones; moved=0
for b in eb:
    if b.name in LM: b.use_connect=False
for b in eb:
    if b.name in LM: b.head=ami@LM[b.name]; moved+=1
for b in eb:
    kids=[c for c in b.children if c.name in LM]
    main=[c for c in kids if c.name.replace('Left','').replace('Right','') in ('Spine','Spine1','Spine2','Neck','Head','Arm','ForeArm','Hand','Leg','Foot','ToeBase','HandMiddle1')] or kids
    if b.name=='Spine2': main=[eb['Neck']]
    if b.name in ('LeftHand','RightHand'): main=[eb[b.name+'Middle1']]
    if main and (main[0].head-b.head).length>0.005: b.tail=main[0].head
    elif b.parent:
        d=(b.head-b.parent.head).normalized(); b.tail=b.head+d*max(0.02,(b.parent.tail-b.parent.head).length*0.6)
    if b.name=='Head': b.tail=b.head+ (ami.to_3x3()@Vector((0,0,0.18)))
bpy.ops.object.mode_set(mode='OBJECT')
print('refit joints',moved)
AM=np.array(arm.matrix_world); bones=[b for b in arm.data.bones if b.use_deform]; names=[b.name for b in bones]; B=len(bones)
H=np.array([(AM@np.append(np.array(b.head_local),1))[:3] for b in bones]); T=np.array([(AM@np.append(np.array(b.tail_local),1))[:3] for b in bones])
ix={n:i for i,n in enumerate(names)}
def ext(n,to): T[ix[n]]=to
ext('Head',H[ix['Head']]+np.array([0,0.03,0.20]))
for s in ('Left','Right'):
    if s+'Hand' in ix: T[ix[s+'Hand']]=H[ix[s+'Hand']]+(H[ix[s+'Hand']]-H[ix[s+'ForeArm']])/np.linalg.norm(H[ix[s+'Hand']]-H[ix[s+'ForeArm']])*0.07
me=body.data; mw=np.array(body.matrix_world); n=len(me.vertices)
co=np.zeros(n*3); me.vertices.foreach_get('co',co); P=(np.c_[co.reshape(-1,3),np.ones(n)]@mw.T)[:,:3]
seg=T-H; L2=(seg**2).sum(1)+1e-12
D=np.zeros((n,B))
for j in range(B):
    t=np.clip(((P-H[j])@seg[j])/L2[j],0,1); D[:,j]=np.linalg.norm(P-(H[j]+t[:,None]*seg[j]),axis=1)
near=D.argmin(1)
allow=np.zeros((B,B),bool)
for b in bones:
    i=ix[b.name]; allow[i,i]=True
    if b.parent and b.parent.name in ix: allow[i,ix[b.parent.name]]=True
    for c in b.children:
        if c.name in ix: allow[i,ix[c.name]]=True
A=allow[near]
dmin=D.min(1,keepdims=True); W=np.exp(-((D-dmin)/0.018)**2)*A
W/=W.sum(1,keepdims=True)
ed=np.zeros(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
deg=np.bincount(ed.ravel(),minlength=n).astype(float)+1e-9
for it in range(10):
    S=np.zeros_like(W); np.add.at(S,ed[:,0],W[ed[:,1]]); np.add.at(S,ed[:,1],W[ed[:,0]])
    W=0.5*W+0.5*S/deg[:,None]; W*=A; W/=W.sum(1,keepdims=True)+1e-12
# keep top 4
o=np.argsort(-W,1); W2=np.zeros_like(W); r=np.arange(n)[:,None]; W2[r,o[:,:4]]=W[r,o[:,:4]]; W2[W2<0.01]=0; W=W2/W2.sum(1,keepdims=True)
body.vertex_groups.clear()
for j,nm in enumerate(names):
    g=body.vertex_groups.new(name=nm); idx=np.nonzero(W[:,j])[0]
    for k in idx: g.add([int(k)],float(W[k,j]),'REPLACE')
if not any(m.type=='ARMATURE' for m in body.modifiers):
    m=body.modifiers.new('Armature','ARMATURE'); m.object=arm
print('reskinned',n,'verts',B,'bones; verts per bone (top):',sorted([(int((W[:,j]>0).sum()),names[j]) for j in range(B)])[-8:])
bpy.ops.wm.save_as_mainfile(filepath=out)
