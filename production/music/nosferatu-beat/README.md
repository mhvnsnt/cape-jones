# Nosferatu beat (owner order 2026-12-20 09:17 CST)

Status: NOT APPROVED, pending owner ear verdict. He records vocals after beat approval.

## Owner rules logged verbatim substance
- AfroBeatz "Took All My Hoes" is NOT an artist release; show material only until he makes it an actual song.
- "Three Girls Dancing" is NOT an artist release; Cape Jones show soundtrack only.
- Nosferatu synth track becomes a Playboi Carti / Destroy Lonely style rap beat: producer-pack drums in TM88 / Metro Boomin / Southside 808 / Lil Peep lane, industry mixing/mastering, real 808/bass/rumble, switch-ups, beat switches, tempo-feel switches, unpredictable but streamlined mainstream-underground catchy. Study popular song structure, no AI slop beat. Vocals recorded by owner after.

## Beat
- Source: approved Nosferatu t01 synth track, sha256 7ad769340f72523252a98dffa216cf0a5b0a895566eef9c60356547bc57dfa65, measured ~85 BPM felt / 170 double-time grid, C minor area, bass movement C / Ab / G.
- 56 bars, 2:40. Arrangement: intro 4, hook 8, verse 16, switch 8 (source pitched down 2 semitones, lowpassed, sparse triplet hats, extra snare), hook 8, verse2 8 (different source section), outro 4.
- Drums/808 from lawful free packs only, no pirated paid packs, no artist pack claimed:
  - Clipabay Free Drum Kit, CC0 public domain, https://clipabay.com/free-drum-kit , zip sha256 01511f2f9669b2a2dce0fa92122c66185c10d5948d291d24d1455e053e489d45
  - Audizer Crate Diggers, royalty-free commercial use, no resale of raw samples, https://audizer.com/free-drum-kits/crate-diggers/ , zip sha256 1e0b0b8e20fd4e90d8e1766e698b6f0c1286333af87ba0b4bfa3c8663e7ce35c
  - Raw pack files are not redistributed in this repo; source/license recorded here, sounds used in the beat.
- Production: half-time snare/clap stack beat 3, syncopated kick, tuned 808 locked to kick with end-of-bar slides, 16th hat bursts and triplet rolls on 170 grid, open hats, rim/cowbell/perc bounce, crash/reverse transitions, source highpassed 170 Hz and stereo widened, sidechain duck under kick/808, 808/drum saturation, glue compression, soft-clip ceiling.
- Masters: `nosferatu-beat-master.mp3` loudnorm target -10 LUFS / TP -1 (mean -10.1 dB, max -0.6 dB measured), sha256 70a7552e082070501ded027f07293789521a550596920e755c866707e9516ff3. `nosferatu-beat-vocal-ready.mp3` -14 LUFS target for recording, sha256 d685f1ac3e76b22bec71dec7a79bb236c35f1c560d3be03ac6963923ad89e3ba.
- Build script `make_beat.py` reproduces premaster and stems (music/drums/808) from source + packs.
