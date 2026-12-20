# TikTok Dance V1 LOCK + V2 Mocap — 2026-12-20

Mars order 2026-12-20 14:18 CST: save current dance as Version 1 so Cape can always do this dance; study source, mocap, transfer cleanly to 2D rig, more of the dance/movements in Version 2.

## V1 LOCKED — never overwrite
- `cape-jones-tiktok-dance-V1-LOCKED-20261220.mp4` — 720x1280, 24fps, 7.92s, 2,207,767 B, md5 `ab9ca708ec40acc8f56c0df2a20a21a4`
- This is the exact clip Mars saw. Checkpoint rule: new versions get new dated files.

## Source studied
- @fsabo6 video 7720864288553880846, "Yah we pawty #german #rap #satire", song German Flow by biz, 7.94s, 720x1280.
- Re-downloaded free via tikwm public API (TikTok sign-in server-error blocked).

## V2 mocap
- `cape-jones-tiktok-dance-V2-mocap-20261220.mp4` — 720x1280, 24fps, 7.92s, exact source audio segment.
- MediaPipe Pose 0.10.21 (free): 223/238 frames tracked at 30fps, landmarks + rig angles saved (`mocap-rig-angles-20261220.json`), 5-frame smoothing.
- Transfer: person right arm/leg -> Cape screen-left, person left -> screen-right; angles measured from straight-down, applied about approved elbow balls (Arm_Front ~62,222 / Arm_Back 99,222) and knee balls (95/100,314), shoulders 430/670,445, hips 470/615,740 on 1100x1500 stage. No guessed placement.
- Peg order: cape-back < legs (shins/boots in front of cape) < pelvis/collar/torso/belt < arms snapped above torso < neck/head. Baked clean mouth, exactly two eyes, no burn-in labels.
- Honest limit: source is mostly waist-up, leg landmarks low-visibility, leg angles clamped geeky range; V2 arms/torso/bob follow mocap closely, legs are mocap-clamped not exact steps.
- Builder: `build-tiktok-dance-v2-mocap-20261220.py` (venv: mediapipe==0.10.21 pillow numpy; Tasks API 1.5 needs libEGL missing on VM).
- Approval 0/1 — Mars verdict owed.
