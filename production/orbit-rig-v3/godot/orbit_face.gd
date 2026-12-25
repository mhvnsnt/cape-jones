extends Node2D
## Cape Jones mathematical orbit face — same math as ../index.html + ../render_sheets.py
## Static sphere hood silhouette; features anchored lon/lat on sphere, yaw/pitch orbit,
## orthographic projection, depth-hide, foreshorten + Foster mandatory skew, clip to void.
## Swap libraries keyed [expression][angle-bucket]: front/3Q/profile/back3Q/back.
var yaw := 0.0; var pitch := 0.0; var t_yaw := 0.0; var t_pitch := 0.0
var auto := false; var dragging := false; var drag_from := Vector2.ZERO; var drag_pose := Vector2.ZERO
var eye_set := "default-blank" # DEFAULT NO PUPILS (owner law Dec 22); pupils-* = expression only
var mouth_set := "stern-default"; var brow_set := "neutral"
const R := 300.0; const C := Vector2(640, 430)
const ANCHORS := {"eyeL":Vector2(-23,13),"eyeR":Vector2(23,13),"browL":Vector2(-23,28),
	"browR":Vector2(23,28),"nose":Vector2(0,-3),"mouth":Vector2(0,-25),
	"earL":Vector2(-80,3),"earR":Vector2(80,3)}
const YAWS := [0,11.25,22.5,33.75,45,56.25,67.5,78.75,90,101.25,112.5,123.75,135,146.25,157.5,168.75,180,191.25,202.5,213.75,225,236.25,247.5,258.75,270,281.25,292.5,303.75,315,326.25,337.5,348.75] # 32 yaw = 354 grid
const PITCHES := [90,75,60,45,30,15,0,-15,-30,-45,-60,-75,-90] # 13 pitch, poles single; 32x11+2=354 cells (178=16yaw subset, 266=24yaw)
func cell_id() -> String:
	var yi := int(round(wrapf(yaw,0,360)/11.25)) % 32
	var pi := 0; var best := 999.0
	for i in PITCHES.size():
		if absf(pitch-PITCHES[i]) < best: best = absf(pitch-PITCHES[i]); pi = i
	if absf(pitch) >= 82.5: return "pole-%s_p%+d" % ["top" if pitch>0 else "bottom", 90 if pitch>0 else -90]
	return "y%.1f_p%+d" % [YAWS[yi], PITCHES[pi]]

func orbit(lon: float, lat: float) -> Dictionary:
	var lo := deg_to_rad(lon + yaw); var la := deg_to_rad(lat)
	var px := sin(lo) * cos(la); var py := sin(la); var pz := cos(lo) * cos(la)
	var p := deg_to_rad(pitch)
	return {"x":px, "y":py*cos(p)-pz*sin(p), "z":py*sin(p)+pz*cos(p),
		"fore":maxf(.12, sqrt(maxf(0., 1.-px*px))), "skew":-px*.45}

func bucket() -> String:
	var y := absf(wrapf(yaw + 180., 0., 360.) - 180.)
	return "front" if y<25 else "3Q" if y<65 else "profile" if y<115 else "back3Q" if y<155 else "back"

func _process(dt):
	if auto: t_yaw = wrapf(t_yaw + dt*40. + 180., 0., 360.) - 180.; t_pitch = sin(Time.get_ticks_msec()/1400.)*38.
	yaw = lerpf(yaw, t_yaw, .14); pitch = lerpf(pitch, t_pitch, .14) # cell interpolation, no pops
	queue_redraw()

func _unhandled_input(e):
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		dragging = e.pressed; drag_from = e.position; drag_pose = Vector2(t_yaw, t_pitch)
	if e is InputEventMouseMotion and dragging:
		t_yaw = clampf(drag_pose.x + (e.position.x-drag_from.x)*.5, -180, 180)
		t_pitch = clampf(drag_pose.y - (e.position.y-drag_from.y)*.4, -90, 90)
	if e is InputEventKey and e.pressed:
		match e.keycode:
			Key.KEY_A: auto = !auto
			Key.KEY_1: eye_set = "default-blank"
			Key.KEY_2: eye_set = "blink"
			Key.KEY_3: eye_set = "angry"
			Key.KEY_4: eye_set = "pupils-center" # expression only
			Key.KEY_Q: mouth_set = "stern-default"
			Key.KEY_W: mouth_set = "grin"
			Key.KEY_E: mouth_set = "talk-o"

func ellipse(c: Vector2, rx: float, ry: float, col: Color):
	var pts := PackedVector2Array()
	for i in 48: var a := TAU*i/48.; pts.append(c + Vector2(cos(a)*rx, sin(a)*ry))
	draw_colored_polygon(pts, col)

