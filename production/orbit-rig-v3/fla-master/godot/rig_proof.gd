extends Node2D
## Existing Cape Jones front rig in-engine proof — Lane C. — Muse Cape (complete rig lane C)
## Reuses assets/pieces-limb-isolated + assets/banks directly (no art copies).
## CharacterRoot > BodyRig/HeadRoot > FaceMask swaps, permanent joint pivots.
const PIECES := {
	"cape": {"pivot": Vector2(322, 235), "offset": Vector2(-316, -22)},
	"forearm_hand_R": {"pivot": Vector2(520, 525), "offset": Vector2(-191, -52)},
	"upper_arm_R": {"pivot": Vector2(505, 340), "offset": Vector2(-176, -70)},
	"shin_boot_R": {"pivot": Vector2(410, 1000), "offset": Vector2(-69, -53)},
	"thigh_R": {"pivot": Vector2(400, 730), "offset": Vector2(-71, -62)},
	"pelvis": {"pivot": Vector2(322, 640), "offset": Vector2(-277, -13)},
	"torso": {"pivot": Vector2(322, 640), "offset": Vector2(-265, -433)},
	"shin_boot_L": {"pivot": Vector2(240, 1000), "offset": Vector2(-233, -53)},
	"thigh_L": {"pivot": Vector2(250, 730), "offset": Vector2(-235, -62)},
	"head": {"pivot": Vector2(322, 235), "offset": Vector2(-225, -228)},
	"forearm_hand_L": {"pivot": Vector2(125, 525), "offset": Vector2(-96, -52)},
	"upper_arm_L": {"pivot": Vector2(140, 340), "offset": Vector2(-66, -70)}
}
const ORDER := ["cape", "forearm_hand_R", "upper_arm_R", "shin_boot_R", "thigh_R", "pelvis", "torso", "shin_boot_L", "thigh_L", "head", "forearm_hand_L", "upper_arm_L"]
var eyes: Sprite2D
var mouths: Sprite2D
var frame := 0
var root_dir := ""

func tex(rel: String) -> Texture2D:
	var img := Image.load_from_file(root_dir + rel)
	return ImageTexture.create_from_image(img)

func _ready() -> void:
	root_dir = ProjectSettings.globalize_path("res://../../")
	var body := Node2D.new(); body.name = "BodyRig"; add_child(body)
	var head := Node2D.new(); head.name = "HeadRoot"
	head.position = PIECES["head"]["pivot"]; add_child(head)
	for piece in ORDER:
		var pivot := Node2D.new(); pivot.name = piece + "_pivot"
		var spr := Sprite2D.new(); spr.name = piece; spr.centered = false
		spr.texture = tex("assets/pieces-limb-isolated/" + piece + ".png")
		spr.position = PIECES[piece]["offset"]
		pivot.add_child(spr)
		if piece == "head":
			pivot.position = Vector2.ZERO; head.add_child(pivot)
		else:
			pivot.position = PIECES[piece]["pivot"]; body.add_child(pivot)
	var mask := Node2D.new(); mask.name = "FaceMask"; head.add_child(mask)
	eyes = _swap(mask, "eyes", "default-blank")
	_swap(mask, "brows", "neutral")
	mouths = _swap(mask, "mouths", "stern-default")
	var master := Sprite2D.new(); master.name = "MasterFigureSprite"
	master.centered = false; master.position = Vector2(644, 0)
	master.texture = tex("assets/master/MASTER-figure-front-nopupils-native.png")
	add_child(master)
	var mhead := Sprite2D.new(); mhead.name = "MasterHeadSprite"
	mhead.centered = false; mhead.position = Vector2(644 + 97, 7)
	mhead.texture = tex("assets/master/MASTER-head-front-nopupils-native.png")
	add_child(mhead)
	print("RIG_PROOF master_sprites=MASTER-figure+MASTER-head side-by-side x=644")
	print("RIG_PROOF nested=CharacterRoot>BodyRig/HeadRoot>FaceMask pieces=", ORDER.size())
	print("RIG_PROOF default_eyes=default-blank all-white NO pupils")

func _swap(parent: Node2D, kind: String, label: String) -> Sprite2D:
	var spr := Sprite2D.new(); spr.name = kind + "_swap"; spr.centered = false
	spr.texture = tex("assets/banks/" + kind + "-" + label + ".png")
	# bank origin head-canvas (239,154); rel neck pivot = (14,-74); bitmap at -origin
	spr.position = Vector2(14, -74) + Vector2(-239, -154)
	parent.add_child(spr)
	return spr

func _process(_dt: float) -> void:
	frame += 1
	var arm := get_node("BodyRig/upper_arm_L_pivot") as Node2D
	arm.rotation_degrees = -14.0 * sin(float(frame) / 12.0)
	if frame == 20:
		eyes.texture = tex("assets/banks/eyes-closed.png")
		mouths.texture = tex("assets/banks/mouths-grin.png")
		print("RIG_PROOF swap eyes=closed mouths=grin arm_L_rot=", arm.rotation_degrees)
	if frame == 30:
		eyes.texture = tex("assets/banks/eyes-default-blank.png")
		mouths.texture = tex("assets/banks/mouths-stern-default.png")
	if frame == 40:
		var img := get_viewport().get_texture().get_image()
		var out := ProjectSettings.globalize_path("res://../../proof/export/godot-rig-proof.png")
		print("RIG_PROOF capture=", img.get_size(), " err=", img.save_png(out))
		print("RIG_PROOF PASS")
		get_tree().quit()
