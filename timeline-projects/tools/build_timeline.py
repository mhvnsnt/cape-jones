"""Generic Blender builder: project.json -> timeline.blend.

Run inside Blender:
  blender -b --python build_timeline.py -- <project_dir> [--repo-root DIR]

The project.json is the source of truth (CapCut/FL-style saved project).
Media and rigs are REFERENCED by repo path, never copy-pasted into the
project. The .blend carries:
  - Scene "EDIT"        : VSE strips + markers from project.json
  - Scene "RIG-LINKS"   : one empty per rig with repo_path custom props;
                          .blend rigs found under --repo-root are library
                          linked (collections), everything else stays a
                          named reference to edit at its repo home.
  - Text "PROJECT.json" : the exact project definition, embedded.
"""
import bpy, json, os, sys

argv = sys.argv[sys.argv.index("--") + 1:]
project_dir = os.path.abspath(argv[0])
repo_root = None
if "--repo-root" in argv:
    repo_root = os.path.abspath(argv[argv.index("--repo-root") + 1])

with open(os.path.join(project_dir, "project.json")) as f:
    proj = json.load(f)

FPS = proj["fps"]


def resolve(media):
    hint = os.path.expanduser(media.get("local_hint", ""))
    if hint and os.path.exists(hint):
        return hint
    if repo_root and media.get("repo_path"):
        cand = os.path.join(repo_root, media["repo_path"])
        if os.path.exists(cand):
            return cand
    # Referenced-not-packed: keep the repo path as the strip filepath so
    # relinking is one path fix, never a re-edit.
    return media.get("repo_path", hint)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "EDIT"
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = proj["resolution"]
scene.frame_start = 1
scene.frame_end = int(round(proj["duration_s"] * FPS))
scene["project_name"] = proj["name"]
scene["project_slug"] = proj["slug"]
scene["project_status"] = proj["status"]
if not scene.sequence_editor:
    scene.sequence_editor_create()
seq = scene.sequence_editor.sequences

for s in proj["strips"]:
    path = resolve(s["media"])
    start_frame = int(round(s["start_s"] * FPS)) + 1
    if s["kind"] == "movie":
        strip = seq.new_movie(name=s["name"], filepath=path,
                              channel=s["channel"], frame_start=1)
        strip.frame_offset_start = int(round(s.get("trim_start_s", 0) * FPS))
        strip.frame_final_start = start_frame
    else:
        strip = seq.new_sound(name=s["name"], filepath=path,
                              channel=s["channel"], frame_start=start_frame)
        if s.get("trim_start_s"):
            strip.frame_offset_start = int(round(s["trim_start_s"] * FPS))
    if s.get("duration_s"):
        strip.frame_final_duration = int(round(s["duration_s"] * FPS))
    strip.mute = bool(s.get("muted", False))
    strip["repo_path"] = s["media"].get("repo_path", "")

for m in proj.get("markers", []):
    scene.timeline_markers.new(m["name"],
                               frame=int(round(m["t_s"] * FPS)) + 1)

# RIG-LINKS scene: rigs referenced, never duplicated into the project.
rig_scene = bpy.data.scenes.new("RIG-LINKS")
for i, rig in enumerate(proj.get("rigs", [])):
    empty = bpy.data.objects.new(f"RIG {rig['character']}", None)
    empty.location = (i * 2.0, 0, 0)
    empty["character"] = rig["character"]
    empty["kind"] = rig.get("kind", "")
    empty["repo_path"] = rig["repo_path"]
    empty["notes"] = rig.get("notes", "")
    rig_scene.collection.objects.link(empty)
    if repo_root and rig["repo_path"].endswith(".blend"):
        blend_path = os.path.join(repo_root, rig["repo_path"])
        if os.path.exists(blend_path):
            with bpy.data.libraries.load(blend_path, link=True) as (src, dst):
                dst.collections = list(src.collections)
            for coll in dst.collections:
                if coll:
                    rig_scene.collection.children.link(coll)

# PRODUCTION-LAYERS scene: layer map, edit at source repo_path
prod_scene = bpy.data.scenes.new("PRODUCTION-LAYERS")
for i, layer in enumerate(proj.get("layers", [])):
    empty = bpy.data.objects.new(layer["layer"], None)
    empty.location = (i * 2.0, 2.0, 0)
    empty["channel"] = layer.get("channel", 0)
    empty["repo_path"] = layer.get("repo_path", "")
    empty["edit"] = layer.get("edit", "")
    prod_scene.collection.objects.link(empty)
# POST-PRODUCTION scene: compositor grade/glow/vignette node placeholders
post_scene = bpy.data.scenes.new("POST-PRODUCTION")
post_scene.use_nodes = True
nt = post_scene.node_tree
nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers"); rl.location = (-600, 0); rl.label = "PICTURE IN"
grade = nt.nodes.new("CompositorNodeColorBalance"); grade.location = (-350, 0); grade.label = "GRADE edit values"
glow = nt.nodes.new("CompositorNodeGlare"); glow.location = (-100, 0); glow.label = "GLOW sparkle"
vig = nt.nodes.new("CompositorNodeEllipseMask"); vig.location = (-100, -300); vig.label = "VIGNETTE mask"
comp = nt.nodes.new("CompositorNodeComposite"); comp.location = (200, 0); comp.label = "OUT"
nt.links.new(rl.outputs["Image"], grade.inputs["Image"])
nt.links.new(grade.outputs["Image"], glow.inputs["Image"])
nt.links.new(glow.outputs["Image"], comp.inputs["Image"])
for key in ("actual_filename", "role", "base_project"):
    scene[key] = proj.get(key, "")
text = bpy.data.texts.new("PROJECT.json")
text.write(json.dumps(proj, indent=2))

out = os.path.join(project_dir, "timeline.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
for s in seq:
    print("STRIP", s.name, s.channel, s.frame_final_start, s.frame_final_end,
          "muted" if s.mute else "")
print("MARKERS", [(m.name, m.frame) for m in scene.timeline_markers])
print("RIGS", [r["character"] for r in proj.get("rigs", [])])
print("SCENES", [s.name for s in bpy.data.scenes])
print("ROLE", proj.get("role",""), proj.get("actual_filename",""))
