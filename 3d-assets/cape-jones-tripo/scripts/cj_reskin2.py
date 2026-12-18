# Re-skin v2 (Dec 18, after the tear gate caught 1.2% of body edges stretching >2.5x in idle).
# v1 masked each vertex to "nearest bone + parent + children", so where the nearest bone changed
# (chest: Spine vs RightShoulder) the two masks didn't overlap and weights jumped -> seams tore.
# v2: soft candidates by skeleton-graph distance (<=2 hops, 1 for fingers), wider Gaussian,
# 25 rounds of unmasked edge smoothing, final mask <=3 hops, top 4. Keeps the face rig's Jaw share.
import bpy,sys,numpy as np
inp,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']; me=body.data; n=len(me.vertices)
bones=[b for b in arm.data.bones if b.use_deform and b.name!='Jaw' and not b.name.startswith('cape_')]
names=[b.name for b in bones]; B=len(bones); ix={nm:i for i,nm in enumerate(names)}
# Tripo fused the inner arm to the torso side (A-pose elbows touch the waist) and some fingers together.
# Cut every edge whose two ends are nearest to bones 4+ hops apart (arm vs belly, hand vs thigh, finger vs finger; the armpit is 3 and stays joined) in the skeleton, so the arm can leave the body.
def nearest_bone_per_vertex():
    AM=np.array(arm.matrix_world); mw=np.array(body.matrix_world); m=len(me.vertices)
    co=np.zeros(m*3); me.vertices.foreach_get('co',co); P=(np.c_[co.reshape(-1,3),np.ones(m)]@mw.T)[:,:3]
    Hh=np.array([(AM@np.append(np.array(b.head_local),1))[:3] for b in bones]); Tt=np.array([(AM@np.append(np.array(b.tail_local),1))[:3] for b in bones])
    sg=Tt-Hh; l2=(sg**2).sum(1)+1e-12; Dd=np.zeros((m,B))
    for j in range(B):
        t=np.clip(((P-Hh[j])@sg[j])/l2[j],0,1); Dd[:,j]=np.linalg.norm(P-(Hh[j]+t[:,None]*sg[j]),axis=1)
    return Dd.argmin(1)
GG=np.full((B,B),99)
for i in range(B): GG[i,i]=0
for b in bones:
    if b.parent and b.parent.name in ix: GG[ix[b.name],ix[b.parent.name]]=GG[ix[b.parent.name],ix[b.name]]=1
for k in range(B): GG=np.minimum(GG,GG[:,k:k+1]+GG[k:k+1,:])
import bmesh
nb=nearest_bone_per_vertex(); bm=bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
cut=[e for e in bm.edges if GG[nb[e.verts[0].index],nb[e.verts[1].index]]>=4]
print('cutting fused edges:',len(cut)); bmesh.ops.split_edges(bm,edges=cut); bm.to_mesh(me); bm.free(); me.update(); n=len(me.vertices)
# old jaw share
jg=body.vertex_groups.get('Jaw'); jaw=np.zeros(n)
if jg:
    for v in me.vertices:
        for g in v.groups:
            if g.group==jg.index: jaw[v.index]=g.weight
# graph distance between bones
G=np.full((B,B),99)
for i in range(B): G[i,i]=0
for b in bones:
    if b.parent and b.parent.name in ix: G[ix[b.name],ix[b.parent.name]]=G[ix[b.parent.name],ix[b.name]]=1
for k in range(B): G=np.minimum(G,G[:,k:k+1]+G[k:k+1,:])
AM=np.array(arm.matrix_world)
H=np.array([(AM@np.append(np.array(b.head_local),1))[:3] for b in bones]); T=np.array([(AM@np.append(np.array(b.tail_local),1))[:3] for b in bones])
H[ix['Head']]=H[ix['Head']]; T[ix['Head']]=H[ix['Head']]+np.array([0,0.03,0.20])
for s in ('Left','Right'):
    d=H[ix[s+'Hand']]-H[ix[s+'ForeArm']]; T[ix[s+'Hand']]=H[ix[s+'Hand']]+d/np.linalg.norm(d)*0.07
mw=np.array(body.matrix_world); co=np.zeros(n*3); me.vertices.foreach_get('co',co); P=(np.c_[co.reshape(-1,3),np.ones(n)]@mw.T)[:,:3]
seg=T-H; L2=(seg**2).sum(1)+1e-12; D=np.zeros((n,B))
for j in range(B):
    t=np.clip(((P-H[j])@seg[j])/L2[j],0,1); D[:,j]=np.linalg.norm(P-(H[j]+t[:,None]*seg[j]),axis=1)
near=D.argmin(1); finger=np.array(['Hand' in nm and nm not in ('LeftHand','RightHand') for nm in names])
rad=np.where(finger[near],1,2)
A=G[near]<=rad[:,None]
dmin=D.min(1,keepdims=True); W=np.exp(-((D-dmin)/0.025)**2)*A; W/=W.sum(1,keepdims=True)
ed=np.zeros(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
deg=np.bincount(ed.ravel(),minlength=n).astype(float)+1e-9
for it in range(25):
    S=np.zeros_like(W); np.add.at(S,ed[:,0],W[ed[:,1]]); np.add.at(S,ed[:,1],W[ed[:,0]]); W=0.5*W+0.5*S/deg[:,None]
W*=(G[near]<=3); W/=W.sum(1,keepdims=True)+1e-12
o=np.argsort(-W,1); W2=np.zeros_like(W); r=np.arange(n)[:,None]; W2[r,o[:,:4]]=W[r,o[:,:4]]; W2[W2<0.01]=0; W=W2/W2.sum(1,keepdims=True)
# the face rides the Head only (a Neck share pulled the upper lip off the jaw's lower lip)
hz=np.clip((P[:,2]-1.45)/0.05,0,1); hz=hz*hz*(3-2*hz)*(np.abs(P[:,0])<0.16)
Hd=np.zeros(B); Hd[ix['Head']]=1; W=W*(1-hz)[:,None]+hz[:,None]*Hd[None,:]
W*= (1-jaw)[:,None]
for g in list(body.vertex_groups):
    if g.name in ix: body.vertex_groups.remove(g)
for j,nm in enumerate(names):
    g=body.vertex_groups.new(name=nm); idx=np.nonzero(W[:,j])[0]
    for k in idx: g.add([int(k)],float(W[k,j]),'REPLACE')
J=np.abs(W[ed[:,0]]-W[ed[:,1]]).sum(1); print('weight jumps >1.0:',int((J>1).sum()),'>0.5:',int((J>0.5).sum()))
bpy.ops.wm.save_as_mainfile(filepath=out)
