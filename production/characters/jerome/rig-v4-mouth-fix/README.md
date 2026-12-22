# Jerome rig v4 mouth-placement fix — APPROVED Dec22 09:50 CST by owner thumbs-up reaction on proof video

Owner verdict Dec 21, 2026 23:06 CST on Jerome rig v3 proof: **DISAPPROVED for mouth placement only; everything else good.** Mouth floating too much to the side/off his face, center it better with computing and zoom, teeth showing, show fixed version.

## Fix (mouth only, nothing else changed)
- All v3 art, pivots, poses, wrists, no-crop-window render unchanged.
- Face center computed by pixel symmetry search on front figure: **x=294.0** front px.
- Native mouth dark components: bbox x276–312, y244–263, center **(294.0, 253.5)**.
- Old pivot (285,256) was **9.0px left, 2.5px low**; v3 also centered the mouth by image box, so the teeth themselves landed off-center inside the native lips.
- Grill swap now anchored by **teeth bbox center** on mouth target (294.0, 253.5), rotated about head pivot with head tilt. Registry: `mouth-registry.json` (grill teeth span 44px, laugh 50px front space).
- Tighter clean-alpha grill piece from same existing art: `pieces/mouth_grill_centered.png`, border alpha 0, covers native mouth, nose visible, diamond grill reads.

## Gate
- Mouth frames checked: 58; max center error **0.40 front px**.
- No-crop-window: 80 frames, border alpha max 0, min margin 316px.
- Proof: `proof/before-after-talk-face.jpg`, `proof/before-after-laugh-face.jpg`, `proof/before-after-raise-face.jpg`, `proof/poses-v4-mouth-fix.jpg`, `renders/jerome-rig-v4-mouth-fix-proof.mp4` (80 frames @8fps, teeth held).
- Status: **APPROVED Dec22 09:50 CST** (owner thumbs-up reaction on renders/jerome-rig-v4-mouth-fix-proof.mp4, landed b163d7dd484f). v3 mouth pivot (285,256) superseded/retired for Jerome mouth placement; v3 DISAPPROVED mouth placement only Dec21 23:06 CST, everything else good. Jerome sheet v3 and voice v3 are not approved by this reaction.
