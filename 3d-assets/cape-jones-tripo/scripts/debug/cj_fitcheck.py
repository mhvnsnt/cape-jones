import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; mw=arm.matrix_world
meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='Icosphere']
P=np.concatenate([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in meshes])
print('mesh verts',len(P),[o.name for o in meshes],'bones',len(arm.data.bones))
for b in ('Hips','Spine1','Neck','Head','RightArm','RightForeArm','RightHand','RightUpLeg','RightLeg','RightFoot'):
    if b not in arm.data.bones: print('no',b); continue
    h=np.array(mw@arm.data.bones[b].head_local)
    if 'Arm' in b or 'Hand' in b: m=np.abs(P[:,0]-h[0])<0.01
    else:
        m=np.abs(P[:,2]-h[2])<0.01
        m&=(P[:,0]>0.02) if ('Right' in b) else (np.abs(P[:,0])<0.2)
    c=(P[m].min(0)+P[m].max(0))/2 if m.sum() else None
    print(b,'bone',h.round(3),'mesh box centre',None if c is None else c.round(3))
