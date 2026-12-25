# EP01 CAPE JONES VOICE-OVER IS HERE — USE THIS FILE

Owner sent it Dec 20 23:58 CST, confirmed Dec 21 01:39 CST:
the voice-over DID arrive and WAS mixed/mastered. If another agent
said it never made it, they missed this folder. It is landed here:

`production/ep01-immortal-qombat/owner-vocal-dec20/`

## USE THIS (default Cape Jones voice, Dec 21 chain)
- `EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3`
  SINGLE FILE, no chunks, 2.5MB, sha256
  f5a0166941313e960b24ce39336c1fbca0ec53ea00dc4ea3b0426f4f99503cbb
- `EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.wav`
  chunked `.part-00..02`, reassemble:
  `cat EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.wav.part-* > EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.wav`
  107.839751s, 19,023,010B, sha256
  d02923cff3a6f8fb8788f80d506a411e990978255277ba2f04550c5d0f1a74a7

## Timing — do not change
Owner performed all lines while watching the episode.
**Vocal t=0 = title card** (end of cold open, "Cape Jones" across
screen, owner says "Cape Jones" title intro first, then every line
at performed timing). DO NOT trim, time-stretch, or re-time.
Duration identical to raw: 107.839751s. Never synthesize Cape voice.

## Default voice chain (Dec 21 01:39 CST owner direction)
NOT the internal-monologue chain. Default Cape Jones speaking voice,
the kind of chain put on Space Ghost / Batman animated dialogue:
close, dry, authoritative, chest warmth, presence up front.
Highpass 70Hz; +2dB @120Hz chest; -2.5dB @350Hz box cut;
-1.5dB @800Hz; +2.5dB @3.2kHz presence; +1.5dB @8kHz air;
de-esser; compressor 3.5:1, threshold -20dB, attack 8ms,
release 180ms, makeup +4dB; 18ms room at 0.05 (barely there,
not monologue echo); limiter ceiling 0.70, level disabled.
Measured: raw -23.35 LUFS / TP -2.00. Mastered -17.95 LUFS
integrated, TP -2.29, LRA 6.3. Vocal sits front; duck music/SFX
under it in the episode mix.

## Also in this folder (earlier Dec 20 master, superseded by above)
- `EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.mp3/.wav.part-*`
  first mix, sha256 wav 773f540f217410a471be92bc053e19be3d90cd82dcffc901c4631a443f493e8f
- `EP01-Cape-Jones-OWNER-VOCAL-RAW-starts-at-title-card.wav.part-*`
  owner raw exact, sha256 1254f2ec28e500312428f2a037a1dbe682aa94ff10673c1bec5adb081ffe9b84
  source upload cape_Jones_episode_1_dialogue_starts_at_title_card_0_ij2m.wav
- `proof/ep01-assembly-with-owner-vocal-from-title-card-proof.mp4.part-*`
  attach proof on 69s assembly, vocal at title card 30.0s.

## Attach instructions for the episode agent
1. Use the DEFAULT-VOICE mp3 (single file) or reassemble the wav.
2. Verify sha256 above.
3. Place vocal t=0 at title-card start frame of the final cut.
4. Duck music/SFX under vocal, keep vocal front.
5. Status: NOT APPROVED pending owner ear verdict.
