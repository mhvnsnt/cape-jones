#!/usr/bin/env python3
"""Dojo stage reskin to Cape Jones purple-lot night — GRADE FIX (Dec 19).

Root causes of the failed first proof (a98c82ca), all fixed here:
1. SCALE: stage.glb is already metres (dojo floor x -10..10, statue/back
   wall at +Y in Blender; sky/mountains are far environment). The first
   proof scaled everything 0.01, shrinking the dojo to a dollhouse prop
   at Cape's feet and turning the landscape into the floor — hence the
   flat pink terrain bowl and the giant dark "shadow" pit.
2. COLOUR: source GLB has no textures, no vertex colours, and placeholder
   debug base colours, so a luminance ramp collapsed all 545 materials
   to one magenta. This script remaps by material-name FAMILY
   (floor/wood/wall/statue/candle/rock/sky...) with value separation.
3. HELPERS: shadowmodel/opacity-mask/duplicate broken+damage variants and
   the character Icosphere helper dome never render.
4. GRADE: dark indigo ambient, violet moon, magenta lot points with
   falloff, warm candle back-light, neutral-warm hero key on Cape only,
   purple rim, filmic soft-clip, feathered contact shadow only.

Modes (env MODE): bake (geometry+frames for rasterize_purple_lot.c),
export (stage-purple-lot.glb), test/frame/video (Eevee, slow on this VM).
Inputs beside this script (or STAGE_GLB / CHAR_GLB env):
  stage.glb  = production/stages/dojo/stage.glb
  cape-jones-tripo-rigged-walks.glb (wave_Character clip, read-only)
Reproduce proof:
  MODE=bake OUT=bake blender -b --python reskin_dojo_purple_lot.py
  for i in 0 1; do ffmpeg -i bake/tex_$i.png bake/tex_$i.ppm; done
  gcc -O3 -o rasterize_purple_lot rasterize_purple_lot.c -lm
  ./rasterize_purple_lot bake
  ffmpeg -framerate 24 -i bake/frames/f%04d.ppm -c:v libx264 -pix_fmt yuv420p dojo-purple-lot-proof.mp4
"""
import bpy, os, math, re, hashlib
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.environ.get("OUT","/tmp/laneA"); os.makedirs(OUT,exist_ok=True)
MODE=os.environ.get("MODE","test")  # test|video|export
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---------- stage ----------
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.environ.get("STAGE_GLB",os.path.join(HERE,"stage.glb")))
stage=[o for o in bpy.data.objects if o not in before]
root=bpy.data.objects.new("PurpleLotStage",None); sc.collection.objects.link(root)
for o in stage:
 if o.parent is None: o.parent=root
root.scale=(1,1,1)  # stage.glb is already metres: dojo floor x -10..10, back wall/statue +Y in Blender; sky/mountains are far environment. The failed proof scaled 0.01, shrinking the dojo to a dollhouse prop at Cape feet and turning landscape into the floor.
bpy.context.view_layer.update()