func _draw():
	draw_colored_polygon(PackedVector2Array([C+Vector2(-R*.95,R*1.25),C+Vector2(R*.95,R*1.25),
		C+Vector2(R*.8,R*1.45),C+Vector2(-R*.8,R*1.45)]), Color(.08,.07,.09)) # cape/shoulders (master near-black)
	for s in [-1., 1.]:
		var e: Dictionary = orbit(s*80., 3.)
		if e.z > -.25: ellipse(C+Vector2(e.x*R, -e.y*R), R*.13*e.fore, R*.2, Color(.30,.14,.42))
	ellipse(C, R*.88, R*1.1, Color(.353,.153,.447)) # purple hood sampled from master (90,39,114), static silhouette
	var fv := maxf(0., cos(deg_to_rad(yaw)))
	if fv > .03:
		var f := Vector2(sin(deg_to_rad(yaw))*R*.34, sin(deg_to_rad(pitch))*R*.3)
		ellipse(C+f, R*.58*maxf(.18,fv), R*.68, Color(.914,.671,.510)) # tan face (233,171,130 lip-standard skin), clip region
		var feats := []
		for k in ANCHORS: if not k.begins_with("ear"): feats.append([k, orbit(ANCHORS[k].x, ANCHORS[k].y)])
		feats.sort_custom(func(a,b): return a[1].z < b[1].z)
		for pair in feats:
			var o: Dictionary = pair[1]
			if o.z <= .02: continue # depth-hide behind sphere
			var p := C + Vector2(o.x*R*.82 + f.x*.25, -o.y*R*.92 + f.y*.55)
			var w: float = o.fore # foreshorten; skew applied via x-offset on strokes below
			var fc := C + f; var fr := Vector2(R*.58*maxf(.18,fv), R*.68)
			var q := (p - fc) / fr
			if q.length_squared() > .92: continue # clip features inside face ellipse
			match pair[0]:
				"eyeL","eyeR":
					if eye_set == "blink": draw_line(p-Vector2(32*w,0), p+Vector2(32*w,0), Color.WHITE, 8)
					else:
						ellipse(p, 32*w, 35, Color.WHITE) # blank white = DEFAULT, no pupils
						if eye_set.begins_with("pupils"): ellipse(p, 9*w, 12, Color(.06,.05,.08)) # expression only
				"browL","browR": draw_line(p+Vector2(-34*w, o.skew*34), p+Vector2(34*w, -o.skew*34), Color(.05,.04,.06), 9)
				"nose": draw_polyline(PackedVector2Array([p+Vector2(0,-22), p+Vector2(12*w,17), p+Vector2(-7,22)]), Color(.05,.04,.06), 7)
				"mouth":
					if mouth_set == "O": ellipse(p, 24*w, 34, Color.WHITE)
					elif mouth_set == "wide": ellipse(p, 62*w, 31, Color.WHITE)
					else: draw_arc(p+Vector2(0,-17), 50*w, .15*PI, .85*PI, 24, Color(.05,.04,.06), 9)
	else:
		draw_line(C+Vector2(0,-R), C+Vector2(0,R*.95), Color(.77,.77,.82), 7) # back seam
	draw_string(ThemeDB.fallback_font, Vector2(24,40),
		"yaw %.0f pitch %.0f bucket %s  drag=orbit A=auto 1/2/3 eyes Q/W/E mouth" % [yaw,pitch,bucket()],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color.WHITE)

