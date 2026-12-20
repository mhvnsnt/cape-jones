# Jerome character voice v3 — Houston melodic (Wizard Gang Chatterbox weights)

Owner verdict Dec 20 2026 16:38 CST: v2 sounded British, not the Houston
melodic tone asked for. v2 SUPERSEDED by v3 candidate, do not use v2.
v1 Kokoro rejected earlier, superseded, do not use.

## Why v2 sounded British, and what v3 changed
- v2 ref was the opening excerpt of the owner vocal and lines were written
  formal/enunciated, exaggeration 0.70 / cfg 0.5: clean announcer read.
- v3 ref `jerome-ref-v3.wav`: steady melodic rap segment of the owner own
  vocal (Took All My Hoes, 14-26s), loudnormed, mono 24kHz.
- v3 lines written in Houston melodic cadence with ad-libs, original lines:
  "Yeaaah... it's Jerome, yeah. I don't chase the wave, nah... the wave
  chase me. Straight up!" / "Diamonds dancin', city lights glowin'... we
  outside tonight, yeah, yeah!" / "They counted me out, yeah... now look
  at the scoreboard. We up! Straight up!"
- Params: exaggeration **0.80**, cfg_weight **0.35** (laid-back pacing).
- Chain `chain.sh`: tempo 0.96, -1 semitone formant-preserved, autotune
  sheen (detuned double), slap delay throws, reverb, soft saturation,
  loudnorm -14 LUFS (measured sample -14.05 LUFS / -1.69 dBTP, 22.54s).
- Engine: Chatterbox TTS (ResembleAI/chatterbox, MIT), exact Wizard Gang
  Echo/Cipher/Static weights. Rendered wizard-gang-voice-pipe Actions
  run 50690045938, character=jerome, ref updated there to v3 ref.
- Original character voice in a Houston melodic style. No artist clone,
  no impersonation claim, original lines only.
- Status: NOT APPROVED pending owner ear verdict. If approved, locks as
  Jerome character voice, never changed unless owner says.

## Weights in-repo, no re-download
`weights-chunks/` (landed v2, unchanged) holds the full Chatterbox set in
32MiB pieces + manifest.json. Reassemble: `python3 reassemble_weights.py`,
then `python3 render_jerome.py "line" out.wav`, or queue in
wizard-gang-voice-pipe `render-queue.json` character=jerome.
