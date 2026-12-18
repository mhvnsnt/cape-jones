import bpy,sys,collections
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for on in ('CapeJones_Body','CapeJones_Cape'):
    o=bpy.data.objects[on]; mw=o.matrix_world; gi={g.index:g.name for g in o.vertex_groups}
    arm=bpy.data.objects['Character']; bn=set(b.name for b in arm.data.bones)
    print(on,'groups not bones:',[g for g in gi.values() if g not in bn])
    cnt=collections.Counter(); n=0
    for v in o.data.vertices:
        w=mw@v.co
        if w.x>0.30 and 1.40<w.z<1.56:
            n+=1
            for g in v.groups:
                if g.weight>0.05: cnt[gi[g.group]]+=1
    print(on,'right upper arm region verts',n,cnt.most_common(12))
