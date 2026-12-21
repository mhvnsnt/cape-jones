# EP01 CAPE JONES ECHO VOCAL IS HERE — LANDED Dec 21

Owner Dec 21 09:50 CST: "Also the Echo vocal or whatever and the
mixing and mastering on that that needs to get landed."
Earlier audit (fight-upgrade-dec21) found the echo version had
NEVER landed in the repo. This pack is that echo vocal, rebuilt
from the landed default-voice master, mixed/mastered, and landed
findable here so every agent has it:

`production/ep01-immortal-qombat/owner-vocal-echo-dec21/`

## USE THIS FILE
- `EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.mp3`
  SINGLE FILE, no chunks, 2,661,741B, sha256
  415f27fff30f54d2547d3c2aed0e42194594e0ab1d3d3616814866be00e6b830
- Same name `.wav` chunked `.part-00..02` (8MiB parts), reassemble:
  `cat EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.wav.part-* > EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.wav`
  110.84s, 21,281,358B, 48kHz stereo, sha256
  84ef51650752a347c0a8b888b5a733e81475a52db20fefadfe75e52a245b1836

## Timing — do not change
Vocal t=0 = title card fade, episode 27.0s (owner Dec 21 01:43 CST).
Owner performed every line while watching: NO trim, NO re-time,
NO synthesize. Speech timing is identical to the default master.
File is 110.84s = 107.839751s speech + 3.0s echo tail only.

## Echo — where it starts
Episode 2:02 (122.0s) minus title card 27.0s = **vocal t=95.0s**.
Dry default Cape Jones voice (Space Ghost / Batman chain, NOT
internal monologue) from t=0 to 95.0s. Echo send ramps in over
1.5s from t=95.0s and runs to the end: band-passed send
(highpass 300Hz, lowpass 3500Hz), taps 280/560/840ms at
0.45/0.28/0.16, send level 0.85, dry voice stays full and front
the whole time. Master limiter ceiling 0.79, level disabled.
Measured: -17.70 LUFS integrated, TP -1.29, LRA 6.8
(dry default master was -17.95 LUFS / TP -2.29).
Segment check: 0-90s mean -23.4dB (same as dry), 95-107.84s
mean -20.9dB vs dry -22.4dB (echo present), 108-110.84s tail
max -38.5dB (echo decay after last line).

Source: `owner-vocal-v18-dec21/` default master mp3 sha256
f5a01669...03cbb / wav sha256 d02923cf...a74a7 (107.839751s).

## Attach (episode agent)
`python3 attach_echo_vocal.py <episode.mp4> <out.mp4>`
sha-verifies the echo mp3, places vocal t=0 at 27.0s title card
fade, ducks episode audio 0.35, video copied untouched.
For V19/V20 this echo master replaces the dry default master;
do not stack echo on top of a cut that already has vocal baked in
— attach to the pre-VO picture/audio or rebuild the mix.

## Proof
- `proof/echo-excerpt-vocal88s-to-end-echo-enters-at-7s.mp3`
  (episode 1:55 to end; echo enters 7s into the excerpt)
- `proof/echo-waveform-red-line-95s.png` (red line = echo onset)

Status: NOT APPROVED pending owner ear verdict.
