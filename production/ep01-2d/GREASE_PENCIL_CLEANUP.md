# GREASE PENCIL CLEANUP — Cape Jones Ep1 2D PURPLE LOT

Generated video is raw material. Finish it the 2D way in Blender Grease
Pencil (core rig tool per `docs/2D-PARKING-LOT-PRODUCTION.md`; COA Tools 2
cutout rig where layered pieces exist). Cleanup fixes drift; regenerate
only when action/staging is wrong. Bar: drawn changes on twos at 24fps,
holds carry drawn micro-motion, never frozen, never slideshow. GP Tween /
RIFE inbetweens are owner-gated — never ship them as finished inbetweens
without his frame-by-frame eye-judgment.

## His layer order (docs/2D-RIG-LAYER-ORDER.md) — every shot, back to front

| # | Layer | Rule |
|---|---|---|
| 1 | Cape_Back_Main | Always bottom. One continuous piece, pinned at collar. |
| 2 | Leg_Back (upper, lower, knee cap) | |
| 3 | Leg_Front (upper, lower, knee cap) | Legs always under pelvis. Knee-feet: thigh turned in, knees not crossed, mirrored FootIn lowers. |
| 4 | Arm uppers (back, front) | Top of arm piece under cape collar. |
| 5 | Pelvis | |
| 6 | Cape_Collar | **Behind torso. Never covers chest.** (Mars v2 correction; old on-top order superseded.) |
| 7 | Torso_Chest | Over the collar. |
| 8 | Belt_Overlay | Remote lives at belt in S01. |
| 9 | Arm lowers + elbow caps | |
| 10 | Chest pass, then cowl pass | Cowl pass redraws **upper arm only**, only when arm raised past shoulder (>90°). Whole-arm cowl pass banned. |
| 11 | Neck | |
| 12 | Head_Front, then face pass | Head always on top. Comic-book face: brow, nose bridge, jaw, cheek plane. |

Rig source: `cape-jones-rig/sliced-clean-20261031` (clean-sliced, packs
A–G) + `locked-default-rig.json` (joint-locked-v6). **No square-crop hand
tooling ever** (Oct 31 law; V2 rejection cause) — every slice via
`slice_clean.py`, clean alpha along the art's own edges. Arms are one piece
each, pivot at shoulder ball, no added caps/discs. Known rig gaps to work
around, not hide: no elbow-bend piece (drawn bent-arm piece owed),
`remote_small.png` straight-edge re-slice owed, half-smile mouth redraw
owed. Idle law: arms DOWN, feet planted, no H-pose, arms alive not frozen.

Palette lock in cleanup: suit #FFFFFF (tint rim/glow only), cowl/logo
#3E1473, skin #E5B28C, cape #000000, rim 2–4px in scene light colour.
Yellow-cape/red-bands and navy/crimson/gold are alternates — never use.

## Per shot type

### Wide idle / hero hold (S01 wide, S03)
- Lock background plate (sodium / purple composite); animate Jones + cape
  only. Kill background swim, parked-car wobble, line boil.
- Cape: redraw settle/breathing keys on twos; cape leads any body move by
  a beat (cape-got-there-first). Wiggle 2 RTX only after its cape proof;
  strip-mesh bend is the proven fallback (clean-rig cut).
- S03 shift: if gen smears the colour change, replace with orange/purple
  plate crossfade (V1 f206–253 method, 48f) + GP cape settle. Suit must
  stay white through the blend; fix any yellow/purple suit tint frame by
  frame — rim only changes colour.

### Medium raise / lower (S01 medium, S02 raise, S04 medium)
- Check collar-behind-torso every frame the arm passes the chest; fix
  collar-over-chest with chest pass, upper-arm-only cowl pass past 90°.
- Remote: lock small plain black remote (no antenna nub, no gray
  multi-button variant from early poses); re-slice remote part clean.
- Gloves white and present in every normal/wide frame. Any bare hand
  outside S02 close-up = redraw, no exceptions.
- Cape-first timing: cape sweep key 4–8 frames before arm key.

### Hand close-up / glove gag (S02 close)
- Hand must read: five fingers, thumb clearly on button, drawn fingers —
  redraw GP hand keys over gen if fingers melt/merge; pose-03-press
  close-up panel is the locked reference. Bare hand ONLY here.
- Jones out of focus behind: keep background soft, do not sharpen into a
  second competing face. Click frame held 2–3 frames, then cut.

### Face / pupil button (S04 close)
- White pupil-less eyes until the button; smug side-eye (S04 medium) gets
  NO pupil — that is the smug beat, do not "fix" it.
- Pupil appears + rolls to audience, head still, half-smile held: GP
  drawn pupil dots (pupil_gag method) if gen rolls the whole head.
- Mouth: half-smile on the head's own line work; if mouth reads as lips,
  redraw from board 06/07. Lip sync (Rhubarb) only on owner's recorded
  line, only if mouth movement is wanted — nod + pupil can carry it.

## Cleanup pass order (each picked shot)

1. Import pick, lay over board key at 50% — silhouette/identity check.
2. Split into layer order above; fix collar, cape-bottom, legs-under-pelvis.
3. Redraw melted hands/face/remote keys; hold keys on twos.
4. Colour-match palette + rim; kill line boil and background wobble.
5. Export shot, watch full-size as video (movement proof is video, never
   stills), log fixes in manifest status → `final`.