# Purple-lot night palette by material-name family. Source GLB has NO textures,
# NO vertex colours and placeholder debug base colours (0.9/0.3 combos), so a
# luminance ramp collapses everything to one magenta (the failed proof).
# Family value separation is what makes the stage readable at night.
PAL={
 # key: (base sRGB-ish linear-ish, roughness, emission, emission_strength)
 "sky":      ((0.008,0.005,0.028),1.0,(0.015,0.006,0.05),0.5),
 "mountain": ((0.030,0.022,0.075),1.0,None,0),
 "rock":     ((0.055,0.040,0.110),0.95,None,0),
 "landscape":((0.045,0.030,0.095),1.0,None,0),
 "floor":    ((0.080,0.034,0.110),0.82,None,0),   # dark plum wood floor
 "wood":     ((0.085,0.035,0.105),0.88,None,0),
 "woodpanel":((0.095,0.042,0.125),0.85,None,0),
 "wall":     ((0.135,0.090,0.215),0.95,None,0),   # violet plaster, lightest stage surface
 "ceiling":  ((0.050,0.025,0.090),0.95,None,0),
 "column":   ((0.070,0.030,0.095),0.88,None,0),
 "statue":   ((0.150,0.125,0.235),0.92,None,0),
 "stone":    ((0.130,0.105,0.220),0.95,None,0),
 "decor":    ((0.110,0.030,0.160),0.80,(0.40,0.05,0.55),0.16),
 "candle":   ((0.320,0.150,0.050),0.6,(1.0,0.40,0.10),1.35),
 "bonfire":  ((0.300,0.110,0.040),0.7,(1.0,0.33,0.08),1.1),
 "ground":   ((0.040,0.025,0.085),1.0,None,0),
 "accent":   ((0.130,0.040,0.200),0.75,(0.50,0.07,0.70),0.20),
 "default":  ((0.090,0.055,0.160),0.95,None,0),
}
def family(name):
 n=name.lower()
 if "shadowmodel" in n or "opmsk" in n: return "hide"
 if "sky" in n: return "sky"
 if "mountain" in n: return "mountain"
 if "rock" in n: return "rock"
 if "landscape" in n or "near2" in n: return "landscape"
 if "candle" in n or "cnd" in n: return "candle"
 if "bonfire" in n: return "bonfire"
 if "woodpanel" in n: return "woodpanel"
 if "flr" in n or "groud" in n or "ground" in n: return "floor"
 if "wal" in n: return "wall"
 if "cel" in n or "ceil" in n: return "ceiling"
 if "col" in n: return "column"
 if "statue" in n or "staue" in n: return "statue"
 if "stm" in n or "stg" in n: return "stone"
 if "dec" in n: return "decor"
 if "wod" in n or "wood" in n: return "wood"
 if "grd" in n: return "ground"
 if "plt" in n or "atc" in n or "cnt" in n: return "accent"
 return "default"

mats={}
def get_mat(fam,variant):
 key=(fam,variant)
 if key in mats: return mats[key]
 base,rough,em,ems=PAL[fam]
 # deterministic per-variant value jitter so repeated panels/planks separate
 j=0.82+0.36*((hashlib.md5(f"{fam}{variant}".encode()).digest()[0])/255.0)
 col=tuple(min(1.0,c*j) for c in base)
 m=bpy.data.materials.new(f"PL_{fam}_{variant}"); m.use_nodes=True
 p=m.node_tree.nodes["Principled BSDF"]
 p.inputs["Base Color"].default_value=(*col,1)
 p.inputs["Roughness"].default_value=rough
 if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value=0.25
 if em:
  ei=p.inputs.get("Emission Color") or p.inputs.get("Emission")
  ei.default_value=(*em,1); p.inputs["Emission Strength"].default_value=ems
 mats[key]=m; return m

hidden=0; remapped=0
for o in stage:
 if o.type!='MESH': continue
 oname=o.name.lower()
 # helper/shadow/opacity-mask geometry never renders (giant dark blob source)
 if any(k in oname for k in ("shadowmodel","_sh","opmsk","sky red","_dm","cube")) or ("brk" in oname and "nobrk" not in oname):
  o.hide_render=True; hidden+=1; continue
 for s in o.material_slots:
  if not s.material: continue
  fam=family(s.material.name)
  if fam=="hide":
   s.material=get_mat("ground",0); continue
  var=int(re.search(r'(\d+)',s.material.name.split('_')[-1]).group(1))%4 if re.search(r'(\d+)',s.material.name.split('_')[-1]) else 0
  s.material=get_mat(fam,var); remapped+=1
 # object-name families override for statue/sky/landscape shells
 ofam=family(o.name)
 if ofam in ("sky","mountain","landscape","statue") and o.material_slots:
  for s in o.material_slots: s.material=get_mat(ofam,0)
print("STAGE remapped",remapped,"hidden",hidden,"mats",len(mats))

# floor height near centre (skip the centre Cube prop: ray offset ring)
dg=bpy.context.evaluated_depsgraph_get(); hits=[]
for dx,dy in [(0.8,0),(-0.8,0),(0,0.8),(0,-0.8),(1.2,1.2),(-1.2,-1.2),(1.2,-1.2),(-1.2,1.2)]:
 hit,loc,*_=sc.ray_cast(dg,Vector((dx,dy,2.6)),Vector((0,0,-1)))
 if hit and loc.z<1.0: hits.append(loc.z)
