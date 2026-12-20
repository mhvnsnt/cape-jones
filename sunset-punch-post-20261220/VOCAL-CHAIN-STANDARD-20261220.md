# Dreamy Inner-Dialogue Narrator Vocal Chain — STANDARD (2026-12-20)
Mars: Sunset Punch 90s, his dialogue recording 1:47 (107s), add first 17s
looped at end (video 90+17=107s), dialogue continuous over loop seam.
He sends dialogue via another agent into repo, labelled. Pull that exact file;
never invent/replace his voice.

Chain (ffmpeg, in mix_dialogue.py):
1. High-pass 75 Hz, low-shelf warmth +2dB @180Hz, presence +2.5dB @3.2kHz,
   air +3dB @10kHz, de-harsh dip -2dB @6.5kHz.
2. Gentle compression 3:1, threshold -18dB, attack 8ms release 180ms, makeup.
3. Dreamy space: stereo chorus/doubling (18/27ms, low mix), dotted-eighth
   echo throws at low level, generated plate reverb (1.8s decay) wet ~18%,
   pre-delay so words stay clear — inner-dialogue narrator, telling his day.
4. Music/SFX bed sidechain-ducked under voice; voice centre, bed wide.
5. Master loudnorm -14 LUFS, TP -1.5 dBTP, AAC 192k stereo 48kHz.
Sync: dialogue start at 0.00 over picture; loop seam at 90.00s crossfaded
12 frames video, audio bed looped with 0.5s crossfade, voice uninterrupted.
