extends Node2D
# Cape Jones Skeleton2D/Bone2D + Sprite2D test. Exports 24 frames to ../frames
# Layout mirrors shared/layout.py (720x960). Bones pivot at part centers;
# arm/leg/head/cape bones rotate, root bounces.
const PARTS := [
	["cape_back", "Cape_Back_Main.png", 360, 470, 0.95],
	["leg_back", "Leg_Back_CLEAN.png", 300, 720, 0.62],
	["leg_front", "Leg_Front_CLEAN.png", 425, 720, 0.62],
	["arm_back", "Arm_Back.png", 215, 470, 0.62],
	["torso", "Torso_Chest.png", 360, 400, 0.85],
	["pelvis", "Pelvis.png", 360, 545, 0.9],
	["belt", "Belt_Overlay.png", 360, 530, 0.9],
	["arm_front", "Arm_Front.png", 505, 470, 0.62],
	["neck", "Neck.png", 360, 265, 0.8],
	["head", "Head_Profile.png", 360, 175, 0.85],
	["cape_collar", "Cape_Collar.png", 360, 285, 0.8],
]
const FRAMES := 24
var bones := {}
var root_bone: Bone2D
var frame := 0
var out_dir := ""

func _ready() -> void:
	out_dir = ProjectSettings.globalize_path("res://").path_join("../frames")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var skel := Skeleton2D.new()
	skel.name = "CapeJonesSkeleton"
	add_child(skel)
	root_bone = Bone2D.new()
	root_bone.name = "root"
	root_bone.position = Vector2(360, 480)
	skel.add_child(root_bone)
	for p in PARTS:
		var bone := Bone2D.new()
		bone.name = p[0]
		bone.position = Vector2(p[2] - 360, p[3] - 480)
		root_bone.add_child(bone)
		var spr := Sprite2D.new()
		spr.name = p[0] + "_sprite"
		var img := Image.load_from_file(ProjectSettings.globalize_path("res://assets/" + p[1]))
		spr.texture = ImageTexture.create_from_image(img)
		spr.scale = Vector2(p[4], p[4])
		bone.add_child(spr)
		bones[p[0]] = bone
	print("GODOT_CAPE_JONES_READY bones=", bones.size(), " out=", out_dir)

func _process(_delta: float) -> void:
	if frame >= FRAMES:
		print("GODOT_CAPE_JONES_DONE frames=", FRAMES)
		get_tree().quit()
		return
	var ph := TAU * float(frame) / float(FRAMES)
	root_bone.position.y = 480.0 - 18.0 * abs(sin(ph))
	bones["arm_front"].rotation_degrees = 28.0 * sin(ph)
	bones["arm_back"].rotation_degrees = -14.0 * sin(ph)
	bones["cape_back"].rotation_degrees = 3.0 * sin(ph)
	bones["head"].rotation_degrees = 4.0 * sin(ph * 2.0)
	bones["leg_front"].rotation_degrees = 6.0 * sin(ph)
	bones["leg_back"].rotation_degrees = -6.0 * sin(ph)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var path := out_dir.path_join("frame%02d.png" % frame)
	var err := img.save_png(path)
	print("frame ", frame, " saved=", err == OK, " ", path)
	frame += 1
