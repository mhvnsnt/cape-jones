# Cape Jones Ep1 (2D) PURPLE LOT — edit skeleton v1 ($0, no credits spent)

Built 2026-12-16 from the finish pack at
`~/workspace/higgsfield-anime-pipeline/cape-jones-ep01-2d/` and the locked
boards in mhvnsnt/cape-jones `production/2d-parking-lot/boards/`.
Real 2D board stills only — no 3D/2.5D, no generation, no sign-ins,
no purchases, zero credits. This is the timed animatic/edit skeleton the
generated shots will replace in-place; it is not the rough cut yet.

## File

`cape-jones-ep01-2d_PURPLE-LOT_edit-skeleton_v1_1920x1080.mp4`
1920×1080, 24fps, 480 frames, **20.000s** (ffprobe-verified), H.264 + silent
AAC track (silent on purpose — the one line is the owner's recorded voice
only, never synthesized; the silent track is where his recording drops in).
Caption: `cape-jones-ep01-2d_PURPLE-LOT_edit-skeleton_v1.srt`
("ah, that's better", 17.0–18.5s, at the pupil beat; not burned in).

Boards are native 2048×1152 (true 16:9), scaled to 1920×1080 with no
crop, no pad, no stretch — proportions untouched.

## Timing (BOARD-LIST frame ranges, hard cuts throughout)

| Board | Frames | Time in | Time out | Dur | Beat |
|---|---|---|---|---|---|
| CJ-PL-01 | f1–72 | 0.000 | 3.000 | 3.000s | Wide cold open, sodium-orange |
| CJ-PL-02 | f73–120 | 3.000 | 5.000 | 2.000s | Medium, hand drifts to remote |
| CJ-PL-03 | f121–168 | 5.000 | 7.000 | 2.000s | Cape-first arm raise |
| CJ-PL-04 | f169–205 | 7.000 | 8.542 | 1.542s | GLOVE GAG close-up, thumb on button |
| CJ-PL-05 | f206–312 | 8.542 | 13.000 | 4.458s | PURPLE HERO — whole lot purple |
| CJ-PL-06 | f313–379 | 13.000 | 15.792 | 2.792s | Arm down, smug no-pupil side-eye |
| CJ-PL-07 | f380–468 | 15.792 | 19.500 | 3.708s | Pupil button, eye contact, line lands ~17s |
| BLACK | f469–480 | 19.500 | 20.000 | 0.500s | Hard cut to black (SHOT_LIST S04 tail) |

Note on the black tail: BOARD-LIST gives board 07 f380–480 and says "hold,
then HARD CUT to black"; SHOT_LIST S04 times that as 6.5s picture + 0.5s
black inside its 7s. So board 07 is held f380–468 and the last 12 frames
are black, keeping the locked 480f/20.0s total.

## Start/end stills (frames/, 1920×1080 PNG)

- CJEP01-S01_start.png ← cj-pl-01.png · CJEP01-S01_end.png ← cj-pl-02.png
- CJEP01-S02_start.png ← cj-pl-03.png · CJEP01-S02_end.png ← cj-pl-04.png
- CJEP01-S03_start.png ← cj-pl-05.png ⚠️ PURPLE-ONLY (see gaps)
- CJEP01-S03_end.png ← cj-pl-05.png
- CJEP01-S04_start.png ← cj-pl-06.png · CJEP01-S04_end.png ← cj-pl-07.png

Source boards as pulled are in `boards/` (with BOARD-LIST.md); sha256 of
all 7 match BOARD-LIST exactly. QC frames + contact sheet in `qc/`.

## What's missing (plainly)

1. **S03 orange start frame** — does not exist. Board 05 is already purple,
   so S03_start is currently a copy of the purple board, and in this
   skeleton the purple shift reads as a hard cut at 8.542s (board 04 orange
   close-up → board 05 purple wide), not an orange→purple shift inside the
   shot. The orange version still needs drawing/grading from board 05
   before S03 generation (finish pack: grade/draw, $0 route). Not faked here.
2. **Owner voice line** — "ah, that's better" recorded by the owner only.
   Skeleton is silent with caption timing marked; voice drops in at ~17s
   with no picture re-edit.
3. **Generation go/no-go** — the 4 shots (S01–S04) are not generated.
   Ready-before-credits: nothing spent. Next step is the owner's call on
   the draft route (his Google AI Pro / Flow Frames-to-Video per finish
   pack) after he sees this skeleton + pack. Until then this animatic is
   the watchable proof of timing/order.

Not landed to GitHub in this lane — coordinator/user chat handles landing.
