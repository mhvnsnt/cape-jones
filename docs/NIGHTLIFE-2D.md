# Nightlife 2D — Chowder texture + GTA-into-2D (owner direction Dec 18 21:31/21:38 CST)

We are creating late-night nightlife: lighting, vibes, warmth. The Chowder moving
texture (pattern fixed to screen/world, shape moves through it) is a signature:
uncanny warmth/comfort/familiarity, especially sensual moments. Full technique:
docs/CHOWDER-MOVING-TEXTURE.md.

## Cast and surfaces
- Velvet (deep brown, big dark-brunette curls, SHORT curly bang above nose at
  Roxie's level — verdict Dec 18 21:26), Roxie (fair, long red, bangs over eyes,
  tiger), Sable (tan, brown waves, snow-leopard): animal prints screen-fixed
  while dancing. Concepts production/cold-open-pensive-window/concepts/ v2 +
  painted Velvet; Roxie/Sable painted blocked by tool check, paid HF ~$1 awaiting
  owner money word.
- JEROME (original): Black man, diamond grill, watch, glasses, purple paisley
  suit, gold chain — many different moving textures at once (grill sparkle, watch
  diamonds, suit paisley, chain glint, lens sheen). characters/jerome/.
- Club: original 2D strip-club hangout, bead/velvet curtains Jones opens/walks
  through (curtain pattern screen-fixed while cloth parts), neon signage, stage
  light pools, fancy suits, jewelry sparkle.

## GTA VI material actually held (checked Dec 18, honest)
- mhvnsnt/chimera-save-garage (182 KB): Xbox GTA VI save download/edit/upload
  tooling, docs/ 50 files, preview/ 3, reference/ 5. Saves/catalogue/wardrobe/
  layout data — NO RAGE engine, meshes, or GTA animations held.
- mhvnsnt/so-real (120 MB): Leonida machinima base, cast/episodes/production —
  layout data + show models, street/car stand-ins (no GTA meshes held).
- mhvnsnt/dress-to-impress-gta: empty repo, idea only.
So the pipeline is translation, not extraction: read held save/catalogue/wardrobe/
layout data + owner save knowledge, redraw as ORIGINAL 2D.

## GTA-into-2D pipeline (2D is 2D law)
1. Lighting palettes: neon pink/cyan on purple night, sodium street pools, club
   magenta wash — sampled as palette cards, applied as 2D grade + rim light.
2. Club layouts: stage/pole/curtain/booth/bar floor plans from layout data,
   redrawn as 2D background plates with parallax layers.
3. Signage: original neon signs (no GTA logos/names), Chowder texture inside
   letter fills, flicker beats.
4. Outfits/cars/street props: wardrobe catalogue silhouettes and car shapes
   redrawn original 2D, patterns screen-fixed.
5. Vibes: crowd silhouettes, light beams, haze, bass-pulse scale beats.
Every piece: existing Cape Jones material first, proof video/picture, land main.

## No blockers (owner law, Dec 18 21:39 CST)
Any stopper/blockage: research the top-level industry-standard way to surpass it,
execute the workaround same session, never just note blocked/wasn't done. In
AGENTS.md, handoff docs, all repos, rules/laws.

## GTA VI engine/missions material — lawful routes researched Dec 18
Community RAGE 9 tooling exists and expects YOUR OWN copy (no keys/files shipped):
- Two-Play/openRAGE (Rust, Linux/Win/Mac, pushed Dec 19 2026): browse/extract
  RPF9 archives, map in 3D, models+textures+animations, metadata/text as XML,
  cutscenes/scripts; keys read at runtime from own executable.
- Ahmet-Dedeler/awesome-gta6-reverse-engineering: index of RPF9 explorers
  (PercyStar/Percy6Stars Linux, SixNG CLI glTF export, OpenRPF9), TTPF texture
  and ADAT/AWC audio decoders, format docs. Clean-room, own-copy only.
- GTA V route for practice/parallel material: CodeWalker + Sollumz (Blender),
  OpenIV/RPFView, keys from own GTA5.exe.
Exact next steps: (1) owner Xbox copy stays on console — extraction needs the
game files on a computer: PC release when it lands, or his own console files via
lawful backup route; agents prep tooling now (clone/build openRAGE + SixNG on
this VM, test on GTA V files if held). (2) Missions/scripts/cutscene data come
out as XML/text via openRAGE once files are present; translate structure, pacing,
lighting (timecycle) and layouts into original 2D. (3) Until files land, held
save/catalogue/layout data + save knowledge drive the 2D renditions — work never
waits on the extraction step. No pirated downloads, no leaked builds, no keys.
