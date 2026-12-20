# AfroBeatz voice registry: draft vs official candidate

Owner order Dec 19, 2026 22:21 CST: save the current mix as the draft
of his voice and save that vocal chain for the draft; research what
octave Pop Smoke and RZA voices sit in and what octave the current
mix is in; take it down more octaves deeper and send the new one,
which may be the official voice.

## Measured answer
- Current draft lead: median f0 206.6 Hz, about G#3. Octave 3.
  The deep layers in V3 sat underneath at -12/-24/-36 semitones, but
  the lead itself stayed at original pitch, so it did not read deep.
- Pop Smoke: centre pitch about 95 Hz, about F#2. Octave 2.
  Measured lead range G#2 to F#4 across 18 songs, singing mostly
  C#3 to G3. Sources: onkey.fm vocal range analysis, voicechange.io
  centre pitch.
- RZA: centre pitch about 100 Hz, about G2. Octave 2.
  Estimated range C3 to A4, verification pending. Sources:
  voicechange.io centre pitch, HumMatch estimate.
- So the reference deep voices centre about one octave below the
  current draft lead.

## Draft voice (saved, not official)
- File: took-all-my-hoes-mix-v3.mp3
- Chain: free autotune snapped 92% to D natural minor, lead at
  original pitch, presence/air, detuned doubles L/R, echo throws,
  slap, deep octave stack -12/-24/-36 lowpassed under lead, over
  V2 beat, vocal offset 1.37 s.
- Status: DRAFT. Do not use as official default voice.

## Official candidate (pending owner ear verdict)
- File: took-all-my-hoes-mix-v4-deep-official-candidate.mp3
  SHA-256 c1f5b0786fd18d5daf2814c0737971742ba36785893588fbc0b961690ed15a3c
- Lead itself down 12 semitones (one full octave), formant shifted,
  median about 103.3 Hz, about G#2, octave 2, in the Pop Smoke and
  RZA centre zone. Autotune kept. Doubles, echo, slap, sub layers
  -24/-36 under. Stem: afrobeatz-voice-v4-deep-official-candidate-stem.wav
- Status: NOT APPROVED pending owner ear verdict. Becomes official
  only on owner word.

## Extra-deep variant (for ear comparison)
- File: took-all-my-hoes-mix-v4-extra-deep-2oct.mp3
  SHA-256 e36f398cc41bcf2fe9df88345b853a8510d03eeb0927a4a839cfb28dd5af7771
- Lead down 24 semitones (two octaves), median about 51.6 Hz,
  about G#1, octave 1.
- Lead down three octaves would centre about 25.8 Hz, below phone
  speaker and most hearing reproduction, so -36 stays as a sub
  layer under a clear lead instead of being the lead itself.

Build: make_v4_deep.py. Report: afrobeatz-voice-pitch-report.json.
Owner voices AfroBeatz himself; mixing, mastering and vocal change
build the identity. No generated voice replaces him.

## REJECTED voice zones (owner Dec 20, 2026 01:15 CST)
Owner verdict Dec 20, 2026 01:15 CST: neither Pop Smoke zone nor RZA zone is good, both too deep, distorted demon voices. Do not save either as a voice option. Both REJECTED / SUPERSEDED, do not use, do not re-present as selectable speaking or song voices. Files remain in repo history only as rejected renders. Draft song voice stays: took-all-my-hoes-mix-v3.mp3 lead G#3 206.6 Hz octave 3.

### Rejected zones as rendered (owner Dec 20, 2026 00:52 CST order, rejected 01:15 CST)
Owner: draft lead stays the song draft, it sounds cool on the clip.
Make the Pop Smoke zone and RZA zone so he can hear them and choose
one as the speaking voice if he asks. Neither zone is official or
approved until his ear pick. Owner vocal only, vocal-change chain.
- Draft song voice KEPT: took-all-my-hoes-mix-v3.mp3, lead G#3
  206.6 Hz octave 3.
- Pop Smoke zone: target centre 95 Hz F#2 octave 2, lead shift
  -13.45 semitones, darker drill chain, heavier sub.
  Song mix: took-all-my-hoes-mix-pop-smoke-zone.mp3
  Speaking sample (raw vocal, no autotune, no beat):
  afrobeatz-speaking-pop-smoke-zone.mp3
- RZA zone: target centre 100 Hz G2 octave 2, lead shift
  -12.56 semitones, drier mid-forward chain, more slap.
  Song mix: took-all-my-hoes-mix-rza-zone.mp3
  Speaking sample: afrobeatz-speaking-rza-zone.mp3
- Build: make_voice_zones.py. Report:
  afrobeatz-voice-zones-report.json with SHA-256 per file.
- Status: REJECTED / SUPERSEDED Dec 20, 2026 01:15 CST. Not selectable, not approved, do not use.