hits.sort(); floor_z=hits[len(hits)//2] if hits else 0.0
print("FLOOR_Z",floor_z,hits)
# hide centre cube prop if present (pale block he stood on)
for o in stage:
 if o.name=="Cube": o.hide_render=True; print("hid centre Cube")

# ---------- character (existing Tripo, untouched materials) ----------
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.environ.get("CHAR_GLB",os.path.join(HERE,"cape-jones-tripo-rigged-walks.glb")))
char=[o for o in bpy.data.objects if o not in before]
arm=[o for o in char if o.type=='ARMATURE']
print("CHAR",[o.name for o in char][:8],"arm",[a.name for a in arm])
print("ACTIONS",[a.name for a in bpy.data.actions])
for a in arm:
 a.location=(0,0,floor_z); a.rotation_euler=(0,0,3.14159265)
 # wave clip
 act=bpy.data.actions.get("wave_Character")
 if act:
  if not a.animation_data: a.animation_data_create()
  a.animation_data.action=act
  print("wave frames",act.frame_range)
for o in char:
 if o.parent is None and o.type!='ARMATURE':
  o.location.z+=floor_z

# ---------- world + lights: dark purple-lot night ----------
world=bpy.data.worlds.new("Night"); sc.world=world; world.use_nodes=True
bg=world.node_tree.nodes["Background"]
bg.inputs[0].default_value=(0.012,0.006,0.035,1); bg.inputs[1].default_value=0.55

def light(name,typ,loc,energy,color,rot=None,size=None):
 d=bpy.data.lights.new(name,typ); d.energy=energy; d.color=color
 if size and hasattr(d,"shape"): d.shape='DISK'; d.size=size
 o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
 if rot: o.rotation_euler=rot
 return o
# moon/violet key from high left-back: stage modelling + one sane shadow
moon=light("MoonViolet",'SUN',(0,0,8),1.35,(0.55,0.42,1.0),rot=(math.radians(52),0,math.radians(-35)))
moon.data.angle=0.06
# magenta lot glow, low sides (no shadow: contact stays single + sane)
light("LotMagentaL",'POINT',(-6.5,2.5,2.6),260,(1.0,0.18,0.75))
light("LotMagentaR",'POINT',(6.5,3.5,2.4),200,(0.75,0.15,1.0))
# warm candle-ish practical fill behind
light("CandleWarm",'POINT',(0,9.0,2.2),320,(1.0,0.45,0.15))
# neutral-warm hero key on Cape: white suit reads, not blown (area, soft)
hero=light("HeroKey",'AREA',(1.6,-3.2,2.6),260,(1.0,0.88,0.78),size=2.2)
hero.rotation_euler=(Vector((0,0,floor_z+1.0))-hero.location).to_track_quat('-Z','Y').to_euler()
# purple rim from behind-top so black cape separates from dark stage
rim=light("CapeRim",'SPOT',(0,4.5,4.2),650,(0.65,0.25,1.0))
rim.data.spot_size=math.radians(55); rim.data.spot_blend=0.6
rim.rotation_euler=(Vector((0,0,floor_z+1.1))-rim.location).to_track_quat('-Z','Y').to_euler()

# ---------- camera + render ----------
camd=bpy.data.cameras.new("Cam"); cam=bpy.data.objects.new("Cam",camd)
sc.collection.objects.link(cam); sc.camera=cam; camd.lens=42; camd.clip_end=100
def set_cam(az_deg,radius,height,tx=0,ty=0,tz=None):
 az=math.radians(az_deg)
 cam.location=(tx+radius*math.sin(az),ty-radius*math.cos(az),height)
 tgt=Vector((tx,ty,(floor_z+0.95) if tz is None else tz))
 cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()

sc.render.engine='BLENDER_EEVEE_NEXT' if hasattr(sc,'eevee') and bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
try:
 sc.eevee.taa_render_samples=32
 sc.eevee.use_shadow_high_bitdepth=True
 sc.eevee.shadow_cube_size='1024'; sc.eevee.shadow_cascade_size='1024'
 sc.eevee.use_bloom=True; sc.eevee.bloom_threshold=0.75; sc.eevee.bloom_intensity=0.35; sc.eevee.bloom_radius=4.0
 sc.eevee.use_ssr=False
