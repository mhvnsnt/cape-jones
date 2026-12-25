# EP01 THE WALK — broadcast version (break clock)

The finished cut, laid out like a network half-hour: network ID, four acts, three
commercial pods (bump out → promos → bump back in), a terminal tag and a closing ID.

```bash
cd production/TRIPPEDD_EP01/broadcast
python3 build_broadcast.py            # ~12 min on CPU; --res 1920x1080 for a larger build
python3 gate_broadcast.py             # exits 1 on any failure, writes gate_report.json
```

- `clock.json` — the schedule. Act boundaries are timecodes in the finished cut
  (verified by scene detection against `../finished-cut/FINISHED-CUT-NOTES.md`).
  `removed_from_episode` lists the old in-episode pod that pod 3 replaces, so the
  gate can prove no episode content was lost.
- `build_broadcast.py` — re-encodes every unit to one format (30 fps, H.264, AAC
  48 kHz stereo; silent audio added where a source has none), checks each unit's
  length to 0.1 s, concatenates, and writes `build_report.json` with sha256 of the
  output, the clock, the builder and every unit's source file.
- `gate_broadcast.py` — 25 checks: structure (opens on an ID, tag then ID at the end,
  ≥3 pods, each 30–75 s, bump-out/promo/bump-in order, no promo twice), sources
  (exist, inside the repo, each promo passed its own gate, no forbidden name),
  coverage (acts + removed pod cover the episode, every act ≥120 s), render
  (unit lengths, total, no content lost, A/V sync, no black over 1.5 s) and
  provenance by sha256 — never by file times, because a git checkout rewrites mtimes.

Loudness is measured and reported (`episode_integrated_lufs_unmastered`, about
-18.6 LUFS) but **not** normalised: mastering is a later, separate pass the owner
asked to wire now and run when it's time. Promos are already at -24 LUFS.

Hard rules carried from the shows: never put Alisa, Western Heart, Tekken or
Concrete Dragon on screen (the gate checks the clock); Immortal Qombat picture
comes from the Western Heart game.
