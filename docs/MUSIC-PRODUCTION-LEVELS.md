# Music production levels — Cape Jones (2026-12-19)

Owner direction 19:45 + 19:51 CST: freestyle mix/master with a real
rapper vocal chain, BPM/flow analysis, beat with real-instrument feel in
TM88 / Metro Boomin / Lil Peep style lanes, pull and wire industry
open and closed apps, Ivana vocaloid and music repos, document levels
V1 existing method, V2 this method, V3+ other ways, owner chooses.
No em dash in public copy.

## Flow analysis: "Took All My Hoes" freestyle
- Raw vocal 47.68 s, stereo 44.1 kHz, mean -25.4 dB, peak -1.5 dB,
  RMS 0.048. Quiet room take, lots of headroom, no clipping.
- Onset-envelope autocorrelation peaks at 90 BPM (89 to 90.5 cluster),
  then 77, then 95. Read: flow sits around 90 BPM felt time, which is
  180 double-time grid. Phrases land in long runs with breath gaps near
  20.1, 29.5, 40.9, 46.0 s.
- Comparable flow lane (style reference only, original performance):
  half-time Southern trap cadence, end-of-bar punchline pauses, the
  pocket TM88 and Metro beats are built for, with emo melodic space
  around it like Lil Peep records. Not a clone of any artist.
- Beat therefore built at 90 BPM felt, D minor, so drums breathe under
  the runs instead of racing them. Re-grid to 140 to 150 double-time
  is a V3 option if owner wants faster trap bounce; vocal would need
  time alignment per phrase.

## V2 beat recipe (this mix)
Original beat, no samples from any pack or artist:
- Emo guitar arpeggio (Karplus-Strong pluck) Dm, Bb, F, A, wide pan,
  Lil Peep lane space.
- Sparse dark piano motif, minor tension, Metro lane restraint:
  short phrase, lots of silence.
- Half-time trap drums: syncopated kick, snare/clap on 2 and 4 at
  90 felt, 16th hats with end-of-bar rolls, TM88 lane bounce.
- Tuned 808 following chord roots D, Bb, F, A with pitch steps.
- Script: `production/music/took-all-my-hoes/make_beat_mix.py`
  (numpy synthesis, deterministic seed). Honest limit: synthesized
  instruments, not recorded real instruments or commercial packs.
  Real-instrument and pack routes are V3 below.

## V2 vocal chain (this mix)
ffmpeg chain, documented so any agent reproduces it:
highpass 80 Hz, afftdn noise reduction, EQ cut 250 Hz, presence
3.5 kHz, air 8 kHz, compressor 4:1 threshold -18 dB makeup 6 dB,
limiter 0.89, slap echo throws (180/360 ms at low level), beat ducked
under vocal by level, master loudnorm -14 LUFS, true peak -1.
Vocal delayed 1.333 s (2 beats at 90) so beat intro sets pocket first.
Owner verdict decides: keep, re-mix, or owner re-records.

## Levels to choose from
### V1 existing method (already in repo)
Generated/carried scene tracks saved as named songs (Three Girls
Dancing), owner recorded voice over authored animation, generated SFX
kept, generated voice removed for owner voice. Fast, proven in cuts.
### V2 this method (landed with AfroBeatz)
Owner freestyle vocal + original scripted beat + documented vocal
chain + loudnorm master, BPM/flow measured first, stems kept
(raw vocal, beat, mix). Free, deterministic, agent reproducible.
### V3 real instruments and packs
Record or license real guitar/piano/drums and commercial drum packs
(TM88/Metro style kits are style references; use only packs we own or
free/royalty-free kits with license logged). DAW session in Ardour or
REAPER, stems and MIDI in repo. Needs owner money word for paid packs.
### V4 vocaloid and voice production
Ivana vocaloid and Mochi tower Cape Jones vocaloids/synthesizers for
female voices, owner voicing everyone with mixing/mastering/vocal
change production, human-prosody voice weights stored once with
per-character registry and owner pick by ear. See
docs/VOICE-AND-MUSIC-DIRECTION-2026-12-19.md.
### V5 full studio pipeline
Ardour (recording/mixing) or LMMS (beat making) or REAPER (paid,
cheap, Linux native) as session home; Surge XT/Vital synths, LSP/Calf
plugins, Hydrogen drums, Dragonfly reverb, RNNoise cleanup. Closed
industry options if owner chooses: FL Studio, Ableton, Logic, Pro
Tools, Waves/UAD chains. Wire chosen stack into repo registry with
licenses, presets, and session templates so agents never re-ask.
Open tools verified in current roundups: Ardour and LMMS as free
DAWs, Surge XT free synth, Hydrogen drum machine.

## Rules
- Owner vocals are canon source, never replaced by generated voice
  without owner pick by ear.
- Every named track registers in production/music/TRACK-REGISTRY.md
  with stems, hash, BPM, key, method level.
- Style references name a lane, never copy an artist recording,
  melody, or pack we do not own.
- Free routes first, paid packs/apps only on owner money word.