except Exception as e: print("eevee opts",e)
sc.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.view_settings.look='Medium Contrast' if sc.view_settings.view_transform=='AgX' else 'Medium Contrast'
sc.view_settings.exposure=0.0; sc.view_settings.gamma=1.0
sc.render.film_transparent=False
sc.render.image_settings.file_format='PNG'

if MODE=="test":
 sc.render.resolution_x,sc.render.resolution_y=960,540
 views=[("az-18",-18,5.4,1.85),("az18",18,5.4,1.85)]
 for name,az,r,h in views:
  set_cam(az,r,h,tz=floor_z+0.2 if name=="top" else None)
  sc.frame_set(40)
  sc.render.filepath=os.path.join(OUT,f"test_{name}.png")
  bpy.ops.render.render(write_still=True); print("RENDERED",name)
elif MODE=="frame":
 sc.render.resolution_x,sc.render.resolution_y=1280,720
 az=float(os.environ.get("AZ","-18")); sc.frame_set(int(os.environ.get("FRAME","40")))
 set_cam(az,float(os.environ.get("R","5.4")),float(os.environ.get("H","1.85")))
 sc.render.filepath=os.path.join(OUT,"frame.png"); bpy.ops.render.render(write_still=True); print("RENDERED frame")
elif MODE=="video":
 sc.render.resolution_x,sc.render.resolution_y=1280,720
 sc.render.fps=24
 act=bpy.data.actions.get("wave_Character"); f0,f1=(int(act.frame_range[0]),int(act.frame_range[1])) if act else (1,96)
 # two wave loops worth, capped 192f = 8s
 sc.frame_start,sc.frame_end=f0,f0+191
 for f in range(sc.frame_start,sc.frame_end+1):
  t=(f-sc.frame_start)/191.0
  set_cam(-30+52*t,6.0-1.1*t,2.15-0.35*t)
  sc.frame_set(f0+((f-f0)%max(1,(f1-f0))))
  sc.render.filepath=os.path.join(OUT,f"f{f-sc.frame_start:04d}.png")
  bpy.ops.render.render(write_still=True)
  if f%24==0: print("VIDEO frame",f,flush=True)
 print("VIDEO DONE")
elif MODE=="export":
 # reskinned stage only
 for o in char: o.hide_render=True
 bpy.ops.object.select_all(action='DESELECT')
 for o in stage:
  if o.type=='MESH' and not o.hide_render: o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"stage-purple-lot.glb"),export_format='GLB',use_selection=True,export_apply=True)
 print("EXPORTED")

