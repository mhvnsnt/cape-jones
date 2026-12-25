# EP01 vocal goes on V17 — title card fade 27s vocal start

Owner correction Dec 21 01:43 CST: the vocal was put on the WRONG
cut (69s approved-mix assembly proof). Correct target:
**EP01 PARTIAL scenes V17 full MP4**
(`production/ep01-immortal-qombat/` scenes V17, Immortal Qombat
with a Q). The 69s assembly proof is superseded, do not use it
as the episode attach.

## Cue
- **Title card fade at 27.0 seconds = vocal start.**
- Vocal t=0 (owner says "Cape Jones" title intro, end of cold
  open) lands at 27.0s in V17. Every line after that is at the
  timing owner performed while watching. No trim, no re-time.
- Episode music/SFX ducked to 0.35 under vocal, vocal front.

## Vocal file (default Cape Jones voice, Dec 21 chain)
`EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3`
107.839751s, 2,589,928B, sha256
f5a0166941313e960b24ce39336c1fbca0ec53ea00dc4ea3b0426f4f99503cbb
Default speaking voice chain (Space Ghost/Batman animated
dialogue style), NOT internal-monologue chain. -17.95 LUFS.
WAV master + raw in repo
`production/ep01-immortal-qombat/owner-vocal-dec20/`.
Never synthesize Cape voice. NOT APPROVED pending owner ear.

## Attach (one command when V17 file is in hand)
```
python3 attach_vocal_to_v17.py "EP01 PARTIAL scenes V17 full.mp4" \
  EP01-partial-scenes-V17-with-owner-vocal.mp4
```
Script sha-verifies the vocal, delays it exactly 27000ms,
ducks episode audio, copies video untouched.

## Exact state Dec 21 01:43 CST
V17 full MP4 was NOT found on cape-jones origin/main (tree shows
landing v5-v8, landing2 v9-v11, landing-v13; no v14-v17 folder)
and not on this machine. GitHub API rate limit hit 07:43 UTC,
so no API landing this turn. When the V17 agent lands the file
(or owner uploads it), run the one command above, eye/ear-check
title card at 27s, land output chunked + this README to
`production/ep01-immortal-qombat/owner-vocal-v17-dec21/`,
ping AGENT_COMMS. Do not substitute another cut.
