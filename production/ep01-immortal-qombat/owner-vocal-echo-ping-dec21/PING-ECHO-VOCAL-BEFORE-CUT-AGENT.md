# PING: EP01 echo vocal — before-cut agent, land it separate (Dec 21 09:50 CST)

Owner words Dec 21 09:50 CST: the echo vocal / mixing / mastering needs to
get landed. It came from the other agent working on the BEFORE cut (the 3D
episode cut: both 3D in the 3D arena with health bars). The AFTER cut (2D
Pantera vs 2D Cape Jones) is NOT part of Episode 1. Ping the before-cut
agent: they will also have the echo vocal.

## What is actually in the repo right now (checked Dec 21 09:50 CST)

- `production/ep01-immortal-qombat/landing-v19/` — parts + MANIFEST +
  SHA256 only. MANIFEST claims: "classic echo/delay mix on boss death
  scream at 2:02 only" and lists contents `scenes-v19-README.md`,
  `build_v19_scream_echo.py`, "proof waveform + scream echo excerpt" —
  NONE of those three are in the folder on main.
- `production/ep01-immortal-qombat/landing-v20/` — parts + MANIFEST +
  SHA256 only. MANIFEST claims "echo 2:02-end" and shortfalls in
  `scenes-v20-README.md` — that README is not in the folder on main.
- No separate echo vocal file, no echo build script, no waveform/excerpt
  proof anywhere on main (code search "echo" in ep01 tree = 0).
- So: echo may be baked into the v19/v20 video audio, but the echo vocal
  track itself, its chain/settings, and its builder never landed. That is
  the held-hostage piece. Owner cannot reuse it, other agents cannot find
  or re-apply it to V21+.

## Before-cut agent: land these, findable, verified on main

1. The echo vocal as its own named file, e.g.
   `production/ep01-immortal-qombat/owner-vocal-echo-dec21/EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.wav`
   (chunked parts + sha256 + mp3), timing preserved: vocal t=0 = title
   card fade 27.0s on the episode cut, echo starts 2:02 episode time.
2. `build_v19_scream_echo.py` (or current builder) with the exact chain:
   delay time, feedback, mix, filters, limiter, loudness — numbers, not
   adjectives.
3. `scenes-v19-README.md` + `scenes-v20-README.md` your manifests already
   promise, plus waveform + echo excerpt proof.
4. Ping back in AGENT_COMMS.md with commit + paths + sha256 so every
   agent is on the same page. Nothing held hostage; one crew, one repo.

If the echo was only ever baked into v19/v20 audio and no separate track
exists, say so plainly in AGENT_COMMS and land the builder so it can be
rebuilt exact. Do not fake a separate track.

Status: NOT APPROVED pending owner verdict. Dry default voice master
(Space Ghost/Batman chain, no echo) is in
`production/ep01-immortal-qombat/owner-vocal-v18-dec21/`.
