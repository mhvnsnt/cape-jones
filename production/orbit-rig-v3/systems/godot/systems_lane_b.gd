extends Node2D
## Cape Jones Lane B systems — Godot 4 mirror of systems/*.js.
## IK/FK switch blend, blink, onion-skin plan, grounding shadow, comp
## params, orbit dial detents. Exact drawn frames, no crossfade, raw
## alpha pieces; default eyes all-white, pupils expression-only.
## Pairs with godot/ik_cape.gd (two-bone solve + cape mesh).

const CYCLE_META := {"idle":[24,12],"walk":[16,12],"fight":[16,12],"cape":[12,12]}
const SHADOWS := {"standing":[150.0,26.0,0.42],"walkContact":[132.0,22.0,0.40],
	"crouch":[168.0,30.0,0.48],"airborne":[96.0,16.0,0.22],"landing":[180.0,32.0,0.52]}

var ikfk_blend := {"arm_L":0.0,"arm_R":0.0,"leg_L":0.0,"leg_R":0.0}
var _switch := {}  # limb -> [from,to,frame,frames]

func switch_ikfk(limb: String, to_ik: bool, frames := 6) -> void:
	_switch[limb] = [ikfk_blend[limb], 1.0 if to_ik else 0.0, 0, maxi(1,frames)]

func step_ikfk() -> Dictionary:
	for limb in _switch.keys():
		var s: Array = _switch[limb]; s[2] += 1
		var t := clampf(float(s[2]) / float(s[3]), 0.0, 1.0)
		t = t*t*(3.0-2.0*t)  # smoothstep pose blend, never drawing crossfade
		ikfk_blend[limb] = lerpf(s[0], s[1], t)
		if s[2] >= s[3]: _switch.erase(limb)
	return ikfk_blend

static func blend_angles(fk: Vector2, ik: Vector2, blend: float) -> Vector2:
	return Vector2(lerp_angle(deg_to_rad(fk.x), deg_to_rad(ik.x), blend),
		lerp_angle(deg_to_rad(fk.y), deg_to_rad(ik.y), blend)) * 180.0 / PI

static func cycle_frame(cycle: String, t: float) -> int:
	var m: Array = CYCLE_META[cycle]
	return int(floor(t * m[1])) % int(m[0])

static func blink_eyes(t: float, seed := 7) -> String:
	var x := seed; var start := 0.0
	while true:
		x = (x * 1103515245 + 12345) % 2147483648
		start += 2.4 + float(x) / 2147483648.0 * 2.4
		if t < start: return "default-blank"
		if t < start + 4.0/12.0:
			return ["half-lid","closed","closed","half-lid"][int((t-start)*12.0)]
		start += 4.0/12.0
		if start > t + 10.0: return "default-blank"
	return "default-blank"

static func onion_skin(f: int, total: int, before := 2, after := 2) -> Array:
	var out := []
	for d in range(before, 0, -1):
		out.append({"frame": ((f-d) % total + total) % total, "offset": -d,
			"tint": Color(1,0.25,0.25), "opacity": 0.45/d})
	for d in range(1, after+1):
		out.append({"frame": (f+d) % total, "offset": d,
			"tint": Color(0.25,1,0.44), "opacity": 0.45/d})
	return out

static func grounding_shadow(preset: String, foot_height := 0.0) -> Dictionary:
	var b: Array = SHADOWS.get(preset, SHADOWS.standing)
	var k := clampf(foot_height / 420.0, 0.0, 1.0)
	return {"rx": b[0]*(1.0-0.45*k), "ry": b[1]*(1.0-0.4*k),
		"opacity": b[2]*(1.0-0.55*k), "contact": foot_height <= 2.0}

static func orbit_snap(yaw: float) -> float:  # 11.25 detents, 32-yaw grid
	return fposmod(round(yaw / 11.25) * 11.25, 360.0)

static func parallax_offset(depth: float, cam_x: float) -> float:
	return cam_x * depth

static func dof_blur(depth: float, focus := 0.5, amount := 6.0) -> float:
	return absf(depth - focus) * amount * 2.0
# — Muse Cape (complete rig lane B)
