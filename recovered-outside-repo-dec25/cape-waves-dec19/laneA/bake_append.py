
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
    act=bpy.data.actions.get("wave")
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
    char_meshes=[o for o in char if o.type=='MESH']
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
