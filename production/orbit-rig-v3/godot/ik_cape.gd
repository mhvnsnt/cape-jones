extends Node2D
## Cape Jones IK + cape deformer — Godot 4 spec/impl (lane puppet-systems).
## Mirrors assets/puppet/ik.js + cape-deformer.js exactly (measured pivots,
## elbow-down pole rule, pinned-collar cape mesh, LAYERING-LAWS depths).
## Pieces: assets/pieces-limb-isolated/*.png, pivots in its manifest.json.
## Default eyes all-white NO pupils; pupils-* = expression only.

const JOINTS := {
	"neck": Vector2(322,235), "waist": Vector2(322,640),
	"shoulder_L": Vector2(140,340), "elbow_L": Vector2(125,525), "wrist_L": Vector2(125,775),
	"shoulder_R": Vector2(505,340), "elbow_R": Vector2(520,525), "wrist_R": Vector2(525,775),
	"hip_L": Vector2(250,730), "knee_L": Vector2(240,1000), "ankle_L": Vector2(220,1315),
	"hip_R": Vector2(400,730), "knee_R": Vector2(410,1000), "ankle_R": Vector2(430,1315)}
const BONES := {"upperArm":185.6, "forearm":250.0, "thigh":270.2, "shin":315.6}
const LIMITS := {"shoulder":[-170,170], "elbow_L":[-150,10], "elbow_R":[-10,150], "hip":[-120,120], "knee":[-150,10]} # signed for renderer convention, see ik.js
const CAPE_ATTACH_L := Vector2(180,300)  # measured collar band
const CAPE_ATTACH_R := Vector2(465,300)
const CAPE_COLS := 6
const CAPE_ROWS := 8

func bone_angle(from_p: Vector2, to_p: Vector2) -> float:
	# degrees from straight-down, clockwise on screen (ik.js convention)
	return rad_to_deg(atan2(to_p.x - from_p.x, to_p.y - from_p.y))

func solve_two_bone(root: Vector2, target: Vector2, l1: float, l2: float, pole: int) -> Dictionary:
	var d := clampf(root.distance_to(target), absf(l1-l2)+0.01, l1+l2-0.01)
	var u := (target - root).normalized()
	var a := (l1*l1 - l2*l2 + d*d) / (2.0*d)
	var h := sqrt(maxf(0.0, l1*l1 - a*a))
	var mid := root + u*a + Vector2(u.y, -u.x) * pole * h
	var end := root + u*d
	return {"mid": mid, "end": end, "ang1": bone_angle(root, mid),
		"ang2": bone_angle(mid, end), "bend": bone_angle(mid, end) - bone_angle(root, mid),
		"reached": absf(d - root.distance_to(target)) < 0.01}

func solve_arm(side: String, wrist_target: Vector2) -> Dictionary:
	var root: Vector2 = JOINTS["shoulder_" + side]
	# elbow-down pole rule (anatomical reach/punch/hand-on-hip)
	var m1 := solve_two_bone(root, wrist_target, BONES.upperArm, BONES.forearm, 1)
	var m2 := solve_two_bone(root, wrist_target, BONES.upperArm, BONES.forearm, -1)
	var r: Dictionary = m1 if m1.mid.y >= m2.mid.y else m2
	var rest1 := bone_angle(root, JOINTS["elbow_" + side])
	var rest2 := bone_angle(JOINTS["elbow_" + side], JOINTS["wrist_" + side])
	r["shoulder"] = clampf(-(r.ang1 - rest1), LIMITS.shoulder[0], LIMITS.shoulder[1])
	r["elbow"] = clampf(-(r.bend - (rest2 - rest1)), LIMITS["elbow_" + side][0], LIMITS["elbow_" + side][1])
	return r

func solve_leg(side: String, ankle_target: Vector2) -> Dictionary:
	var root: Vector2 = JOINTS["hip_" + side]
	var pole := -1 if side == "L" else 1  # knees point outward, front view
	var r := solve_two_bone(root, ankle_target, BONES.thigh, BONES.shin, pole)
	var rest1 := bone_angle(root, JOINTS["knee_" + side])
	var rest2 := bone_angle(JOINTS["knee_" + side], JOINTS["ankle_" + side])
	r["hip"] = clampf(-(r.ang1 - rest1), LIMITS.hip[0], LIMITS.hip[1])
	r["knee"] = clampf(-(r.bend - (rest2 - rest1)), LIMITS.knee[0], LIMITS.knee[1])
	return r

## Cape mesh deformer: vertex offset for grid (u,v), v=0 collar pinned, v=1 hem.
## Presets idle/walk/fight/wrap/fall in cape-deformer.js CAPE.presets.
func cape_offset(u: float, v: float, t: float, p: Dictionary, body_vel := Vector2.ZERO) -> Vector2:
	var depth := v * v
	var sway := sin(TAU * p.swayHz * (t - p.lag * v) + u * 2.4) * p.swayAmp
	var belly := sin(PI * u) * p.billow
	var dx := (sway + p.wind * 150.0 * depth) * depth + belly * (u - 0.5) * 90.0 * v \
		- body_vel.x * p.lag * depth * 0.6
	var dy := -p.lift * 260.0 * depth - belly * 46.0 * v \
		+ cos(TAU * p.swayHz * (t - p.lag * v) + u * 2.4) * p.swayAmp * 0.35 * depth \
		- body_vel.y * p.lag * depth * 0.4
	return Vector2(dx, dy)

## Build Polygon2D cape: grid CAPE_COLS x CAPE_ROWS over cape piece (632x1199),
## UV = rest grid, polygon = rest + cape_offset. z_index = 0 (cape back),
## 85 back view, 95 wrap (LAYERING-LAWS). Foster skew: shear hem by 0.12*depth.
func cape_polygon(t: float, p: Dictionary) -> Dictionary:
	var pts := PackedVector2Array(); var uvs := PackedVector2Array()
	for r in CAPE_ROWS:
		for c in CAPE_COLS:
			var u := float(c) / (CAPE_COLS - 1); var v := float(r) / (CAPE_ROWS - 1)
			var rest := Vector2(u * 632.0, v * 1199.0)
			pts.append(rest + cape_offset(u, v, t, p) + Vector2(0.12 * v * v * 100.0, 0))
			uvs.append(rest)
	return {"polygon": pts, "uv": uvs}
# Cycles: assets/puppet-systems/cycles.json (idle24/walk16/fight16/cape12, 12fps
# graphic-symbol sync: frame = int(t*12) % frames). Lip-sync: lipsync.js map.
# — Muse Cape
