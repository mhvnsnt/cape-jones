# CAPE JONES — INFLUENCE STANDARDS + GATE (binding for every cut)

**Owner order:** Marq, 2026-12-18 (study + wire the five influences in) and 2026-12-18 10:52 CT ("make a gate that never regresses in the repo ... The bar only keeps raising, the floor keeps raising, the ceiling keeps raising. We never drop beneath any of them.").
**Study behind it:** `docs/influences/INFLUENCES-STUDY.md`.
**Gate:** `production/standards/influence_gate.py` · **Floors:** `production/standards/influence-floor.json` · **Manifests:** `production/standards/manifests/`.

Every cut (2D or 3D, short, cold open or 11-minute segment) runs the gate before it is shown to Marq as done. A FAIL is not shown as done. These standards sit **on top of** the existing gates (2D layer order `docs/2D-RIG-LAYER-ORDER.md`, the 3D full-skeleton motion gate, `docs/ANIM-GATE.md`, `production/pipeline/claim_gate.py`); they do not replace them.

## How to run it

```bash
# picture-stage cut (sound not in yet): sound becomes a WARN, not a FAIL
python3 production/standards/influence_gate.py path/to/cut.mp4 \
    --manifest production/standards/manifests/<cut>.json --stage picture
# delivery cut: everything must pass, sound included
python3 production/standards/influence_gate.py path/to/cut.mp4 --manifest <m>.json --stage delivery
# when Marq approves a cut, record it as the new floor for its track (floor only rises)
python3 production/standards/influence_gate.py cut.mp4 --manifest <m>.json \
    --approve "Marq, 2026-12-18 10:52 CT: \"That's way better.\""
# prove the gate itself still tells good from bad
python3 production/standards/influence_gate.py --self-test
```

## The standards

**Measured from the video file** (the gate decides, no opinion):

| ID | Standard | From | How it's measured | Pass |
|---|---|---|---|---|
| IS-01 | **Always alive.** Something moves on purpose in every stretch; holds are holds-with-life, never freezes. | Metalocalypse rig, ATHF re-timed moves, $UPEREGO head bobs | Frame-to-frame change at 160×90; a frame is alive if anything changed in the last 3 frames (so animating on 1s, 2s or 3s all count) | Longest dead stretch ≤ 1.5 s, ≥ 70% of picture frames alive |
| IS-02 | **Decisive out.** Hard cut to black — no fade. Optional JoJo freeze card when declared. | ATHF, Metalocalypse, $UPEREGO hard cut; JoJo "To Be Continued" | Last picture frame → black within ≤ 2 frames; ≥ 0.25 s black tail. Manifest `"ending": "tbc_freeze"` switches to the freeze-card check (by eye) | as stated |
| IS-03 | **Light is a language.** At least one deliberate colour-key change that takes the whole frame. | JoJo special scene coloring; canon §6 "lighting = feeling language"; Purple Lot | Largest shift of the frame's mean chroma (R−G, (R+G)/2−B) between shots or 1-second windows | ≥ 18, and never below 90% of the track's approved floor |
| IS-04 | **Format.** Runtime fits a declared format; 24 fps. | 11-min (Metalocalypse, ATHF, Gumball); shorts ($UPEREGO) | ffprobe duration + frame rate | `test-cut` 8–45 s · `cold-open` 20–120 s · `short` 45–180 s · `segment-11` 10:30–11:30 |
| IS-05 | **Sound is in and lands.** Audio present and not silent; a beat of quiet right before the out. | ATHF/$UPEREGO: line + beat of silence + held reaction, then black | Audio RMS; a 1/3-second window in the last 3 s of picture under 25% of the cut's RMS | Delivery stage: required. Picture stage: WARN only |
| IS-06 | **Pacing is on record.** | All five | Picture cuts detected; shot count, average and longest shot | Reported; floored per track once approved |

**Declared in the cut's manifest** (the lane writes what it did; the parent checks by eye before delivery; missing = WARN at picture stage, FAIL at delivery):

| ID | Standard | From | Manifest key |
|---|---|---|---|
| IS-07 | **Voice first.** The voice/radio play is cut before the animation is posed; Cape Jones's voice is Marq's own recording. | ATHF, $UPEREGO | `declared.dialogue_first` |
| IS-08 | **The show's own rig for the medium.** 2D shots on the 2D rig (`cape-jones-rig/`, layer order passes); 3D shots on the full skeleton with clavicles, upper arms, spine and hips moving. Mixed media only when the shot says so, each medium staying itself. | Metalocalypse rig-first; Gumball mixed media; owner 2D-IS-2D law | `declared.rig_route` |
| IS-09 | **Ration the spectacle.** Hero shots ≤ 1 per short / cold open, ≤ 3 per 11-minute segment. | Metalocalypse, $UPEREGO, ATHF | `declared.hero_shots` (integer) |
| IS-10 | **One sincere beat + one undercut** (or, for an ATHF-style cold open, the build-up and the non-event) — both named. | $UPEREGO pairing; ATHF anticlimax | `declared.sincere_and_undercut` |
| IS-11 | **JoJo devices are languages.** Every special colour shift, drawn sound-word or struck pose names the feeling it carries. None used as decoration. | JoJo, within canon §6's limit | `declared.universe_language` |
| IS-12 | **A real, specific place.** Backgrounds are a real place built in layers (photo or 3D base, painted over), characters sit inside it with contact shadows, never on void. | Gumball, $UPEREGO | `declared.grounded_in_real_place` |

## No-regress floors (floor only rises)

- `influence-floor.json` holds, per track (e.g. `purple-lot-2d`), the measured numbers of the cut Marq approved, with his words and the time.
- A new cut on the same track FAILS if it drops below the floor: less of the picture alive, a longer dead stretch, or a colour-key shift under 90% of the approved one.
- `--approve` only ever keeps the better number per metric; it refuses to record a floor from a cut that fails the gate.
- First floor: **Purple Lot 2D v3** (merged 2026-12-18 10:42 CT), approved by Marq 10:52 CT: "That's way better." In the same message he said the purple light "didn't take over and color grade shift enough"; so the v3 key-shift number is the floor, not the target — the relight round has to beat it.

## Calibration and honest limits

- **Calibrated 2026-12-18** on Purple Lot 2D v2 and v3 and the clean-rig test (all on main): codec noise on a true freeze measured ≤ 0.022; the lowest live motion in v3 measured 0.026; threshold set at 0.025 with a 3-frame window. v3 measures: longest dead stretch 0.04 s, 99.8% alive, key shift 25.7, 4 shots, 20 s, no audio yet.
- **Self-test** (`--self-test`) builds three clips with ffmpeg — a moving relit clip with a hard out (must pass), a 4-second freeze (must fail IS-01 and IS-03), a 1-second fade-out (must fail IS-02) — and checks the gate gets all six answers right. CI runs it (`.github/workflows/influence-gate.yml`).
- **What it cannot see:** whether the motion is *good* (elbow-only stiffness, a wrong layer order, a bad likeness). Those stay with the rig gates and the parent's own-eyes check. The influence gate is a floor on the show's language, not a judge of acting.
- **IS-03 is a whole-frame measure.** A relight that only tints the background moves the number less than one that takes the character, ground, cars and sky — which is what Marq asked for — so the number rising is a fair signal, but it is checked by eye too.
