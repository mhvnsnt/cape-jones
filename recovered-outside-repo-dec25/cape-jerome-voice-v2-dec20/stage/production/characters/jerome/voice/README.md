# Jerome character voice v2 — Chatterbox (Wizard Gang weights)

Owner verdict Dec 20 2026 15:14 CST: v1 Kokoro `am_liam` pitch -2 REJECTED
("robot with a deep voice", no prosody, not the Wizard Gang high-level weights).
v1 SUPERSEDED, do not use.

## v2 (this folder)
- Engine: **Chatterbox TTS** (`ResembleAI/chatterbox`, MIT code+weights) — the
  exact high-level weights behind Wizard Gang Echo/Cipher/Static in
  `mhvnsnt/wizard-gang-voice-pipe` (Static exaggeration 0.70 / Cipher 0.85).
- Jerome defaults: exaggeration **0.70**, cfg_weight **0.5**.
- Reference: `jerome-ref-owner.wav` — owner own voice excerpt (Took All My Hoes
  vocal, 12s). Original lines only, Travis-inspired melodic Houston delivery
  style; not a clone of any artist, no impersonation claim.
- Chain: `chain.sh` — only -1 semitone formant-preserved (v1 -2 robot drop
  removed), detuned double, slap/reverb throws, loudnorm -14 LUFS
  (measured sample -13.43 LUFS / -1.74 dBTP, 13.79s).
- Sample lines: "Yeah... it's Jerome. I don't chase the wave, the wave chase
  me. Straight up!" / "Diamonds dancing, city lights... we outside tonight,
  yeah!" / "They counted me out... now look at the scoreboard. Yeah, yeah!"
- Rendered Dec 20 on wizard-gang-voice-pipe Actions (run 50681505519, PR #11
  merged main 7b5dc8d4), character `jerome` wired there permanently.
- Status: NOT APPROVED pending owner ear verdict. If approved, locks as
  Jerome character voice, never changed unless owner says.

## Weights in-repo, no re-download
`weights-chunks/` holds the full needed Chatterbox weight set in 32MiB pieces
(under the 100MB piece limit): t3_cfg.pt, s3gen.pt, ve.pt, tokenizer.json,
conds.pt (~2.13GB total), sha256 manifest in `weights-chunks/manifest.json`.
Reassemble + verify: `python3 reassemble_weights.py` then
`python3 render_jerome.py "line" out.wav` (chatterbox-tts 0.1.7, torch CPU),
or queue lines in wizard-gang-voice-pipe `render-queue.json` character=jerome.
