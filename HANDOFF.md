# HANDOFF — Cape Jones

**Last updated: 2026-11-23 (America/New_York).**
**Repo:** `mhvnsnt/cape-jones` (PUBLIC), default branch `main`, main tip 2a1f3e1 (#445, 2026-11-23).
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## 1. What this repo is

The Cape Jones show repo. Cape Jones is the owner's #1 show — the most built-out, the simplest, perfect it first; once it's perfected it makes Dream Girl easier to perfect. This repo is the master show and the test ground for every pipeline: one pipeline hardened here first, then reused elsewhere.

**Owner, 2026-11-23 07:00 EST: Cape Jones is the pinnacle where all his projects meet and collide — the funnest one, the furthest along, doing the best, looks the best, and the one he enjoys working on the most.**

Two tracks, always labeled:
- **2D** — the drawn show. Current proof cut: **PURPLE LOT**, a 20-second LED-remote parking-lot short.
- **3D** — rigged-model test shorts built on the Western Heart pipeline (same parking-lot scene, rendered on GPU).

Cape Jones was renamed from Space Ghost (proprietary rename, logged in the owner's rename map). Jones is a washed-up cosmic cape-hero who keeps "saving" a town that never asked, fails upward, and gets credit anyway. The Cape is the most competent character in the show.


## 2a. THE JONES MODEL / THE CAPE JONES MODEL (owner, 2026-11-23)

**This whole way of categorizing and organizing production / director / animation / development talk is THE JONES MODEL, for short THE CAPE JONES MODEL.** It is **universal across all the owner's projects** — Dream Girl, Bannon, the Bastard, God Molecule, Western Heart. If he says any of these terms on any project, it means the same thing as in Cape Jones. Full doc: `docs/JONES-VERSIONS.md`.

### Names that changed — read first (owner rename, 2026-11-23 06:57 EST)
- **SHEET JONES (S-H-E-E-T)** = model sheets. Turnaround front/side/back, construction, proportions, expressions, hands, colors — on paper. **Sheet Jones is the foundation: without a good Sheet Jones, Draw Jones and Rig Jones end up different and fucked up — and Model/3D Jones and Rig Jones too. Everything gets fucked up if Sheet Jones ain't good.** (owner, 2026-11-23 06:58 EST) **Nuance (owner, 2026-11-23 06:59 EST): they are the same guy right now, just a little different physiques (slim puppet vs bulky drawn) — animation flair, human imperfection. Alignment converges version by version; by V10 all Joneses are the same guy. Sheet Jones drives that convergence — do not over-correct the flair away.**
- **MODEL JONES = 3D JONES. 3D JONES = MODEL JONES. Same thing, interchangeable.** "Model" = the 3D model in Blender and all that. If the owner says Model Jones, that means 3D Jones. If he says 3D Jones, that means Model Jones.
- **"Model Jones" NEVER means sheets anymore.** Old text that used "Model Jones" for sheets now says **Sheet Jones**.

### The Joneses (consolidated, owner 2026-11-23 06:54 EST)
- **Draw Jones** = hand-drawn Jones — really good already. **Video Jones** = Draw Jones brought to life as video. **Rig Jones** = Blender cutout-puppet Jones, currently V2, to be perfected to V6 (Adventure Time / Regular Show / Gumball / Metalocalypse level), so Rig Jones looks like Video Jones.
- **Sheet Jones** = model sheets (we HAVE it, as pieces: sheets 01/02/03/05/08). **Model Jones / 3D Jones** = the 3D Blender model/rig — needs rigged moving fingers/hands, mouth, blinking, talking, moving better, upgraded from all teardowns / decrypted / extracted game files and animations; 3D Jones can do every animation.
- **Board Jones** = storyboards / Draw Jones as boards — that IS the rejected slideshow (boards held still, claimed as a scene: "this isn't moving, this isn't acceptable"). Boards are not the scene.
- **Action Jones** = boards timed to sound (Animatic / Timing Jones folded in — no longer standalone). **Keyframe Jones** = keys + in-betweens folded into one cleaner Jones (colour keys / key frames + in-betweening frames). **Clean-Up Jones** = folded INTO Rig Jones — Clean-Up Jones is the cleaner Rig Jones; Rig Jones 1 = current official V2 rig, Rig Jones 2 = Clean-Up Jones 1, Rig Jones 3 = Clean-Up Jones 2, and so on.
- **Color Jones** = a cross-Jones layer (Rig Jones in different colors, also translates to Video Jones and Draw Jones). **Layout Jones** = background / scenery / setting — him in the background, backgrounds and settings (Background/Scenery/Setting Jones all folded in). **Voice Jones** = the owner's voice, he will record it — no synthesized voice ever. **Music Jones / Sound Jones** = original music. **FX Jones / Effects Jones** = same thing, one Jones — we have good effects, lighting and keys. **Final Jones** = the perfect cell of Cape Jones, the aim.
- **"Clean Up Jones this shit"** = take the current official rig / build / character (Rig Jones 1), clean it up to the next level (Rig Jones 2 / Clean-Up Jones 1) — fix the amateur stuff, industry-standard, no regressions, prove with a short test before a full render/cut.
- **"Sheet Jones this nigga"** = make his model sheets / turnaround / construction on paper. **"Model Jones this nigga" / "Rig Jones this nigga, he ain't got no Rig Jones"** = build his 3D model / first official rig (Rig Jones 1) because he has none yet — bones, moving hands/fingers, mouth, blink, proved with a movement test — then Clean-Up Jones to level it up. (Dream Girl example, owner confirmed 2026-11-23 06:56 EST: "That's damn right. You got it.")
- Per-project: Dream Girl = clean up its character rigs/drawings using the Cape Jones pipeline it inherits; Bannon = clean up the universal 2K26 rig / models / animations; Western Heart = clean up fighter rigs / moveset data; the Bastard and God Molecule = same rule, their specific Rig Jones 1 is pending the owner's confirmation — do not invent their rigs.

### How far to Final Jones — honest % (owner guessed 50–75% from how it looks; real figure ~30–35%)
Production look is high, but Voice 0%, Music 0%, Action 0%, Final 0% (no cut passed the finish checklist), Rig V2 ~30–40%, Video ~25%, Model/3D Jones ~35% (scene proven, full render paused, no finger/mouth/blink/talk rig yet), clean-up / V4–V6 not started. Full per-Jones table: `docs/JONES-VERSIONS.md` §7.

## 2. Where we're at

### DONE
- **PURPLE LOT 2D on the 2D rig, collar on the back layer (2026-12-15):** `production/2d-parking-lot/clean-rig-cut/purple-lot-2d-rig-cut-v2.mp4` — Nov 1 two-piece 2D rig (socket cut, no caps, elbows bend), cape collar UNDER the torso per `cape-jones-rig/2D-RIG-LAYER-ORDER.md`; gate `check_layer_order.py` must PASS before any 2D render. The round-1 cut above put the collar over the torso: INCORRECT, never again.
- **PURPLE LOT clean-sliced rig test cut (2D, 2026-12-14):** `production/2d-parking-lot/clean-rig-cut/purple-lot-clean-rig-test.mp4` (480f/20s/1280x720/24fps, silent, poses on twos), built on `cape-jones-rig/sliced/` per the Nov 26 note — no box cuts, no caps, one-piece arms pivoting at the shoulder. Test cut awaiting owner's eyes. Gaps listed in `clean-rig-cut/CLEAN-RIG-CUT.md` (remote part edge, no elbow bend, mouth swap). 3D track waits on the owner's yes to download Blender.
- **Nov 22–23 landing wave (verified on main 2026-11-23, main tip 2a1f3e1).** **PURPLE LOT V2 LANDED on main — PR #430 (merged 2026-11-22T20:34:53Z, 92bfa42):** `production/2d-parking-lot/video/purple-lot-v2.mp4` (480f/20s/1280x720/24fps, silent) + V2 pipeline. (CORRECTION 2026-11-23: this file previously said V2 was "not landed" — that was wrong; #430 is on main. The V2 cut on main is the COA Tools 2 + Wiggle 2 cut, 44 parts — the owner-verified notes in §2 IN PROGRESS about its 3/3-beat defects still stand; the workdir V2 rig cut is the reference for the fix.) Canon/docs: #431 white gloves + glove gag canon (27b611f) · #433 THE JONES MODEL taxonomy + Sheet/Model rename (cdaf183) · #434 pinnacle line + REUSE-FIRST law (f3ea21b) · #435 hand regression log (a1469f7) · #436 BROTHERMAN likeness + continuity lock (9d0c79f) · #437 BROTHERMAN reference images v3/v4 (928347b) · #438 MISTAKES WE DO NOT REPEAT (64f1365) · #439 TOOLING-AUDIT + COA Tools 2 / Wiggle 2 / Wiggle Bones vendor (c096f27). Inventory: #440 CN inventory (87ff842) · #441 Documents.zip catalogue (c617838) · #442 Gumball backgrounds catalogue (8426807) · #443 Gumball backgrounds use-doc (1370ee4) · #444 fix use-doc to plain Markdown (f0ece39). #432 memory backup sync (82071c9). **#445 BROTHERMAN rig docs + build scripts (Rig Jones 1, Sheet Jones v2) MERGED 2026-11-23T16:20:09Z (2a1f3e1 — main tip):** `production/2d-parking-lot/brotheman/` (BROTHERMAN-REPORT.md, SHEET-JONES.md, build_rig.py, choreo scripts, make_parts.py, make_speechcard.py, composite.sh). Open PRs now: #429 only (owner-held, see below).
- **$UPEREGO studies (2026-11-21):** `docs/SUPERIOR-TURBINATE-STUDY.md` (PR #416), `docs/SUPERIOR-TURBINATE-DEEP-STUDY.md` (PR #417), `docs/SUPERIOR-TURBINATE-FEELING-STUDY.md` (PR #418). The formula, the packaging, the feeling — what Cape Jones takes from it and what it does NOT take (their long holds are what the owner rejected).
- **PURPLE LOT storyboard + poses (2026-11-22):** 7/7 boards + 8 poses + cape study, merged in PRs #422/#423/#424. Boards live in `production/2d-parking-lot/boards/`, poses in `production/2d-parking-lot/poses/`. Title: **PURPLE LOT**. Cast: Jones + the Cape alone, no Fan.
- **PURPLE LOT V1 video (2026-11-22, PR #425, merged):** `production/2d-parking-lot/video/purple-lot-v1.mp4` — 480 frames, 20s, 1280x720, 24fps, silent. **REJECTED by the owner the same day** ("Microsoft Word slideshow", "not a real cartoon", 17 drawings across 480 frames is under 1 drawing per second). **V1 stays on main as a superseded cut. Do NOT delete it, do NOT present it as the standard.**
- **TV-show method study + playbook (2026-11-22, PR #427, merged):** `docs/TV-SHOW-METHOD-STUDY.md` + `docs/CAPE-JONES-TV-SHOW-PLAYBOOK.md` + `docs/SHOW-PRODUCTION-STATUS.md` §10. Metalocalypse / ATHF / $UPEREGO methods, our pipeline mapped to them, and the "feels like TV" pre-delivery checklist.
- **AnimLab wire-up (2026-11-22, PR #426, merged):** `tools/animlab/` + `docs/ANIMLAB-PIPELINE.md`. AnimLab v0.2.27 binary landed on the dream-girl Release `production-stack-free-20261120`. **Smoke test is PARTIAL, not a pass** (see Blocked).
- **2D backgrounds (2026-11-22, CORRECTED 2026-11-23):** the HANDOFF claim of 4/4 clean lot plates in `production/2d-parking-lot/v2/backgrounds/` was FALSE — that directory never existed in the repo. Clean plates were rebuilt in the workdir by the V2 lane from board 01 by inpainting Jones out (faint seam, half-clipped blue car at the edge). They live only in `~/workspace/_cape-jones-parking-lot-2d/`, not landed in the repo. Resize to 2048x1152 still owed at assembly.
- **3D scene proven (2026-11-22):** `parking_lot_test.blend` (480f @24fps, 1280x720, EEVEE→Cycles) renders locally on CPU (proof frames f1 + f230, own-eyes PASS). Staged on Release `cj-parking-lot-proof-20261122` with the scene file, both proof frames, and the verified Colab render cell + driver. JANCTION preview: frames 1 + 230 free, 7.9 GPU-s, 0 JPY, owner approved as good for the 3D, dark night look kept as-is, do not brighten. Full 480f final estimate 293 JPY (2,928 GPU-s, ~10 min, 64 samples, 1280x720 Cycles), balance 0 JPY — PAUSED, owner must say go + fund it (save a card for +400 JPY bonus, no charge, or top up ~300 JPY).
- **2D rig inventory + dance direction (2026-11-22):** Gumball S2 `.fla` rigs found on disk (9 files, `~/workspace/agent-ops/fla-puppets-program-2026-10-30/gumball/` etc.); Cape Jones 2D rig docs + dance proofs in `cape-jones-rig/`; the rig must be **dance-capable** (full-body articulation, cape as follow-through). Dance test is the rig's proof before the next cut.

### IN PROGRESS
- **PURPLE LOT V2 — LANDED on main via PR #430 (2026-11-22, 92bfa42), see DONE above.** The V2 rig cut (native Blender 5.0.1 cutout puppet, 12 bones, 28 sliced parts, T-pose v8; dance test 96f/4s; V2 cut 480f/20s/1280x720/24fps silent, 240 pose keys on twos, sha256 `e18a78b7…8483f`, in `~/workspace/_cape-jones-parking-lot-2d/v2/purple-lot-v2.mp4`) is the reference for the fix. The V2 ARM works perfectly (owner, 2026-11-23). **Collision:** PR #430 landed a different V2 cut on main (`production/2d-parking-lot/video/purple-lot-v2.mp4`, COA Tools 2 + Wiggle 2, 44 parts) — broken at 3/3 beats own-eyes (forearms+hands do not render, head oversized, cape flat black slab). **Mixed cut REJECTED 2026-11-23 for animation/editing** (production amazing, keep that level; arm detaches, dissolves phase between drawn Jones and rig Jones, editing amateur) — do NOT land it. **Hand/remote fix:** the V2-fixed cut (`v2/purple-lot-v2-fixed.mp4`, sha256 `60a1311d…`) was REJECTED by the owner 2026-11-23 07:23 EST — hands oriented correctly but floating detached from the wrist, arm floating away from the body, cape floating out wrong. The fix broke the V2 rig's parenting/pivots. Next step is a small correction only: correct the parenting and pivots, make it identical to V2, keep the already-fixed hand orientation, place the fixed hands correctly — no deleting, no reverting, no starting over. Short test first, then a full cut only if the test passes. Full log: MISTAKES WE DO NOT REPEAT below. Workdir: `~/workspace/_cape-jones-parking-lot-2d/` — its CHECKPOINT.md is the authoritative 2D record, `docs/JONES-VERSIONS.md` is the Jones terminology.

### Hand regression log (owner, 2026-11-23 07:06 EST) — log BOTH ways, labeled, so we never regress
- **V2 camera cuts are the standard to keep** — V2 had BETTER camera cuts than the phasing mixed cut. The phasing cut had to show more clips, understood, but make it all work better: Draw Jones clips must move like Video Jones; cuts must use Rig Jones cleaned up with Clean-Up Jones so he looks clean. Use this Rig Jones for now — just do NOT flip his hands wrong.
- **Hand attachment rule:** if you attach hands over the hands, EITHER swap the hands instead of doing the layers AND swap them with the correct orientation, OR lay them on top with the correct orientation — NEVER put them on with the wrong orientation, ever.
- **INCORRECT (never again):** top-layer hands fingers-up, wrist at bottom, floating beside thighs, detached; remote hand upside down, remote pointing UP, fingers toward wrist, arm-wrist and hand-wrist opposite; remote white background box not cropped.
- **CORRECT (always):** wrist-to-wrist, same direction; fingers at far end; remote in fingers pointing DOWN; hands attached to forearm cuff, thumbs medial; remote clean-cropped transparent alpha, no white box.
- **Process:** if the owner says "you did it the incorrect way", answer "this was the incorrect way, don't do it this way" and log it as incorrect. If he says "that's good" / does not say it was incorrect, that was the RIGHT way — record it as the way to keep doing it.
- **Pre-delivery check, every hand at every beat, logged before any cut is delivered:** wrist-to-wrist? fingers down / at far end? remote pointing down? hands attached to forearm cuff? thumbs medial? no white box on the remote? A cut with any "no" does not ship.

### CLEAN ALPHA LAW (owner, 2026-11-23 11:22 EST) — PERMANENT, INDUSTRY STANDARD

- **CLEAN ALPHA, NO RECTANGULAR EDGES — always.** Every cut, slice, prop, hand, remote, part — cut along the art's own edges with clean alpha, never a square/box crop, never a rectangular edge showing, never baked background inside a cutout. True prop separation, re-sliced cleanly from the source art. This is the industry standard, not a preference. It applies to EVERYTHING, every lane, every time — do not wait to be told, do not ship a box cut and call it layered. If a prop cannot be separated cleanly, say which one and why, and re-slice from the source art instead of faking it.
- **Pre-delivery check, every part at every beat:** cut along the art's own edge? clean alpha, no rectangular edge showing? no baked background inside the cutout? A cut with any "no" does not ship.

- **3D parking-lot render — Colab as marquiswhitacre FAILED 2026-11-22.** Google went straight to password (no password tried, never try a password again); no Tap Yes / Google prompt was ever offered; passkey cannot complete in Muse's cloud browser (user tried twice, 'Something went wrong'). Render never started, no frames. Notebook: https://colab.research.google.com/drive/1c9izeJiUFMB4jjOb93y2jDYALr5ldTGj — on fmmg.mars@gmail.com's Drive, marquiswhitacre@gmail.com is an Editor. 3D full render is PAUSED pending the owner's go + JANCTION funding (see above).
- **AnimLab full smoke (follow-up owed).** See Blocked.


### BROTHERMAN — locked likeness + continuity (owner, 2026-11-23 07:15 EST)
- **Name: BROTHERMAN, all caps, ALL ONE WORD.** Calls everyone "brother", everyone calls him "brother". Appears in the **second full episode** (first full episode — Cape into Immortal Kombat, 2D+3D — not made yet). Says a line like "keep up with the Joneses" to Cape Jones. Full doc: `docs/BROTHERMAN.md`.
- **Locked likeness:** v2 physique/face (big muscular wrestler, thick blond horseshoe mustache, Hogan face, cartoon comic-book style); Color 1 = bright seafoam blue / cyan, Color 2 = pink, a little purple — blue tank top, BROTHERMAN in pink Hulkamania-style font, long tie-dye tights pink+blue+purple, white wristbands, blue boots with pink laces. Default hair: **bald top, long blond hair at sides and back only**. Bandana sometimes blue, sometimes pink; original first appearance **PINK bandana**; most of the time no bandana.
- **REJECTED v1 (never again):** purple cowl / white suit like Cape Jones.
- **Continuity — no AI-slop flips:** he always looks like the locked likeness, except (1) old him / flashback — full hair on top, the "this used to be me" gag (shows the full-hair picture, pulls it down, it's just him bald — barely anything different), and (2) bandana on/off ONLY when he visibly takes it off / puts it on, or as a deliberate look-away joke where Cape / people notice when they look back. Never bandana in one scene, gone the next, back the next with no visible change and no joke.
- **Cape Jones likeness rule (owner, 2026-11-23 07:12 EST):** NEVER make Cape Jones away from his likeness — purple cowl, white eyes, tan lower face, stern mouth, purple collar, white skin-tight suit with small purple V, white belt, long black cape, white gloves/boots. NO suit jacket/lapels, NO black gloves/boots, NO purple bald head, NO black eye-mask alone.
- **Rig Jones 3 (2026-12-18) is the ACCEPTED 2D rig to use (owner 11:23 CT; floor in `APPROVED-FLOOR.json`; round 2: mustache as hair, full-hair + bandana head swaps, method doc `RIG-METHOD-GUMBALL-VS-OURS.md`):** `production/2d-parking-lot/brotherman-v3/` (cut from the v3 concept, face set, pointing-hand swap, test cut, gate `check_rig_v3.py` + CI `brotherman-rig-gate.yml`). Process and what's left: `BROTHERMAN-2D-RIG-V3.md` there.
- **References:** `production/2d-parking-lot/brotherman/` — v3 exact bald-top, v3 pink bandana, v3 full-hair (flashback only), v4 with correct Cape Jones. The v2 concept file is NOT in the repo: it had the incorrect Cape Jones (jacket/lapels/black gloves) and the owner said to delete it, not save it (2026-11-23 07:21 EST) — do not re-upload it. BROTHERMAN's locked physique/face is preserved in v4 with the correct Cape Jones. Binary images: see `docs/BROTHERMAN.md` for sha256; if a file is missing from the repo, upload the webp from the workdir `~/workspace/_cape-jones-parking-lot-2d/brotherman/` — do not regenerate a new look.

### MISTAKES WE DO NOT REPEAT (owner, 2026-11-23 07:23–07:28 EST) — "10 steps forward and 30 steps back"

The owner is tired of this pattern: a good process, then a remake that breaks it, then the same correction again, then another remake. Every rule below was paid for with a rejected cut. Read this before touching a rig, a hand, a pivot, or a cut. If a step below says STOP, stop.

**1. Do NOT touch parenting or pivots unless that is the thing broken.**
- The V2 rig was perfect the first time (owner, 2026-11-23). The hand/remote fix broke it by touching parenting and pivots that did not need touching: hands detached from wrists, the arm floated away from the body, the cape floated out the wrong way (V2-fixed cut, 2026-11-23 07:23 EST, REJECTED).
- Correct ONLY what is broken, and make it identical to the working version. Do NOT delete, do NOT revert everything, do NOT start over, do NOT rebuild the rig to fix one thing. A small correction is a small correction — not a rebuild.
- The owner said this three times in one morning (07:24, 07:25 EST): keep the fixed work, place it correctly, correct the parenting and the pivots, make it identical to the first one. That is the whole job.

**2. Hand orientation already fixed = KEEP it. Do not re-fix it.**
- The top-layer hands were fixed once (L hand vertical flip, R hand 180°, thumbs medial) and the remote was re-cropped to clean transparent alpha, remote pointing DOWN. That fix stands. Do not re-flip the hands, do not re-crop the remote, do not rebuild the rig to redo it.
- What was wrong after that fix was PLACEMENT, not orientation: the fixed hands floated in the wrong place, detached from the wrist, not moving with the arm. Fix placement only: hands attached to the forearm cuff / wrist, moving WITH the arm, arm attached to the body, cape following correctly.
- Hand rule, verbatim intent: if you attach hands over the hands, EITHER swap the hands instead of doing the layers AND swap them with the correct orientation, OR lay them on top with the correct orientation — NEVER put them on with the wrong orientation, ever. Full log: HAND REGRESSION LOG above, and `HAND-ATTACHMENT-LOG.md` in the workdir.

**3. Prove small first. Never send a broken cut through.**
- Short test video first (arm raise + close-up + wide), whole video, checked own-eyes at every beat — hands attached to the wrist and moving with the arm, arm attached to the body, cape following right — THEN the full cut. A cut that has not passed the short test does not go to the owner.
- The V2-fixed cut was sent through before it was actually fixed. That is the mistake. Do not do it again.

**4. Log BOTH the correct way and the incorrect way, labeled, every time.**
- If the owner says "you did it the incorrect way", answer "this was the incorrect way, don't do it this way" and log it as incorrect. If he says "that's good" / does not say it was incorrect, that was the RIGHT way — record it as the way to keep doing it. That is how we stop regressing.
- INCORRECT (never again, from the V2-fixed cut): hands oriented correctly but floating in the wrong place, detached from the wrist, not moving with the arm; arm floating away, not attached to the body; cape floating out weird, the wrong way.
- CORRECT (always): V2 rig as first delivered — arm attached to the body, hands attached to the wrist and moving with the arm, cape following correctly; hands wrist-to-wrist, fingers at the far end, remote in the fingers pointing DOWN, remote clean-cropped transparent alpha.
- Pre-delivery check at every beat: hands attached and moving with the arm? arm attached to the body? cape following? wrist-to-wrist? fingers down / at far end? remote pointing down? no white box on the remote? A cut with any "no" does not ship.

**5. The waste is tokens and TIME — not limited GPU/CPU.**
- 2D cuts run on this VM's own CPU (Blender 5.0.1, Cycles CPU, ~5.5s/frame). No GPU is burned on them. The 3D full render is the only GPU spend, and it is PAUSED (JANCTION, 0 JPY balance).
- What gets wasted is tokens and the owner's time: remaking the cut wrong over and over, sending broken cuts, making him correct the same thing repeatedly. That is why we have not gotten far. Fix it once, correctly, prove it on a short test first.

**6. Cape Jones likeness — NEVER make him away from his likeness.**
- Purple cowl covering the top of his head, white eyes, tan skin on the lower face, stern mouth, purple collar/neck, white skin-tight muscular suit with a small purple V emblem on the chest, white belt, long black cape to his ankles, white gloves/boots. NO suit jacket, NO lapels, NO black gloves, NO black boots, NO purple bald head, NO black eye-mask alone. Reference: `rig/assembly-preview-v8.png` and the boards. Generated v2/v4 BROTHERMAN images got this wrong; the corrected version is `production/2d-parking-lot/brotherman/brotherman-v4-cape-jones-correct.webp`.

**7. BROTHERMAN likeness lock + continuity — always, unless a named exception.**
- Full lock: BROTHERMAN LIKENESS LOCK above and `docs/BROTHERMAN.md`. Default: bald top, long blond hair at the sides and back only; blue tank top, BROTHERMAN in pink Hulkamania-style font, pink+blue+purple tie-dye long tights, white wristbands, blue boots. Exceptions ONLY: (1) old him / flashback — full hair on top, the "this used to be me" gag; (2) bandana on/off ONLY when he visibly takes it off / puts it on, or as a deliberate look-away joke where people notice when they look back. Never a random scene-to-scene flip — no AI-slop inconsistency, any change must be on-purpose, visible, or a noticed gag.
- BROTHERMAN's rig target (owner, 2026-11-23 07:19 EST): his first rig must be so advanced next to the Cape Jones rig we have now that the Cape rig is the one that needs to play catch-up. Build it Gumball-FLA level from the start, then use it as the example and starting area for Clean-Up Jones on Cape.

**8. Reuse-first — do not build from scratch anything already built.**
- Research first, pull in industry-standard / production-grade work by research, wire it up, prove small, land cleanly. That is the REUSE-FIRST LAW above. A leap with no existing thing to reuse must say so explicitly — it is the only from-scratch exception.
- To work better (owner, 2026-11-23 07:28 EST): pull in top-level commercial-grade rigging / animation tooling whether open source or closed source, and whether it needs reverse engineering, teardowns, decrypting, or extracting to get it — wire it into the repo and merge it into main cleanly. Audit: `docs/TOOLING-AUDIT.md` (status per tool: pulled in? wired? proven? blocker? next route). Do not claim a tool is pulled in until its bytes are in the repo and a test proves it works.

**9. THE COMBINED CORRECT WAY — hand swap IS piece swap IS the Gumball way IS parenting/pivoting IS the cape fix (owner, 2026-11-23 08:50–08:56 EST, corrected by the owner 2026-11-23 10:40–10:42 EST and proved by the V3 build, docs/V3-SWAP-SYSTEM.md, PR #448). One system, not separate fixes.**
- CORRECT (always, the permanent way): ONE hand plane per side, in ONE slot, swapped in place — never two hand planes stacked. The old overlay design (swap planes centred on the wrist to COVER the arm's own fist) put a second pair of hands on top of the first: FOUR hands, a silent regression. Swapping changes ONLY the image on that one plane — same plane, same pivot, same parent, same z-order. Every variant is re-centred in the ART on one common canvas (hands 132x144, cuff centre x=66; mouths 105x95); re-centre the ART, never move the plane. The old 7-planes-per-side swap teleported the hand up to 0.24 units at every swap — a literal scene cut. A swap you can see happen has failed.
- **NO joint caps/discs/circles — ever.** Parts must JOIN correctly at the joint; if a gap shows, the CUT is wrong — fix the cut, never cover it. A disc stuck on a joint is not industry standard, not professional, not commercial standard, and it gives him extra anatomy he does not need. The handswap lane generated a literal white disc (`rig/parts/Cap_disc.png`, placed at every joint) — that file is NOT in the V3 build and never will be. Gumball does NOT use caps: GB200 has NO symbol named *CAP*, *DISC*, *BALL*, *JOINT*, or *CIRCLE* anywhere in its library (verified first-hand). The earlier "overlap-cap" claim was WRONG and is struck.
- **Socket cut, no caps.** Each joint is cut along the ball's OWN outline circle (RANSAC + Kasa fit on the ball's dark outline, RMS ~1.1px): the ball belongs entirely to the LOWER piece, the upper piece ends in a concave socket of the same circle. No pixel is in both pieces, none in neither — proven by pixel diff. The cut follows the art's own contour; nothing is added.
- **Measured pivots, from the art, not guessed.** Elbow R (-1.767, 8.681) / L (1.889, 8.183), wrist R (-1.724, 6.905) / L (1.928, 6.905), knee R (-0.757, 5.109) / L (1.068, 5.127), shoulder (±1.6, 10.8), hip (±0.9, 7.47). The hand bone head sits at the ANATOMICAL wrist (6.905 — NOT the old 5.95, which was the fist's bottom / fingertip). The forearm ends at the cuff with NO drawn fist on it; the hand plane is the ONLY hand. Every joint pivots at its real anatomical point (shoulder, elbow, wrist, hip, knee, neck) and every part stays attached to its parent through the full range of motion. The arm pivots AT the shoulder, attached to the body, through the whole raise. Forearm/shin INHERIT the parent's rotation — their local rotation stays at rest (setting it to the arm/leg value DOUBLES the world rotation and folds the limb back).
- **Cape: one deforming piece, cleanly — or the V2 cape.** ONE subdivided mesh, skin-weighted, graded vertex groups, parented to the TORSO chain only — never the arm. It hangs from the neck/shoulders, trails with lag, and NEVER lifts with the arm; the arm passes UNDER it. No square crop edges, no split. If it cannot be one clean deforming piece, it reverts to the V2 cape and that is said plainly.
- **Remote is device-only** (no drawn hand in the crop), parented to the hand, grip point on the wrist. Hands stay exactly as they were — they were good: one hand per arm, wrist-to-wrist, fingers down, thumbs medial.
- **Every delivery names EVERYTHING added**, especially anything that covers a join. Hiding an added piece and not talking about it is not acceptable.
- INCORRECT (never again): the old overlay design (two hand planes per side, four hands); a joint cap/disc/circle at ANY joint; the wrist at 5.95; the 7-plane swap that teleports the hand; capeTop/capeTip choreographed to lift with the arm; the two-piece cape (Cape_Top + Cape_Tip) that splits with a square edge; a remote crop with a hand drawn inside it; mapping forearm/shin keys to the arm/leg values.
- Standard the short test must prove: nothing floats, nothing detaches, nothing pivots from the wrong place, one hand per arm, swaps invisible, cape stays hanging. Prove small first (short test, own-eyes at every beat and frame-by-frame around each swap), then the full cut. A numeric pivot audit (every frame) must PASS before any video is shown. Full log: HAND-ATTACHMENT-LOG.md in the workdir. Source of this rule: `docs/V3-SWAP-SYSTEM.md` (Rig Jones 2 / Clean-Up Jones 1, PR #448).

### BLOCKED
- **Voice + original track — owner-gated.** Cape's line "ah, that's better" is a GAP for the owner's recording. No synthesized voice ever for Cape (his recorded voice only). No original track for PURPLE LOT yet — the owner is the Carmen slot (one original track per short, drops as a single the same day). Cuts ship silent until then.
- **AnimLab smoke PARTIAL.** AnimLab 0.2.27 installs and launches (GUI runs), but the board was NEVER opened — stuck at the first-run workspace chooser (no window manager for xdotool; Tauri localstorage). Vector drawing, rig/deformer, PNG-seq/MP4 export all still UNPROVEN. Grease Pencil stays the animation core until AnimLab proves on a real shot. Next step: Kaggle kernel under a real window manager (openbox) or pre-seed the workspace path in the Tauri localstorage SQLite, then relaunch with a board. The merged wire-up docs still say smoke status RUNNING — they need the PARTIAL verdict edit. **Update 2026-11-23: open PR #429 records the smoke verdict — PROVEN placement + export (kernels v4–v15), peg partial — still open and owner-held; the peg (layer renames to "Scanned Drawings-P" + chevron, no canvas pivot seen) is the remaining unproven piece.**
- **Quaternius hero packs — waiting on the owner.** itch.io is bot-walled against automation (7 routes failed). He was asked to grab the two Standard zips on his phone ($0, no account) and drop them in his Google Drive; the moment they're there, pull, hash-verify (chars SHA-256 `fdbf1804…`, anim lib `cc73fc4e…`), and land them in this repo. Still pending his upload.
- **Oracle Cloud — reserve GPU, sign-in unresolved.** Tenancy `fmmgmars`, $300 free trial credits (balance/expiry unverified). The browser task died (2026-11-22) while waiting on the owner's unanswered takeover-vs-reset question. If Oracle is revived, start a FRESH task — do not try to resume the dead one. Some Oracle spend is acceptable to the owner.
- **Companion 2D tools — fetched, not staged.** Synfig 1.5.5, Storyboarder 3.0.0, Glaxnimate 0.6.0, Arttista 2.7.2 are hash-verified in a private Kaggle dataset (`marsfmmg/companion-2d-tools`) — not yet staged to GitHub Releases (disk-write wall) or wired into the show repos.
- **Kaggle — DEAD for this render (10 kernels, 0 frames).** Every kernel ended CANCEL_ACKNOWLEDGED ~62–68s after RUNNING, GPU and CPU alike. Do NOT push more Kaggle kernels for the parking-lot render. Kaggle still works for short/fast jobs.
- **Colab free tier as fmmg.mars — refused 3x** (04:02, 06:58, 08:01 EST) on usage limits. The AI Pro units live on marquiswhitacre, not fmmg.mars. Paperspace / Saturn Cloud free tiers are dead without a card. Lightning AI still down (emergency maintenance + security incident). Modal needs a card on file for any GPU use (owner approved putting a card on file to unlock free credits). JANCTION is the proven paid backup (~$0.92 for the full 480 at measured rates; needs wallet connect — Stripe Link login failed for fmmg.mars, Shop Pay untested — then spec confirmation, then preapproval).

## 3. What we're working toward

**The bar (owner, 2026-11-22):** Cape Jones must be at least as good as **Metalocalypse + Amazing World of Gumball + $UPEREGO + Aqua Teen Hunger Force** — "real puppets, real rigs on backgrounds and real scenery doing real shit", never a slideshow.

**The method:** the Metalocalypse way — puppet rigs (draw once, rig like a puppet, pose/tween by the computer), built in our stack as COA Tools 2 cutout rigs in Blender + AnimLab Bone deformers, Grease Pencil in-betweens only where the rig can't reach, Wiggle 2 RTX for the cape, Tahoma2D compositing. 24fps, drawings on twos as the floor (240 drawings minimum for the 20s short), ones up to 480 where the action needs it.

**The goal in order:** (1) PURPLE LOT V2 as the proof cut — the rig-first, dance-capable, feels-like-TV short; (2) the 3D parking-lot video landed and verified; (3) then the actual episode — the CJ-01..CJ-30 storyboard cut WITH real in-between animation filled in (the slideshow is the episode storyboard, missing the in-betweens). Cape Jones is the test ground whose pipeline Dream Girl inherits.

**Show DNA (owner):** Cape Jones is "a mix of Aqua Teen Hunger Force mixed with Jojo's Bizarre Adventure... not really mixed with Jojo's other than like the universe languages and things that were taken from it... mixed with Metalocalypse... it's about Cape Jones really just doing nothing and doing whatever and like it's really mundane kind of bullshit."

## 4. Standing rules that apply here

- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes.
- **Checkpoint-and-save law:** CHECKPOINT.md first, update after every step; the repo is the save; resume, never restart.
- **No-temp-storage law:** nothing in /tmp or any wipeable location, ever. Everything goes straight into the repo or a durable folder the second it exists.
- **No-gaps / solve-it law:** a gap or block is never the end of the work — route-switch until it's done or every reasonable route is exhausted with exact errors recorded.
- **Real-source-only:** every part comes from the actual source code and files, wired up fully. No hand-tooled lookalikes, no fake panels.
- **No synthesized voice, ever, for Cape.** His dialogue is the owner's recorded voice only.
- **Label every delivery 2D or 3D up front.** Both tracks run; neither replaces the other. When he asks for one track, do that track.
- **3D finger rigging comes AFTER the current parking-lot video** — do not touch the rig/scene file while renders are in flight.
- **Never kill in-progress work.** Never delete game files or other lanes' work without the standing verification rules.
- **Show order:** Cape Jones #1, Dream Girl second. Cape Jones is the test ground; Dream Girl inherits its pipeline.
- **Sign-in standing approval:** Google/Gmail sign-in (fmmg.mars@gmail.com) and GitHub sign-in (mhvnsnt) are blanket-approved forever. Never ask him to do sign-in steps himself. **He does not do API keys** — Muse gets them through the browser.
- **No card on any service without his explicit permission** — EXCEPT the card-on-file approval he gave 2026-11-22 to unlock free credits (JANCTION/Modal). That approval covers putting a card on file for free credits, not open-ended spending.

## 5. Key files and paths

| What | Where |
|---|---|
| Show bible (logline, flaw engine, cast, palette, canon gags) | `docs/SHOW-BIBLE.md` |
| Production status (source of truth, Nov 5 snapshot + §10 rig-first update) | `docs/SHOW-PRODUCTION-STATUS.md` |
| Asset inventory | `docs/ASSET-INVENTORY.md` |
| $UPEREGO studies (formula / deep / feeling) | `docs/SUPERIOR-TURBINATE-STUDY.md`, `docs/SUPERIOR-TURBINATE-DEEP-STUDY.md`, `docs/SUPERIOR-TURBINATE-FEELING-STUDY.md` |
| TV-show method + playbook (the bar + the pipeline) | `docs/TV-SHOW-METHOD-STUDY.md`, `docs/CAPE-JONES-TV-SHOW-PLAYBOOK.md` |
| AnimLab runbook | `docs/ANIMLAB-PIPELINE.md`, `tools/animlab/` |
| 2D production doc (Tahoma2D setup fixes §3) | `docs/2D-PARKING-LOT-PRODUCTION.md` |
| Boards / poses / video / V2 work | `production/2d-parking-lot/boards/`, `poses/`, `video/purple-lot-v1.mp4` (SUPERSEDED), `v2/` |
| Pipeline scripts (LED controller, grades, finish, glow, pupil gag) | `production/pipeline/` |
| 2D rig docs + dance proofs | `cape-jones-rig/` |
| Turnaround 2D rig (8 angles, head turn, eye scroller, blink, controller page, gate) | `cape-jones-rig/turnaround-rig-20261218/` (TURNAROUND-RIG.md, check_turnaround.py) |
| 3D rig (DO NOT TOUCH while renders are in flight) | `3d-assets/cape-jones-rig/` |
| Releases | `cj-parking-lot-proof-20261122` (scene + CPU proofs + Colab cell/driver), `janction-preview-20261122` (4 JANCTION frames) |
| Workdirs (durable, not in repo) | `~/workspace/_cape-jones-parking-lot-2d/` (CHECKPOINT.md = 2D record), `~/workspace/_cape-jones-parking-lot-test/` (CHECKPOINT.md = 3D record), `~/workspace/_animlab-wireup-20261120/`, `~/workspace/_superego-study/` |

Canon locks (from the bible + owner corrections): suit #FFFFFF (stays blown out, tint on rim/glow only), cowl & logo #3E1473, skin #E5B28C, cape & shadows #000000, 2–4px rim light, white eyes default (pupils only for a specific sensation the beat requires). White gloves everywhere EXCEPT the glove gag beat (PL-04 close-up: bare hand lifts slowly, Jones out of focus behind, click, cut to wide and gloves are back on, no explanation). CJ-PL-06 face: comic-book definition, no-pupil smug side-eye + half-smile. Ending button: pupil APPEARS and ROLLS to the audience, head does NOT turn, then HARD CUT to black. Lighting shift: sodium orange → broken-streetlight purple. Arms down at sides, feet planted for natural idle. Jones + the Cape alone in PURPLE LOT, no Fan.

## 6. Open decisions needing the owner

- **48fps or 24fps?** The bar is 24fps, twos (240 drawings floor). If he wants 48 literally, the bar doubles (48fps, 480 drawings on twos / 960 frames). His call — lanes do not decide it.
- **If the Colab render stalls again:** JANCTION top-up (~$0.92, needs wallet connect first) vs keep waiting on Colab. He already approved JANCTION as the backup and a card on file for free credits — the wallet connect is the remaining step.
- **Voice + original track timing:** when he records "ah, that's better" and when the PURPLE LOT track drops. His call, his voice, his music — never synthesized, never temp.
- **Quaternius zips:** still waiting on his Google Drive upload (see Blocked).
- **Publishing Cartoon Network draft releases:** separate repos, his call — not decided in a lane.

## 7. How to pick up

1. Read this HANDOFF.md first, then `docs/SHOW-BIBLE.md` and `docs/SHOW-PRODUCTION-STATUS.md`.
2. For 2D work: read `~/workspace/_cape-jones-parking-lot-2d/CHECKPOINT.md` (the authoritative 2D record) and `docs/CAPE-JONES-TV-SHOW-PLAYBOOK.md`. For 3D work: read `~/workspace/_cape-jones-parking-lot-test/CHECKPOINT.md`.
3. Check what other agents are already doing before starting anything (never start a duplicate session).
4. Resume from the stated next step — never restart, never re-derive finished work.
5. Land work branch → PR → merge, add-only. Stage finished work to the repo as it lands.
6. Update this HANDOFF.md in the same PR when the state changes. Verify with your own eyes before claiming anything done. Report true counts honestly — never ship a slideshow and call it animation.

## How we talk on these shows — PERMANENT (owner, 2026-11-29)

The owner is an artist and creative, not a developer. Talk to him the way the work is actually made:

- **Mix animation + director / production talk with wrestling + theater talk, actor talk.** Gimmick is the face, kayfabe is the story, moves + ring psychology + ring awareness are the identity, the story being told is the book being read. Wrestling is a beautiful science — like boxing but more poetic, like a screenplay / a play in a theater, but live like an action movie.
- **Code and file talk is the minority, and only in plain language.** Some of it is needed — what file, what repo, what got merged — but translate it: what he can see, what changed on screen, what to open, what happens next. Never lead with developer jargon, PR numbers, registry files, or branch names he cannot see. If a term needs explaining, explain WHY it matters in plain words and SHOW him the thing (render, video, playable link).
- **This rule lives everywhere the work lives.** Put it in AGENTS.md, in workflows, in handoff documents, and in every other doc/file that agents use to build these shows — so every lane, every agent, talks the same way, builds in the repos, and lands wired up into main cleanly and merged. Do not leave it only in this file.
- **Never ask him to reconfirm this.** It is settled. Record it and use it every time, without being told again.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->


## Spawn game and the rigged Tripo model (added 2026-12-18)
- Spawn game: Cape Jones, private, https://www.spawn.co/@mhvnsnt/cape-jones. Its home here: `spawn/` (handoff: `spawn/HANDOFF_2026-12-14.md`, dev log: `spawn/DEVLOG.md`).
- Marq's Tripo 3D Cape Jones, rigged for real-time (full skeleton, mocap clips, cloth cape, blinks, jaw, mouth cavity): `3d-assets/cape-jones-tripo/cape-jones-tripo-rigged.glb`, process and gate in `3d-assets/cape-jones-tripo/README.md`.
- The M Spawn world's copy of the same Tripo model (full 52-joint rig, retargeted CMU walk/idle/press, cloth cape data): `mspawn-world/assets/cape-jones-full.glb` + `mspawn-world/assets/cape-jones-cloth.json`. Made by `mspawn-world/tools/export_cape_jones_full.py`; gates in `mspawn-world/README.md`. The world grades the lot with the show's own grades (`production/pipeline/grades.py` -> `mspawn-world/assets/grades.json`).

<!-- INFLUENCE-STANDARDS-2026-12-18 -->
## THE FIVE INFLUENCES + INFLUENCE GATE (owner 2026-12-18) — run before any cut is shown as done

Owner: Metalocalypse, Aqua Teen Hunger Force, Gumball, JoJo's Bizarre Adventure, $UPEREGO are the bar ("get us towards their levels or better ... wire it up into the repo"). JoJo = universe languages only (canon §6).
- Study: `docs/influences/INFLUENCES-STUDY.md` (sourced, labelled fact / analogy / hypothesis; tool map to what this repo already has).
- Standards IS-01..IS-12: `docs/influences/INFLUENCE-STANDARDS.md`.
- Gate: `python3 production/standards/influence_gate.py CUT.mp4 --manifest production/standards/manifests/CUT.json --stage picture|delivery`. A FAIL is never shown to Marq as done. It sits on top of the rig gates (2D layer order, 3D full-skeleton motion), never instead of them.
- Floors: `production/standards/influence-floor.json`. When Marq approves a cut, run with `--approve "his words, time"`. The floor only rises; never edit a floor down by hand.
<!-- /INFLUENCE-STANDARDS-2026-12-18 -->
## Cold open "The Pensive Window" (added 2026-12-18)
- Folder: `production/cold-open-pensive-window/` (SCENE.md = his words + beat sheet + process, DANCERS.md = dancer sheet, tools/ = sitting-rig posing, dancer rigs, sets). 2D only, from the locked sitting rig.

- Round 3 (Dec 18): IK hands pinned to wrists, seat contact, shaded dancers, rig-traced eye insert; gate 25/25; approved window look locked in `production/cold-open-pensive-window/APPROVED-FLOOR.json`. Round 4 next: dancer concept sheets + outfits, house upgrade.
- Cold open round 5 (Dec 18): true steeple, only fingertips touch, palms apart, thumbs out; gate check fails on palm overlap below the fingertips. Proof: production/cold-open-pensive-window/proof/r5-*.png
- Cold open round 5b (Dec 18): Velvet's curly bangs over her eyes; house exterior and room detail upgrade with a detail floor gate. Proof: production/cold-open-pensive-window/proof/r5-house-exterior-upgrade-f12.png, r5-room-upgrade-velvet-bangs-f240.png
- Round 4 (Dec 18): hands up to full scale, forearms make a triangle with the hands, sides named (rig L = his right arm), face close-up shows both eyes blinking together, sound locked with a grunt slot (`audio/grunt_marq.wav`); gate 37/37. Dancer concepts: prompts in `production/cold-open-pensive-window/concepts/PROMPTS.md`, concept art + rig cut next.

### Muse request: pull the Cape Jones Spawn game code into spawn/game/ (added 2026-12-18 17:59 UTC, Claude, Spawn thread)
- Savi swapped Marq's Tripo Cape Jones (140 bones with the shoulder helpers) into the private Spawn game "Cape Jones" (https://www.spawn.co/@mhvnsnt/cape-jones) on Dec 18 and tested it; stills are in `spawn/proof/dec18_tripo_*.png`, log in `spawn/DEVLOG.md`.
- Savi can't commit to GitHub, and Claude's cloud workspace can't reach Spawn's git server. Marq doesn't do keys (line above: Muse gets them through the browser).
- Ask: Muse, from Marq's machine, get a Spawn agent token through the signed-in browser (Spawn: Menu > Agents > Tokens), clone the game's Spawn git repo (`https://git.spawn.co/@mhvnsnt/cape-jones.git`; if the slug differs, the game's URL slug is `cape-jones`), copy everything except `.git/` into `spawn/game/`, commit, push and merge to main. Repeat after each Savi round. Never commit the token. Steps also in `spawn/EXPORT.md`.


---

## PULL THE REAL FILES/CODE, NO HAND-TOOLING (owner order 2026-12-18 20:46 CST, emphatic, Bannon/Top Rope convergence + all games)

Show fixes/improvements on VIDEO and keep improving by pulling GTA VI, Lyra/Unreal, WWE 2K26 and every other named game's actual files/code — physics, boning, skinning, meshing, rigging, animation, cloth, collision, the industry-standard way each system is really done — instead of hand-tooling substitutes that keep producing defects/bugs. Research and audit first: the fixes already exist in the held material, agents have access to them, laziness/hand-tooling is why defects persist. This law goes in AGENTS.md, the repos, workflows, pipelines and handoff documents so every agent follows it without being told again.

### Top Rope convergence note (owner order 2026-12-18 20:41 CST)

Top Rope converges into Bannon (mix both branches, each fixes/adds to the other, video proof per wave; Savi builds Top Rope, Muse messenger only; HUD + labeled buttons always; referee-clean; source-exact animations with physics variation on top; no procedural ring fallback). Full text lives in mhvnsnt/Bannon-game and mhvnsnt/m-spawn.

<!-- APPROVED-DEFAULT-WALK-2026-12-19 -->
## Cape Jones approved default walk/idle (owner Dec 19, 2026 17:22 CST)
- APPROVED PERFECT / NEW DEFAULT: frontfix walk/idle in
  `spawn/quality/walkmasc-capecloth-frontfix/` (landed 69e235a9c1).
  Owner: "Okay perfect make that the approved new default... he should
  never regress or do any other different walk unless I say so. Or unless
  we are planning it for like a scene or something like that or like you
  just author something new or it's in the animation."
- Default clips: `walk_default_masc` / `idle_default_masc` (front-fixed:
  upright unhunched, arms outward never inward, elbows clear of waist,
  hands outside thighs, feet flat floor-tracked heel-strike/flat/toe-off,
  cape bone-collider cloth). Actor speed 1.12 m/s.
- Model: `cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  48,276,016 B sha256
  1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd
  (chunks + manifest + reassemble.py in the folder above).
- NEVER REGRESS: no other walk/idle as Cape Jones default in Spawn, 3D
  show, game, or proof renders. Campy hunched bent-arm walk is a labelled
  OPTION only. Exceptions only: owner says so, a planned scene reason, or
  a newly authored animation with a stated reason. Any different default
  is a regression and fails the gate before showing.
- Spawn/Savi: swap this GLB in as the Jones model, default walk/idle clips
  above, speed 1.12 m/s, campy selectable only; play-test front+side.
  Full instructions: docs/APPROVED-DEFAULT-WALK.md.
<!-- /APPROVED-DEFAULT-WALK-2026-12-19 -->

## NEVER-GUESSED-PLACEMENT LAW (Mars, 2026-12-20 13:24 CST, standing forever until Mars changes it himself)

Never build from guessed placement. We have been working on rigs and this is a full-stack production studio — you never need to guess anything. Always use Grease Pencil overlays, measurements, what we have supplied, and what has been approved. Never guess.

- Donor/tool additions attach ON TOP of approved positioning / pegging / placement. Improving never breaks or regresses approved working stuff.
- Compare vs the approved frame before showing. If the approved system/placement cannot be found, say so plainly and stop — do not invent placement, do not throw stuff together randomly.
- RIG-09 (locked perfect mouth): clean mouth substitution, inner art only, transparent background, never black outline / crop / oval / skin patch around a swapped mouth.
- RIG-10: donor/tool additions attach on top of approved positioning/pegging/placement, no guessed placement, improving never breaks approved, compare vs approved frame before showing. Blink inside exact eye interiors, two eyes always.
- Put this in every response, every conversation, every handoff: never guessed placement, Grease Pencil overlays + measurements + supplied + approved only.
