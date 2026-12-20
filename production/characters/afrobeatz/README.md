# AfroBeatz — character + "Took All My Hoes"

Status: NOT APPROVED pending owner verdict (2026-12-19 19:49 CST order).
Owner freestyle vocals, owner-named song and character. Nothing here is
canon or a build base until the owner approves in words.

## Character (owner spec verbatim substance)
AfroBeatz, one word with a Z. Rapper inspired by Afro Samurai, made in
Cape Jones style like Velvet, Roxie, Sable, Jerome, BROTHERMAN and Cape
Jones. Wrinkles, hard face, big lips, big afro with cloud tail, big
mutton chops, black samurai gi (not white), white hair, big gold katana
chain hanging diagonally upward toward one shoulder, black headband with
blue circle, white belt. Recolored original, not a copy.

- `concept/afrobeatz-turnaround.webp` front / 3-4 / side / back.
  SHA-256 d4ccec674cc8fd9694a7d0b675613b6e59401495ae80c1848a351db58877fbe8
- `sheets/afrobeatz-fla-exploded.webp` exploded FLA pieces: head, torso,
  pelvis/belt, gi skirt, sleeves, forearms, hands (open/fist/point),
  thighs, shins, shoes, katana chain, headband tails, mouths, eyes.
  No pivot dots on art, no square boxes. SHA-256
  3b59ae7d0da224eaf86df97495cc0beddf99c919d0f143c90b85ab882c894dfd
- Next on approval: dual Grease Pencil overlays (skeleton + full
  linework, separate and combined), canonical swap scale/pivots,
  broadcast rig contract gates, then rig build. Do not cut rig from
  concept art.

## Song
"Took All My Hoes" by AfroBeatz. Owner freestyle recorded
2026-12-19, 47.68 s stereo 44.1 kHz raw vocal
(`audio/took-all-my-hoes-vocals-raw.wav`, kept exact).
Mix V2 (`audio/took-all-my-hoes-mix.mp3`, 52 s, -14 LUFS target,
SHA-256 e73a9351f38f26833d7874349a9c97b852b0ef1f6836a410dc262a3416a95644)
over original beat (`audio/took-all-my-hoes-beat.wav`,
SHA-256 e85f8476384d43dee388a2174493fe4396d4fa150c36b5768dfc6200e7d8c605).
Build script `make_beat_mix.py` in repo folder. See
`docs/MUSIC-PRODUCTION-LEVELS.md` for flow/BPM analysis, vocal chain,
beat recipe, and V1/V2/V3+ methods to choose from.

## Mix V3 (owner Dec 19 20:07 CST order)
Autotune + deeper voice + more layers. Free route (owner owns Terrace
autotune; this render uses free pitch-detect + Rubber Band, no paid
plugin): f0 tracked per frame (median 206.6 Hz), each 8th-note chunk
at 90 BPM snapped 92% to nearest D natural minor note, 103/144 chunks
corrected. Layers: lead + presence, detuned doubles L/R, echo throws
(8th + quarter), slap, deep octave stack -12/-24/-36 semitones
(about three octaves deeper layer, lowpassed, blended under lead so
words stay clear). Vocal offset 1.37 s over V2 beat, -14.8 LUFS,
true-peak trimmed. Files: `audio/took-all-my-hoes-mix-v3.mp3`
(SHA-256 e437163fb878ed3a63842f0fac2f63abff1b56f2b0901e3a33d0806acec10c09),
`audio/took-all-my-hoes-deep-octave-layer.mp3`,
`audio/v3-autotune-report.json`, build `make_v3_mix.py`.
Status NOT APPROVED pending owner ear verdict.
