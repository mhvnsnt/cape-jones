# Measure shoulder/chest squash at high arm raises on a GLB.
# For each clip, frames where an upper arm points above horizontal by > ELEV deg; in a sphere of R m around
# that shoulder joint (rest pose), report the fraction of triangles whose area shrank below RATIO of rest,
# and the region's area loss (sum area posed / sum area rest).
import bpy,sys,json,math,numpy as np
glb,out=sys.argv[-2],sys.argv[-1]
ELEV,R,RATIO=30.0,0.16,0.5
if glb.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=glb)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
sc=bpy.context.scene; arm=[o for o in sc.objects if o.type=='ARMATURE'][0]
body=[o for o in sc.objects if o.name=='CapeJones_Body'][0]; dg=bpy.context.evaluated_depsgraph_get()
MW=np.array(body.matrix_world)
def mesh():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); m.calc_loop_triangles()
    c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); c=(np.c_[c.reshape(-1,3),np.ones(len(m.vertices))]@MW.T)[:,:3]
    t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); ev.to_mesh_clear(); return c,t.reshape(-1,3)
def area(c,t): return 0.5*np.linalg.norm(np.cross(c[t[:,1]]-c[t[:,0]],c[t[:,2]]-c[t[:,0]]),axis=1)
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); c0,T=mesh(); A0=area(c0,T)+1e-12
AW=arm.matrix_world
reg={}
for s in ('Left','Right'):
    j=np.array(AW@arm.data.bones[s+'Arm'].head_local)
    cen=c0[T].mean(1); reg[s]=np.linalg.norm(cen-j,axis=1)<R
res={}
for a in bpy.data.actions:
    arm.animation_data.action=a
    if a.slots: arm.animation_data.action_slot=a.slots[0]
    f0,f1=int(a.frame_range[0]),int(a.frame_range[1]); worst={'frac':0,'loss':0,'frames':0,'max_elev':-90}
    for f in range(f0,f1+1,2):
        sc.frame_set(f); hit=[]
        for s in ('Left','Right'):
            pb=arm.pose.bones[s+'Arm']; d=np.array(AW@pb.tail)-np.array(AW@pb.head); el=math.degrees(math.asin(d[2]/np.linalg.norm(d)))
            worst['max_elev']=max(worst['max_elev'],round(el,1))
            if el>ELEV: hit.append(s)
        if not hit: continue
        dg.update(); c,_=mesh(); A=area(c,T); worst['frames']+=1
        for s in hit:
            m=reg[s]; worst['frac']=max(worst['frac'],float(np.mean(A[m]/A0[m]<RATIO))); worst['loss']=max(worst['loss'],float(1-A[m].sum()/A0[m].sum()))
    res[a.name]={k:(round(v,4) if isinstance(v,float) else v) for k,v in worst.items()}
    print(a.name,res[a.name])
json.dump(res,open(out,'w'),indent=1)