# v8 puppet depth: frame labels (eyes 37, mouths 144, brows 16)
const EYE_LABELS := ['default-blank', 'pupils-center', 'pupils-audience', 'look-left', 'look-down', 'look-up', 'angry', 'closed', 'sideeye', 'smug-sideeye', 'deadpan', 'determined', 'focused', 'half-lid', 'happy-arc', 'heavy-lid', 'intrigued', 'look-down-left', 'look-down-right', 'look-right', 'look-up-left', 'look-up-right', 'pupils-down', 'pupils-left', 'pupils-right', 'pupils-up', 'questioning', 'sad-droop', 'sideeye-right', 'squint', 'straining', 'suspicious-narrow', 'tired', 'wide-fear', 'wide-surprised', 'wink-left', 'wink-right']
const MOUTH_LABELS := ['stern-default', 'open', 'shout', 'smile', 'teeth', 'halfsmile', 'viseme-ee', 'viseme-eh', 'viseme-ah', 'viseme-oh', 'viseme-oo', 'viseme-mbp', 'viseme-fv', 'viseme-l', 'viseme-sz', 'viseme-th', 'viseme-r', 'viseme-w', 'viseme-gk', 'stern-drawn', 'open-drawn', 'shout-drawn', 'grin', 'frown', 'laugh', 'worried', 'snarl', 'surprised', 'determined', 'smirk', 'yawn', 'whisper', 'bite-lip', 'chew', 'contempt', 'determined-open', 'frown-deep', 'grimace', 'grin-small', 'grin-wide', 'halfsmile-left', 'halfsmile-right', 'laugh-small', 'laugh-wide', 'open-small', 'open-wide', 'pout', 'puff-cheeks', 'shout-wide', 'smile-small', 'smile-wide', 'smirk-left', 'smirk-right', 'snarl-wide', 'stern-soft', 'stern-tight', 'surprised-small', 'surprised-wide', 'talk-1', 'talk-2', 'talk-3', 'talk-4', 'talk-5', 'talk-6', 'teeth-clench', 'teeth-grit', 'tongue-out', 'viseme-ah-small', 'viseme-ah-wide', 'viseme-ee-small', 'viseme-ee-wide', 'viseme-eh-small', 'viseme-eh-wide', 'viseme-fv-bite', 'viseme-fv-small', 'viseme-gk-open', 'viseme-gk-small', 'viseme-l-curl', 'viseme-l-small', 'viseme-mbp-small', 'viseme-mbp-tight', 'viseme-oh-small', 'viseme-oh-wide', 'viseme-oo-small', 'viseme-oo-wide', 'viseme-r-growl', 'viseme-r-small', 'viseme-sz-clench', 'viseme-sz-small', 'viseme-th-bite', 'viseme-th-small', 'viseme-w-pucker', 'viseme-w-small', 'whisper-small', 'worried-open', 'yawn-wide', 'angry-clench', 'angry-open', 'awkward-grin', 'battle-cry', 'blow', 'breath-in', 'breath-out', 'charge-shout', 'confused-mouth', 'cry-open', 'determined-grin', 'determined-shout', 'dizzy-mouth', 'drink-mouth', 'eat-mouth', 'effort-grit', 'effort-shout', 'evil-grin', 'gasp', 'hero-grin', 'hit-reaction', 'hmm', 'impact-grimace', 'knocked-out-mouth', 'laugh-tears', 'nervous-grin', 'no-stern', 'oh-no', 'pain-grit', 'pain-open', 'proud-smile', 'question-mouth', 'relieved-smile', 'sad-open', 'sad-tremble', 'sigh', 'sing-open', 'sing-wide', 'sleepy-mouth', 'smug-grin', 'spit-mouth', 'taunt-grin', 'taunt-open', 'thinking-mouth', 'uh-oh', 'war-shout', 'whistle', 'yeah-grin']
const BROW_LABELS := ['neutral', 'angry', 'confused-asym', 'contempt', 'determined', 'fear', 'focused', 'furrowed', 'questioning-one', 'raised', 'relaxed', 'sad', 'smug', 'stern', 'surprised', 'worried']
const FACE_MASK := Rect2(180, 80, 123, 125) # measured head-canvas mask (tan face + eye socket)
func mask_contains(p: Vector2) -> bool: return FACE_MASK.has_point(p) # clip swaps inside face
func cycle_frame(t: float, fps: float, frames: int) -> int: return int(t * fps) % frames # graphic-symbol sync
const CYCLES := {"cape": 12, "idle": 24, "walk": 16, "fight": 16}

# --- Layering/depth laws (Dec22, puppet.json "layering") ---
const LAYER_DEPTH := {"cape":0,"arm_far":10,"leg_far":20,"pelvis":30,"torso":40,
	"leg_near":50,"head":60,"face_masked":70,"arm_near":80,"cape_front":90,"effects":100}
var layer_overrides := {}  # animator layer keyframes: piece -> depth (beats pose/angle/default)
func set_layer_override(piece: String, depth: int) -> void: layer_overrides[piece] = depth
func clear_layer_override(piece: String) -> void: layer_overrides.erase(piece)
func layer_depth(piece: String, pose: String = "neutral", yaw_deg: float = 0.0) -> int:
	if layer_overrides.has(piece): return layer_overrides[piece]
	var d: int = LAYER_DEPTH.get(piece, 40)
	if yaw_deg >= 112.5 and yaw_deg <= 247.5 and piece == "cape": d = 85  # back view: cape frontmost
	match pose:
		"arm-behind-torso": if piece in ["arm_near"]: d = 15
		"hand-front-face": if piece == "forearm_hand_near": d = 75
		"hand-behind-head": if piece == "forearm_hand_near": d = 55
		"cape-wrap": if piece == "cape": d = 95
	return d

# --- Lane godot-hires Dec22: headless/Xvfb verification capture ---
# Usage: godot --path . -- --capture=/abs/out.png --yaw=35 --pitch=10
var _cap_path := ""; var _cap_frames := 0
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--capture="): _cap_path = a.trim_prefix("--capture=")
		elif a.begins_with("--yaw="): yaw = a.trim_prefix("--yaw=").to_float(); t_yaw = yaw
		elif a.begins_with("--pitch="): pitch = a.trim_prefix("--pitch=").to_float(); t_pitch = pitch
	if _cap_path != "": print("CAPTURE yaw=", yaw, " pitch=", pitch, " bucket=", bucket(), " cell=", cell_id())
func _notification(what: int) -> void:
	if what == NOTIFICATION_PROCESS and _cap_path != "":
		_cap_frames += 1
		if _cap_frames == 12:
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var err := img.save_png(_cap_path)
			print("CAPTURE saved ", _cap_path, " size=", img.get_size(), " err=", err)
			get_tree().quit(0 if err == OK else 1)
