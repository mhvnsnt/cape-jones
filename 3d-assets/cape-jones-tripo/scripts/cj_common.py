import bpy, math, mathutils
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path):
    bpy.ops.import_scene.gltf(filepath=path)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
    arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
    mesh=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
    return arm, mesh
def setup_render(w=960,h=540,samples=24,engine='CYCLES'):
    sc=bpy.context.scene
    sc.render.engine=engine
    if engine=='CYCLES':
        sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True
        try: sc.cycles.denoiser='OPENIMAGEDENOISE'
        except Exception: pass
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    w_=bpy.data.worlds.new('W'); sc.world=w_; w_.use_nodes=True
    bg=w_.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.16,0.15,0.2,1); bg.inputs[1].default_value=0.6
    def light(name,typ,loc,energy,size=2,color=(1,1,1)):
        L=bpy.data.lights.new(name,typ); L.energy=energy; L.color=color
        if typ=='AREA': L.size=size
        o=bpy.data.objects.new(name,L); o.location=loc; sc.collection.objects.link(o)
        d=mathutils.Vector((0,0,1.0))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
    light('Key','AREA',(1.8,3.0,2.6),500,2.5)
    light('Fill','AREA',(-2.5,2.0,1.6),180,3,(0.85,0.85,1))
    light('Rim','AREA',(0,-3,2.4),400,2,(0.75,0.6,1.0))
    fl=bpy.data.meshes.new('floor'); fo=bpy.data.objects.new('floor',fl); sc.collection.objects.link(fo)
    import bmesh; bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=6); bm.to_mesh(fl)
    mat=bpy.data.materials.new('floor'); mat.use_nodes=True; mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.12,0.11,0.13,1); fl.materials.append(mat)
def camera(loc,target=(0,0,0.95),lens=50):
    sc=bpy.context.scene
    c=bpy.data.cameras.new('Cam'); c.lens=lens; o=bpy.data.objects.new('Cam',c); sc.collection.objects.link(o)
    o.location=loc; d=mathutils.Vector(target)-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=o; return o
def aim(o,loc,target):
    o.location=loc; d=mathutils.Vector(target)-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def still(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
