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

## v1/v2 saved named + v3/v4 rage (owner verdict 2026-12-20 12:04 CST)
Owner: likes v1 better than v2; save both named by difference, downloadable,
in repo, may publish/make songs later, not song beat yet. Build v3+v4 faster
BPM like Destroy Lonely ship her off / Carti JumpOutTheHouse, middle or
switch; better instruments/mixing/mastering/chains, more rage Carti/Lonely;
generic drums rejected; get TM88/Metro/808 Mafia/Southside/Lil Peep packs.
- Refs: SHIP HER OFF 125 BPM, JumpOutTheHouse 144 BPM. v3=135 BPM middle,
  v4=tempo-switch 125<->144 sections. 56 bars ~1:43, C minor Cm-Cm-Ab-G.
- Saved: nosferatu-v1-loud-master-170grid-liked-best.mp3 (loud, liked best),
  nosferatu-v2-vocal-ready-quieter-recording-level.mp3 (quieter recording).
- v3/v4 master+vocal-ready mp3s named in full in this folder; masters
  measured -9.4 LUFS TP~-0.8, vocal-ready -13.8 LUFS. WAV masters held in
  workspace out/ (repo mp3 to keep pushes landing on busy main).
- Named-pack truth: TM88/Metro/Southside/808 Mafia kits found paid ($5
  Lunch77) or leaked uploads; none pirated/bought. Legit free rage kits used:
  CRATE Rage Distortion royalty-free crate.hiphop/packs/rage-distortion
  zip sha256 fe7e1e9daf8f4621a5152fcb0c220a307e25ed37af8c4fb25ecc39559742bf79
  (wavefolded/clipped 808s C/Eb/G/Bb, hard kick, sharp snare/clap);
  Audizer Blown Fuse royalty-free audizer.com/free-drum-kits/blown-fuse
  zip sha256 4b41448be7d470c771a4c16b1fe45a782564e6a8dd318cba6093378e54332509;
  Clipabay CC0 crash/cowbell. Raw samples not redistributed.
- Instruments/chains: detuned saw rage lead+octave, FM bells, distorted
  guitar power chords, pads, Nosferatu source stretched/chopped; EQ,
  saturation, chorus, ping-pong delay, convolution reverb, sidechain,
  drum-bus drive, 808 sub+growl slides/octave pops, glue comp, soft-clip.
  Build make_beat_v34.py. v3/v4 pending owner ear verdict.

## Owner ranking 2026-12-20 14:39 CST (saved all, ranked)
Chat order first/second/third/fourth = v1 loud master / v2 vocal-ready /
v3 rage 135 / v4 tempo-switch. Owner rank: second most, then fourth,
then first, then third. He may record vocals on them; mix/master actual
songs later. Ranked copies (mp3 in repo, WAV masters workspace out/ranked):
| Rank | Chat order | File | What it is |
|---|---|---|---|
| 1 | second | rank1-second-nosferatu-v2-vocal-ready-quieter-recording-level.mp3 | v2 quieter recording level, liked most |
| 2 | fourth | rank2-fourth-nosferatu-v4-rage-tempo-switch-125-to-144-master.mp3 (+vocal-ready, WAV) | v4 rage tempo-switch 125 SHIP HER OFF to 144 JumpOutTheHouse |
| 3 | first | rank3-first-nosferatu-v1-loud-master-170grid.mp3 (+WAV) | v1 loud master 170 grid |
| 4 | third | rank4-third-nosferatu-v3-rage-135bpm-master.mp3 (+vocal-ready, WAV) | v3 rage 135 BPM middle |

## Free producer packs pulled/wired 2026-12-20 (search harder order)
Registry packs-registry.json, loader packs.py, local cache
~/workspace/music-packs. Raw samples not in repo: licenses grant use in
songs, not raw redistribution.
- IN HAND Southside/808 Mafia: THP kit free since 2019, publisher states
  100% royalty-free inspired-by: 468 files, 404 WAV + 10 MP3 + 21 SF2 + 10 MIDI.
- IN HAND TM88: THP TM88 Nightmare free since 2017: 149 files, 81 WAV + 4 FLP;
  bundled VST dll not extracted/run. Vol2/3 paid, leaked copies skipped.
