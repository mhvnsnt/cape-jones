> CORRECTION Dec 21 09:49 CST (owner): the BEFORE cut (both 3D, arena,
> health bars) IS Episode 1. The AFTER cut (2D Jones vs Pantera, fight-v2)
> is NOT part of Episode 1 — move reference only, never episode base.
> See ../timeline-audit-dec21/README.md.

# Fight upgrade Dec 21 — Pantera/Cape temple fight, moves, echo vocal audit

Owner Dec 21 03:11 CST: decoded/decrypted/extracted modding-community material, no
backwards/twisted/mislabeled bones; Western Heart fixed Pantera moves into the show,
grapples and all moves working, Cape Jones moves too; upgrade temple arena, Cape rig
cape clipping, knockdown; piece by piece. Echo vocal chain (echo ~2:02 to end) — did
it land in repo? Ranked suggestions.

Status: NOT APPROVED pending owner verdict.

## Proof
- proof/fight-upgrade-proof.mp4 — V18 temple fight (before, 10s) then fight-v2
  Jones 2D Tekken-move fight vs Pantera 3D (after base, 15s), labeled.
- proof/fight-upgrade-contact.jpg — eye-checked contact sheet.

## Echo vocal answer: NO, not in repo
Audited mhvnsnt/cape-jones main (HEAD d8070ded81 at audit): no echo vocal chain
file/commit found. Landed vocal is Dec20 master + Dec21 default-voice pack
(owner-vocal-v18-dec21, f4bb2195). Echo-from-2:02 version never landed; other
agent must push it or it gets rebuilt from default master with echo tail at 122s.

## What is actually held / fixed
- Pantera 3D classic V6 warpfix GLB: 30+ clips incl neutral, t3_light/medium/heavy,
  t3_block, t3_hit, t3_hit_launch, t3_ko (knockdown), win_a/b, intro, dashes.
  Exact pants design APPROVED PERFECT Dec20 22:51.
- Jones 2D fight moves (fight-v2, contact-measured): Jin stance/jab/come-on,
  Steve cross, Paul body punch, Law kick, common block/recoils, Alisa closing
  stance borrowed read-only. Registry jones-episode-moveset-registry.json with
  source file/sha/clip per move. Jones 2D only, Pantera 3D only in this cut.
- Tekken7 held banks: kinrotsm.arc, common.arc, dnc bank; decoder TKMovesets2
  (Kiloutre, GPL-3.0, modding community) — decoded route, facing conversion
  proven (dnc arms-down fix 8ad89f90). Steam TEKKEN 7 owned app 389730.
- Western Heart main e0034a1f: Pantera grapples largely DONE Dec4-9 lane.
  game/assets/anim/t7/king/throws/pairs.json 25 inputs/27 entries/106 situations,
  42 chain parents/74 links, 267 clips sha256; Giant Swing, Muscle Buster,
  Reverse Arm Slam chain, Arm Breaker>Chicken Wing>RDC all paired attacker/
  receiver, escapes, exact damage, FBIK worst joint 0.0001m, parity 78/78.
  King graph 772 baked clips, moves.pack 178 moves. Owed only: Ultimate Tackle,
  downed/item throws, Honest Hold legacy, pose residuals named.
- Cape Jones moves: Alisa ASA bank 700 clips, 96 wired moves, only 5 throw
  inputs, no chains; cyborgx 514 rows. Facing trap: cape-jones.glb faces -Z,
  pantera +Z. Wire pairs.json+267 clips+t7-throw-clips/t7-fbik into show.

## V18 temple defects (eye-checked frames 92-132s)
Flat untextured procedural temple, lily-pad discs, egg lamps; Cape washed white,
cape stiff slab through leg; feet floating; scale/root jump f108; timer reset
mid-segment; clinch interpenetration f124; NO knockdown/KO beat, cuts to title.
No temple/arena GLB or plate held anywhere — temple must be built/replaced,
not tweaked. Purple-lot plate is held and higher quality.

## Upgrade order (piece by piece, snowball)
1. Temple arena real plate/mesh (Tekken stage stg export or generated plate
   locked to show style) replacing procedural temple; lighting/grade match.
2. Pantera grapples exact paired clips from Western Heart/King bank, facing/
   contact gate per move, then all remaining King moves registry-complete.
3. Cape Jones move expansion: knockdown/getup, grapple receiver, throws —
   real Tekken common-bank clips retargeted to 2D rig, cape cloth colliders
   (penetration gate already 0.000-0.014% idle/walk) on every fight pose.
4. Knockdown beat: Pantera t3_ko / Jones downed + getup, announcer KO cue,
   health/timer state continuous, no reset.
5. Echo vocal: land or rebuild echo tail 2:02-end, attach V19 with default
   voice master + mixed announcer bank.
6. Camera: fighting-game framing, hit-stop/shake on contact, slow-mo finisher.
7. Crowd/atmosphere, god rays/occlusion backend already registered.

## Honest limits
Blender Eevee/Workbench render unavailable/slow on VM (EGL), Pantera KO clip
exists in GLB but new alpha render owed via rasterizer route. No pirated
downloads; lawful held/owned/modding-tool routes only.