# ---------- bake for CPU rasterizer (MODE=bake) ----------
if MODE=="bake":
    import struct, json
    dg=bpy.context.evaluated_depsgraph_get()
    # stage tris: 9f pos + 3f base + 3f emissive*strength = 15f
    tris=[]
    for o in stage:
        if o.type!='MESH' or o.hide_render: continue
        eo=o.evaluated_get(dg); me=eo.to_mesh()
        me.calc_loop_triangles()
        mw=eo.matrix_world
        # per-slot colour
        slot_col=[]
        for s in o.material_slots:
            m=s.material
            if m and m.use_nodes:
                p=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
                if p:
                    base=tuple(p.inputs["Base Color"].default_value)[:3]
                    ei=p.inputs.get("Emission Color") or p.inputs.get("Emission")
                    em=tuple(ei.default_value)[:3] if ei else (0,0,0)
                    es=p.inputs["Emission Strength"].default_value if "Emission Strength" in p.inputs else 0
                    slot_col.append((base,tuple(c*es for c in em))); continue
            slot_col.append(((0.08,0.05,0.14),(0,0,0)))
        if not slot_col: slot_col=[((0.08,0.05,0.14),(0,0,0))]
        verts=[mw@v.co for v in me.vertices]
        for lt in me.loop_triangles:
            base,em=slot_col[min(lt.material_index,len(slot_col)-1)]
            a,b,c=[verts[i] for i in lt.vertices]
            tris.append((a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y,c.z,*base,*em))
        eo.to_mesh_clear()
    with open(os.path.join(OUT,"stage.bin"),"wb") as f:
        f.write(struct.pack("<I",len(tris)))
        for t in tris: f.write(struct.pack("<15f",*t))
    print("BAKE stage tris",len(tris))
    # character: topology once (uv, texid, flat), positions per frame.
    # Rotate 180deg about Z at bake: rig faces +Y (back wall); camera is -Y.
    act=bpy.data.actions.get("wave_Character")
    f0,f1=int(act.frame_range[0]),int(act.frame_range[1])
    print("BAKE wave",f0,f1,"char objs",[(o.name,o.type,o.parent.name if o.parent else None) for o in char])
    tex_index={}; tex_files=[]
    def texid_for(mat):
        if not mat or not mat.use_nodes: return -1
        p=next((n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
        if not p: return -1
        link=p.inputs["Base Color"].links
        if not link: return -1
        node=link[0].from_node
        if node.type!="TEX_IMAGE" or not node.image: return -1
        img=node.image
        if img.name not in tex_index:
            tex_index[img.name]=len(tex_files)
            path=os.path.join(OUT,f"tex_{len(tex_files)}.png")
            img.filepath_raw=path; img.file_format='PNG'; img.save()
            tex_files.append((img.name,img.size[:]))
        return tex_index[img.name]
    def flat_for(mat):
        if mat and mat.use_nodes:
            p=next((n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
            if p: return tuple(p.inputs["Base Color"].default_value)[:3]
        return (0.85,0.85,0.88)
    char_meshes=[o for o in char if o.type=='MESH' and 'icosphere' not in o.name.lower()]  # helper dome, never renders
    # topology from frame f0 evaluated
    sc.frame_set(f0); dg=bpy.context.evaluated_depsgraph_get()
    topo=[]; offsets={}; total_v=0
    for o in char_meshes:
        eo=o.evaluated_get(dg); me=eo.to_mesh(); me.calc_loop_triangles()
        offsets[o.name]=total_v; total_v+=len(me.vertices)
        uv_layer=me.uv_layers.active
        slot_tex=[texid_for(s.material) for s in o.material_slots]
        slot_flat=[flat_for(s.material) for s in o.material_slots]
        for lt in me.loop_triangles:
            mi=min(lt.material_index,max(0,len(slot_tex)-1)) if slot_tex else 0
            uvs=[]
            for li in lt.loops:
                uvs.append(tuple(uv_layer.data[li].uv) if uv_layer else (0,0))
            topo.append((offsets[o.name]+lt.vertices[0],offsets[o.name]+lt.vertices[1],
                         offsets[o.name]+lt.vertices[2],
                         uvs[0][0],uvs[0][1],uvs[1][0],uvs[1][1],uvs[2][0],uvs[2][1],
                         slot_tex[mi] if slot_tex else -1,
                         *(slot_flat[mi] if slot_flat else (0.85,0.85,0.88))))
        eo.to_mesh_clear()
    with open(os.path.join(OUT,"char_topo.bin"),"wb") as f:
        f.write(struct.pack("<II",len(topo),total_v))
        for t in topo: f.write(struct.pack("<3i6fi3f",*t))
    print("BAKE char tris",len(topo),"verts",total_v,"tex",tex_files)
    FRAMES=192
    with open(os.path.join(OUT,"char_frames.bin"),"wb") as f:
        for i in range(FRAMES):
            fr=f0+(i%(f1-f0))
            sc.frame_set(fr); dg=bpy.context.evaluated_depsgraph_get()
            for o in char_meshes:
                eo=o.evaluated_get(dg); me=eo.to_mesh(); mw=eo.matrix_world
                for v in me.vertices:
                    w=mw@v.co
                    f.write(struct.pack("<3f",-w.x,-w.y,w.z))  # face camera
                eo.to_mesh_clear()
            if i%48==0: print("BAKE frame",i,flush=True)
    json.dump({"floor_z":floor_z,"frames":FRAMES,"fps":24,"wave":[f0,f1],"textures":tex_files},
              open(os.path.join(OUT,"meta.json"),"w"),indent=1)
    print("BAKE DONE")
