# Add talking jaw keys to the talk/laugh clips, then export the web GLB (skin, 138 bones, morphs, 6 clips).
import bpy,sys,math,numpy as np,json,os
inp,outglb,outblend=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']
rng=np.random.default_rng(7)
def jaw_track(nf,rate,amp,laugh=False):
    t=np.arange(nf)/30.0; v=np.zeros(nf); i=0
    while i<nf:
        dur=int(30/rate*rng.uniform(0.7,1.3)); a=amp*rng.uniform(0.5,1.0)
        if not laugh and rng.random()<0.15: a=0; dur=int(dur*1.8)      # pauses between phrases
        seg=np.sin(np.linspace(0,math.pi,max(dur,2)))**1.5*a; v[i:i+len(seg)]=seg[:nf-i]; i+=len(seg)
    v[:4]*=np.linspace(0,1,4); v[-6:]*=np.linspace(1,0,6); return v
CLOSED=float(__import__('os').environ.get('CJ_JAW_CLOSED','2.0'))   # deg; the slit is cut open, so rest pose closes the lips
for act in bpy.data.actions:
    name=act.name; nf=int(act['cj_frames']); lg=name=='react_laugh'
    v=jaw_track(nf,4.5 if not lg else 6.0,11 if not lg else 16,lg) if name in ('talk_gesture','react_laugh') else np.zeros(nf)
    v=v-CLOSED
    cb=act.layers[0].strips[0].channelbags[0]
    for j in range(4):
        fc=cb.fcurves.find('pose.bones["Jaw"].rotation_quaternion',index=j) or cb.fcurves.new('pose.bones["Jaw"].rotation_quaternion',index=j,group_name='Jaw')
        q=np.array([[math.cos(math.radians(-a)/2),math.sin(math.radians(-a)/2),0,0] for a in v])
        fc.keyframe_points.clear(); fc.keyframe_points.add(nf); cc=np.empty(nf*2); cc[0::2]=np.arange(1,nf+1); cc[1::2]=q[:,j]
        fc.keyframe_points.foreach_set('co',cc); fc.update()
    act['cj_jaw']=('procedural laugh' if lg else 'procedural talk flaps' if name=='talk_gesture' else 'closed')
arm.pose.bones['Jaw'].rotation_mode='QUATERNION'
from mathutils import Vector
body=bpy.data.objects['CapeJones_Body']; dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
hb=arm.data.bones['Hips']; R=(arm.matrix_world.to_3x3()@hb.matrix_local.to_3x3()).inverted()
def minz():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); ev.to_mesh_clear()
    c=c.reshape(-1,3)@np.array(body.matrix_world.to_3x3()).T+np.array(body.matrix_world.translation); return c[:,2].min()
for act in bpy.data.actions:
    arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]; nf=int(act['cj_frames'])
    z=[]; 
    for f in range(1,nf+1,max(1,nf//24)): sc.frame_set(f); dg.update(); z.append(minz())
    dz=float(np.percentile(z,10)); d=R@Vector((0,0,-dz))
    cb=act.layers[0].strips[0].channelbags[0]
    for j in range(3):
        fc=cb.fcurves.find('pose.bones["Hips"].location',index=j)
        if fc:
            for k in fc.keyframe_points: k.co.y+=d[j]; k.handle_left.y+=d[j]; k.handle_right.y+=d[j]
            fc.update()
    act['cj_ground_fix_m']=round(-dz,4); print('ground',act.name,round(dz,4))
for a in bpy.data.actions: a.use_fake_user=True
# textures: 2048 colour (his own), 1024 ORM/normal for size
for im in bpy.data.images:
    if im.size[0]>2048: im.scale(2048,2048)
    if ('ORM' in im.name or 'Normal' in im.name) and im.size[0]>1024: im.scale(1024,1024)
arm.animation_data.action=bpy.data.actions['idle']
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith('CapeJones_'):
        o.data.name=o.name
        for m in o.data.materials:
            if m and m.name.startswith('tripo_material'): m.name='CJ_Tripo'
bpy.ops.wm.save_as_mainfile(filepath=outblend)
for o in bpy.context.view_layer.objects: o.select_set(o.name=='Character' or (o.type=='MESH' and o.name.startswith('CapeJones_')))
bpy.ops.export_scene.gltf(filepath=outglb, export_format='GLB', use_selection=True, export_animations=True,
    export_animation_mode='ACTIONS', export_skins=True, export_morph=True, export_morph_normal=False,
    export_image_format='JPEG', export_jpeg_quality=90, export_yup=True, export_apply=False,
    export_force_sampling=True, export_frame_step=1, export_def_bones=False, export_anim_slide_to_zero=True)
print('exported',outglb,round(os.path.getsize(outglb)/1e6,2),'MB')