- Metro Boomin: THP free kit download-host blocked here, BVKER Drip free
  royalty-free 100 files challenge-blocked, Surge Free Metro email-gated.
  Registered exact source pages, live-browser pull owed, not claimed in hand.
- Lunch77 named kits $5 paid, Drive/Reddit copies unlicensed: none bought/pirated.
- IN HAND Metro/808 Mafia/Southside type: Clark Audio Ghost Trap free
  royalty-free (clarkaudio.com/free-trap-drum-kit): 84 audio, 83 WAV +
  1 MP3; 63 one-shots (8 808s, 9 kicks, 10 snares, 5 claps, 7 hats,
  7 hat accents, 5 open hats, 3 crashes, 4 perc, 4 snare rolls, 1 SFX),
  3 drum loops, 18 melody loops. Cache ~/workspace/music-packs/
  clark-ghost-trap-metro, loader packs.py keys metro/ghost/clark.

## Individual song titles (owner order 2026-12-20 15:26 CST)
Owner verbatim substance: "name these songs something other than Nosferatu
so they don't get mixed up with each other or with anything else they all
need their own individual names." Titles below are the names to use; rank,
chat order, original version and BPM stay in filename suffix so nothing
mixes up. Vocal-ready/WAV variants carry the same title. MP3s in repo,
WAV masters workspace out/titled (same convention as ranked).
| Rank | Title | Was | File |
|---|---|---|---|
| 1 | VELVET COFFIN | second, v2 vocal-ready 170 grid, liked most | rank1-velvet-coffin--second-v2-vocal-ready-170grid.mp3 |
| 2 | SWITCHBLADE TEMPO | fourth, v4 rage tempo-switch 125 to 144 BPM | rank2-switchblade-tempo--fourth-v4-master-125-to-144bpm.mp3 (+vocal-ready, WAV) |
| 3 | SIREN BLOOD | first, v1 loud master 170 grid | rank3-siren-blood--first-v1-loud-master-170grid.mp3 (+WAV) |
| 4 | MIDNIGHT STATIC | third, v3 rage 135 BPM | rank4-midnight-static--third-v3-master-135bpm.mp3 (+vocal-ready, WAV) |

## GothBoiClique lanes pulled/wired 2026-12-20 15:17 CST order
Owner: all Metro Boomin / Southside 808 / 808 Mafia / TM88 and Lil Peep
GothBoiClique / fish narc / nedarb type packs into repo wired, then more
beats. Raw samples stay local cache (use-in-songs licenses, no raw
redistribution); registry + loader + counts/hashes in repo.
- IN HAND Lil Peep/GothBoiClique: CR8TES Lil Peep Drum Kit free
  (soundpacks.com/free-sound-packs/lil-peep-drum-kit): 119 files, 115 WAV
  (808 14, kicks 12, snares 19, hats 4, extras 14, melodic 10, lo-fi
  legacy 43). CR8TES readme: free, kits for producers only; royalty terms
  not explicitly stated. Cache cr8tes-lil-peep-drumkit, keys
  lilpeep/gbc/gothboiclique/fishnarc/nedarb.
- IN HAND fish narc emo-lofi lane: Clark Faded Tapes Lofi Melodies free
  royalty-free: 35 WAV guitar/piano/chord loops. Keys faded/fishnarc-guitar.
- IN HAND nedarb cloud-trap lane: Clark Pulse Trap Melodies free
  royalty-free: 37 files, 35 WAV + 2 MP3 melody loops. Keys pulse/nedarb-cloud.
- IN HAND Southside/808 Mafia/Metro 808s extra: Clark SubZero free
  royalty-free: 26 tuned 808 WAV. Key subzero.
- Existing verified live: 808mafia/southside 404 WAV, tm88 81 WAV,
  metro/ghost/clark 83 WAV.
- Plain: no official free fish narc or nedarb kit exists found; Bandcamp
  releases are music, premium/leaked copies skipped. Adieu Lil Peep Guitar
  Loops 17+stems listed free, no direct link exposed, registered not in hand.
