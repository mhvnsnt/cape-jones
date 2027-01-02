# Cape Ep1 V37 — full cutscene+fight render — Muse Fringe

Jan 1-2, 2027. Resumed V36 cutscene 133/764 frames to 764/764,
V36 facing-forward stair descent, turn face Cape, shadow mapping
key+lamp PCF ACES, collision/IK layer. Talk cutscene first,
verbatim lines only, no attacks after stairs, no combo counter,
HUD health/timer pops at marks, locked V34 fight segment
(Lars Cape left, King Pantera right, King chain ending, Pantera
wins) concatenated. Single cut 51.73s, 1280x720, 30fps, 1552 frames.

Verified before report: ffprobe h264 1280x720 30/1, full ffmpeg
decode to null DECODE_CLEAN, faststart. Eye-checked proof sheet,
elbow-flag frames, fight end.

Gate 764 frames / 1528 records: backward knees 0; 25 elbow sign
flags Pantera intro gestures frames 475-503, 604-638, eye-checked
normal cross-body/raised gestures, not backward-bent. Height
1.592-1.854 no crush, max hips jump 0.093. Collision sole
penetration max 2.3cm, 62 records over 2cm (toe over tread).

Defects plain: fight segment locked V34 composite (shadow discs,
not V36 shadow maps in fight), painter not in-engine, floor pink
strong, no voice/announcer, throat-slice/T8 Niagara not held,
T8/GTA5/Euphoria bytes 0 held exact gap.

Disk: quota wall hit during fight-frame extract; swept verified
V36 proof_frames (45M, fixed video kept) + caches only.

— Muse Fringe
