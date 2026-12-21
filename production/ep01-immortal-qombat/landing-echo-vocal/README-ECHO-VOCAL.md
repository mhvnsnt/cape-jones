# EP01 ECHO VOCAL (boss order 2026-12-21 09:51 CST) — FINDABLE FOR ALL AGENTS
Label: **Echo Vocal**. Full edited dialogue = owner vocal mixed/mastered
(starts at title card, ep27.0, 107.84s) with the Echo Vocal chain:
echo/delay from ep2:02 (122s = vocal 95.0s) through the END of the
dialogue/episode. Dry dialogue untouched before 2:02.
## Files (use these exact names)
- EP01-Cape-Jones-ECHO-VOCAL-full-edited-dialogue-echo-from-202-to-end.wav/.mp3
  Dialogue-timed: t0 = title card. Lay at ep27.0.
- EP01-Cape-Jones-ECHO-VOCAL-episode-timed-drop-in-at-000.wav/.mp3
  Episode-timed: t0 = episode start (silence to 27.0, 134.9s). Lay at 0:00, no offset math.
- build_echo_vocal.py — rebuilds both from the mastered owner vocal.
## Vocal chain (exact, matches v20 full-track echo)
dry full dialogue + wet send from vocal 95.0: highpass 250Hz, lowpass
7000Hz, aecho taps 180/360/540/720/900/1080ms decays
0.62/0.48/0.37/0.28/0.20/0.14 (in 0.88 out 0.94), wet volume 0.85,
stereo offset +80ms right, amix normalize=0, limiter 0.89, 48kHz.
Source: scenes-v20/owner-vocal/EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.mp3
(repo main owner-vocal-dec20 a3200608eef7). Verified: dialogue 107.84s,
episode-timed 134.90s; RMS vocal t96-101 source -24.3dB -> Echo Vocal
-19.4dB (echo ringing), t102-107 -29.9 -> -24.9dB to the end.
Repo destination: mhvnsnt/cape-jones main
production/ep01-immortal-qombat/echo-vocal-dec21/ (landing-echo-vocal
package, WAVs split 20MB parts, reassembly sha in SHA256.txt).
