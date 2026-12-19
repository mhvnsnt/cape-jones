# Round: Tekken material into the show + Duet standard + dancers (2026-12-18)

Owner order 2026-12-18 20:52 CST, substance: Pantera hand curl good but all
fingers at all joints; pull Tekken 7 material we hold into cape-jones wired
by show use (cutscenes, arenas reskinnable, rigs), not labelled silos;
Western Heart is an Eastern-mind/Tekken 7 mod and Tekken 7 is its base;
Velvet/Roxie/Sable concept art + rigs, more BROTHERMAN rigs; study Claude
Duet's workflow from repo docs and work that good everywhere, standard/gate,
only improve, never lower the bar, keep showing finished work fast.

## Proof (watch these)
- `production/cold-open-pensive-window/proof/dancers-dance-proof-2026-12-18.mp4`
  — 8 s, 1280x720, 24 fps. Velvet/Roxie/Sable dancing on the purple lot from
  the EXISTING dancers.py rig (no redraw), three dance styles, record-scratch
  FREEZE at 6.0-6.5 s. Eye-checked frames: outfits read (cheetah one-piece /
  tiger bandeau / snow strappy), hair silhouettes distinct. Defects named:
  arms stiff at extremes, Sable eyes wide, same pink heels on all three,
  no concept-art likeness yet (paid step below).

## Landed this round (Wave 1 + standard + ready pack)
- `docs/DUET-STANDARD.md` — Duet workflow extracted from repo evidence,
  standard/gate, AGENTS.md paragraph proposed at its end.
- `docs/TEKKEN-SHOW-WAVES-2026-12-18.md` — exact inventory in-vs-missing and
  ranked waves 1-7 by show use. Headline: real extraction lives in
  game-reverse-engineering (57/57 clip banks, decrypted pakchunk0/1),
  western-heart holds decoders + baked results, teardown-tekken7 is docs.
- Finger rig: `characters/shared-rigs/finger-rig/` + reference skeleton
  GLBs (48 finger nodes measured). Clip banks are 23-bone/no fingers, so
  all-finger-all-joint curl is a rig layer; gate = 30 curl joints proof.
- Decoder core: `production/tools/anim-decode/` (10 tools + kin/pan slots).
- Show clips: `characters/cape-jones/animation/show/` (12 baked clips).
- Stage: `production/stages/dojo/stage.glb` (5.49 MB, 285 meshes) reskinnable.
- Dancers/BROTHERMAN ready pack: `production/dancers-brotherman-ready/`
  (sheet specs, 11 prompts, rig plans). PAID steps named, not spent:
  Hugging Face ~$1 dancer concepts; FLUX Kontext BROTHERMAN flex/open hands.
  Both wait for owner's money word; everything else free/local.
- `docs/ROUND-TEKKEN-DUET-MANIFEST.json` — bytes + SHA-256 per landed file.

## Percentages (proof denominators)
- Wave 1 of 7 landed: finger rig + decoder + show clips + 1 stage.
  Banks (Wave 2, 57 banks/358 MB), move data (3), more stages (4),
  cutscenes (5), customization (6), cloth/physics ref (7) inventoried exact.
- Dancers: design+2D rig+dance proof done; concept art 0/4 images (paid),
  cut-from-concept rigs 0/3 (after concept approval).
- BROTHERMAN: Rig Jones 3 accepted; flex/open/grab swaps 0/3 sets (paid
  source drawings), plan ready on existing pivots.

## Next ranked
1. Wave 2 banks into production/animation/banks/ (blob-API, <20 MB/file).
2. Pantera all-finger curl proof on finger-rig gate (round-6 crew).
3. Owner money word -> dancer concepts -> cut rigs -> dance video.
4. Stage exports one at a time from held uassets, reskinned.
5. Cutscene reference wave + camera-track extraction gap.
