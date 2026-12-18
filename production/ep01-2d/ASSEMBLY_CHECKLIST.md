# ASSEMBLY CHECKLIST — Cape Jones Ep1 2D PURPLE LOT → watchable rough cut

Finish line: `cape-jones-ep01-2d_PURPLE-LOT_roughcut_v1_1920x1080.mp4`,
20.0s ±0.5s, 24fps, 16:9, no watermark. Draft assembly counts as first
finish proof; finals replace shots in the same edit. Polish after v1.

## 1. Stills (today, $0)
- [ ] Export disposable start/end stills from boards cj-pl-01..07 per
      SHOT_LIST (2048×1152 boards; S03 orange start graded/drawn from
      board 05 composition). Disposable copies only — source sheets/packs
      never upload (training terms below Enterprise).
- [ ] Eye-check each still: palette, white gloves (except S02 close bare
      hand), pupil-less eyes (except S04 end), small black remote no
      antenna, collar behind torso, cape bottom layer.
- [ ] Edit skeleton: board stills timed to BOARD-LIST ranges
      (72/48/48/37/107/67/101f), hard cuts, black tail f469–480.
- [ ] Owner records "ah, that's better" (phone is fine). No synth voice.
- [ ] Caption file: one cue, `ah, that's better`, timed to S04 nod.

## 2. Drafts (Starter word; web hand-run only for free gens)
- [ ] Kling 4.5, 480p, start+end frames, prompt verbatim from SHOT_LIST,
      native audio/voice OFF. 2 attempts/shot planned.
- [ ] Free gens on longest: drafts S04 + S01/S03, 1080p held for S04 final.
- [ ] Record seed/prompt/take in shot_manifest for every attempt.
- [ ] Identity drift? Wan References draft for that shot (COSTS.md) before
      burning a 3rd Kling attempt.

## 3. Picks
- [ ] Judge on: action reads, on-model, cape-first timing, glove gag
      correct, shift lands purple with suit white, pupil roll head-still.
- [ ] Pick ONE take/shot. Assemble 480p rough cut, watch whole 20s.
      **This assembly = first finish proof. Show it.**

## 4. Finals / upscale
- [ ] Re-gen picks at 1080p, same frames/prompt/seed where allowed
      (free 1080p gen on S04). Change one thing at a time.
- [ ] S03 fallback ready: plate crossfade if shift smears (do not re-roll
      past 2 attempts — fallback is finish-safe).

## 5. Grease Pencil cleanup
- [ ] Per GREASE_PENCIL_CLEANUP.md, shot by shot, layer order enforced.
- [ ] Hands, collar, remote, mouth, pupil fixes redrawn, not regenerated.

## 6. Voice / edit / captions / mix
- [ ] Lay owner line at S04 nod; Rhubarb lip cues only on his recording
      if mouth move wanted. No line yet → ship silent v1, line flagged.
- [ ] Trim 1.0s total (S02 tail 0.5, S03 hold 0.5) → exactly 20.0s.
      Hard cuts only; hard cut to black, 0.5s black tail.
- [ ] Captions: sidecar .srt + burned-in optional; one cue only.
- [ ] Mix: silence is canon. Click/hum/ambience only if he OKs the
      DRAFT-NEEDS-HIS-OK notes. No sting, no music bed under line.
- [ ] Export 1920×1080 (Kling 1080p may arrive ~1888×1072 — scale/pad in
      export, check no stretch), H.264, 24fps.

## 7. QC gates (all must pass, watched as video full-size)
- [ ] Identity: palette exact, suit white (rim-only tint), violet cowl,
      black cape, comic-book face, no alternate colorway frames.
- [ ] Layer order: cape bottom, collar behind torso, legs under pelvis,
      head on top, upper-arm-only cowl pass. (`check_2d.mjs` rules.)
- [ ] Hands: gloves everywhere except S02 gag close-up; five readable
      fingers + thumb on button in close-up; no extra/melted fingers.
- [ ] Eyes: pupil-less until button; smug side-eye stays pupil-less;
      pupil roll with head still; held eye contact before black.
- [ ] Timing: cape leads body; holds have micro-motion; 20.0s total.
- [ ] No watermark, no text, no extra characters, no 3D/2.5D frames.
- [ ] File plays start to finish; movement proof shown as video.

## 8. Naming / landing
- Shots: `CJEP01-S01_draft1_480p.mp4`, `CJEP01-S01_final_1080p.mp4`, …
- Rough cut: `cape-jones-ep01-2d_PURPLE-LOT_roughcut_v1_1920x1080.mp4`
  (+ `.srt` same stem). Finals: `..._v2_...` only after his verdict.
- Update shot_manifest status/sha256 per kept clip; coordinator lands
  pack + cut into cape-jones `production/ep01-2d/` same session, verified.
  Nothing sits in downloads/temp.
