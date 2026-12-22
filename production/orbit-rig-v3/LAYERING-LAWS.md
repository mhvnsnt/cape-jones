# Cape Jones Layering / Depth Laws (Dec 22)

Owner law: layers have a permanent default order, but they are **not permanent
locks** — as frames/scene play, pieces move layers. Arms in front of torso
when in front, behind torso when behind; hand in front of face when in front,
behind head when hands go behind head. Machine-readable spec:
`assets/puppet/puppet.json` → `layering`.

## Default stack (front view, depth 0=back … 100=front)
| Depth | Piece |
|---|---|
| 0 | cape back |
| 10 | far arm (upper+forearm+hand) |
| 20 | far leg |
| 30 | pelvis |
| 40 | torso |
| 50 | near leg |
| 60 | head / hood |
| 70 | face pieces, masked (brows/eyes/mouth) |
| 80 | near arm |
| 90 | cape front parts (clasp, shoulders, wrap) |
| 100 | effects (smear, impact) |

Gaps of 10 are deliberate: inserts and overrides slot between without renumbering.

## Angle-bucket rules (yaw/pitch change the stack)
- **Front / 3Q-front:** default stack.
- **Side:** far limbs (10/20) hidden behind torso (40); near limbs 50/80; cape trails at 0.
- **3Q-back / back:** cape becomes frontmost body layer (85, covers torso);
  face pieces hidden; hood (60) under cape top edge.
- **Top-down pitch:** head/shoulders +10, legs −10, cape spreads behind (0).
- **Bottom-up pitch:** legs/cape hem up, head down; face stays 70 when visible.

## Pose rules (beat angle rules)
- Arm in front of torso → 80. Arm behind torso → 15.
- Hand in front of face → forearm/hand 75 (over face 70); split at elbow allowed.
- **Hand behind head → forearm/hand 55** (behind hood 60, in front of torso 40).
- Arm cross-body → crossing forearm 82, under-arm 78.
- Cape wrap → cape front 95, clasp 96, face still visible above wrap.
- Leg cross/step → stepping leg 50, planted 20; swap on contact frame.

## Animator overrides (beat pose rules; never edit the default stack per scene)
Layer keyframes: `{frame, piece, depth}` or `{frame, piece, mode: auto|front|behind}`,
held until next key. Scene level: character root vs foreground (110) /
background (−10) props. UI: index.html pose presets + per-piece
Auto/Front/Behind selects; Godot `set_layer_override(piece, depth)`.

## Cast
Same stack/laws every character. Cape layers only where a cape exists;
hair/hat takes the hood slot (60), face masked at 70.
