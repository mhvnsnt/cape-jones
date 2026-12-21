# EP01 Immortal Qombat — Announcer (Western Heart) coordination

Owner Dec 21 00:14 CST: Pantera fight announcer lines sent to Western Heart
chat; wire into the episode once mixed by Western Heart chat; use here in
Immortal Kombat since Immortal Kombat is the Cape Jones version of Western
Heart.

## State

- Raw announcer bank received: **69 owner lines**, inventoried with event,
  duration, bytes, sha256 in `announcer-manifest.json`.
  Events: round-call 11, fight-call 1, ko 2, perfect 1, sudden-death 2,
  win 2, lose 3, pre-fight 3, near-death 4, secret-maneuver 2,
  missed-counter 1, kill-ko 3, finisher-call 12, hard-hit-reaction 16,
  laugh-growl 3, announcer-reaction 3.
- Cue map wired on approved-mix assembly (69s; fight-v2 46–61s, arena pose
  61–69s): pre-fight 46.0, Round 1 48.5, Fight 50.0, clean-hit reaction
  53.0, hard-hit reaction 56.0, near-death 59.0, K.O. 61.5, winner 63.5.
- Wiring proof `proof/ep01-announcer-cue-wiring-proof-PREMIX.mp4` uses RAW
  lines only to prove timing/ducking. **Not final audio.**
- Final: Western Heart chat mixed bank swaps in at the same cue times and
  filenames via `attach_mixed_announcer.py <mixed-bank-dir> <episode.mp4>`.
  Owner vocal track (starts at title card) untouched; announcer sits only
  in the fight segment.
- NOT APPROVED pending owner verdict.
