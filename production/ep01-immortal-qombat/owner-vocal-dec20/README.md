# EP01 OWNER VOCAL TRACK — attach this (Dec 20 23:58 CST)

Owner recorded Cape Jones Episode 1 lines while watching the episode.
Timing is performed to picture: **vocal t=0 aligns to the title card**
("Cape Jones" across screen at end of cold open, owner says "Cape Jones"
title intro first, then all lines at performed timing). DO NOT trim,
time-stretch, or re-time. Never synthesize Cape voice; this is it.

## Files (this folder)
- `EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.wav`
  USE THIS. Chunked `.part-00..02`, reassemble:
  `cat EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.wav.part-* > EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.wav`
  107.839751s, 19,023,010B, sha256
  773f540f217410a471be92bc053e19be3d90cd82dcffc901c4631a443f493e8f
  Same file as .mp3 (192k) for quick listen, sha256
  25cee50e385815743bf68a1e6352b274705983c59bf3141fd9c6200b1489e973
- `EP01-Cape-Jones-OWNER-VOCAL-RAW-starts-at-title-card.wav`
  Owner raw exact, chunked `.part-00..02`, 107.839751s, 19,022,976B,
  sha256 1254f2ec28e500312428f2a037a1dbe682aa94ff10673c1bec5adb081ffe9b84
  Source upload: cape_Jones_episode_1_dialogue_starts_at_title_card_0_ij2m.wav
- `proof/ep01-assembly-with-owner-vocal-from-title-card-proof.mp4`
  Chunked. 69s approved-mix assembly, mastered vocal placed at its
  title card (30.0s), episode audio ducked to 0.35 under vocal.
  sha256 3d9479886c998fa97008066b7aa35e1f5c805899b7f6a74a4de277664b2b6e9a
  Proof only: assembly is 69s, vocal is 107.84s for the full cut
  (partial scenes v5 1:57 / v8 132s), so proof carries first ~39s of
  lines. Full attach happens on the full episode cut when landed.

## Mix/master chain (timing untouched, duration identical to raw)
Highpass 75Hz, -2dB @300Hz, +2dB @3.5kHz presence, compressor
-18dB threshold 3:1 attack 5ms release 150ms, +6.5dB, limiter ceiling
-1.5dBFS. Measured: raw -23.35 LUFS integrated, TP -2.0, mean -29.8dB,
peak -2.2dB. Mastered mean -25.2dB, peak -1.5dB. First speech segment
0-0.64s (title line), pause, lines continue; silencedetect checked.

## Attach instructions for the episode agent
1. Reassemble mastered wav, verify sha256 above.
2. Place vocal t=0 at title-card start frame of the final cut.
3. Duck music/SFX under vocal, keep vocal front.
4. Status: NOT APPROVED pending owner ear verdict on mix + attach.
