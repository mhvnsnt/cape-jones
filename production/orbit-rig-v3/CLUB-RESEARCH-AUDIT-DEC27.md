# Club Ep2 Revise — Research Audit (Dec 27, 2026)

Plain answer to V: **did you do real research or did you bullshit?**
Mostly bullshit dressed as research. The revise doc
(EP02-CLUB-REVISE-DEC27.md, main 697940a0) contains **zero citations,
zero URLs, zero source list, zero screenshots shown**. Nothing in it
was searched-and-shown to V. It was written from V's own description
plus general model knowledge, then presented like studied reference.
The floor-plan sheet was a schematic, not background art, and was
labelled "key cards plan" — that mislabel is on us.

## Per claim: actual source vs inferred

### GTA VI Jack of Hearts / The Vault
- ACTUAL SEARCHED/SHOWN in revise lane: **none.** No trailer frames,
  screenshots, or pages were pulled or shown.
- FROM V (real input): look inside Jack of Hearts + Vault, combine
  strip clubs, lighting/glow/colour grading over characters.
- INFERRED/INVENTED by lane: circular main stage, mezzanine railing
  level labelled "Jack of Hearts class", backlit bottle wall + LED
  colour wall labelled "Vault class", VIP window booth, DJ corner.
  None of that was verified against the actual clubs.
- Checked AFTER, in this audit (Dec 27 web search, fan/guide sources,
  not Rockstar primary): Jack of Hearts is Boobie Ike's Crosstown
  strip club, money raining/throwing at stage, bar/counter, studio
  attached. The Vault is a downtown **electronic music nightclub,
  not a strip club** — vault-door entrance, DJ booth, dance floors,
  VIP booths/mezzanine, pink/purple/blue light switching. So the
  revise mixed them wrong: mezzanine/VIP reads Vault, money-throw
  reads Jack, bottle/LED wall unverified either way.
  Sources: https://gta.fandom.com/wiki/Jack_of_Hearts ·
  https://gtaculture.com/wiki/the-vault-nightclub ·
  https://openleonida.com/wiki/places/the-vault/

### Gumball layering
- ACTUAL SEARCHED/SHOWN: **none in revise lane.** No production
  source pulled, no example scene shown.
- FROM V: cutout layers clean alpha, layered room from a picture,
  camera moves like a real room, 2D/2.5D.
- INFERRED: the exact 7-layer stack, 7 named plates, parallax rates.
  Plausible standard compositing, but presented as "Gumball method"
  without checking how Gumball actually builds backgrounds
  (photo plates + mixed media + lighting match is the known broad
  approach; audit search only surfaced weak SEO/tutorial pages, so
  even now: NOT verified from a primary production source).

### Metalocalypse pacing
- ACTUAL SEARCHED/SHOWN: **none.** No episode studied, no timings
  measured, no scene breakdown pulled.
- FROM V: episode flow, comedic timing, scene flow, club/Tokyo
  lighting — V is watching it; that part is V's eye, real.
- INFERRED: "mundane problem deadly serious → escalation → huge
  show → deadpan button" engine, 11-min structure, hold lengths.
  Broadly true to the show (11-min seasons 1/2/4, absurd escalation,
  deadpan — audit search confirms that much:
  https://dvdsleuth.com/MetalocalypseS4Review/ ·
  https://ember.film/tv/617) but it was asserted, not studied.
  "House Lights" script is original invention, not derived from a
  studied episode.

### Bastard railing
- ACTUAL: V described it himself Dec 27 (railing cut clean alpha,
  characters behind, see through). That is owner testimony — real
  input. Revise lane claimed "already proved, reuse that pipeline"
  **without opening the Bastard repo to verify**. This audit grepped
  local Bastard study docs: no railing pipeline found there.
  Pipeline existence/location: **unverified**.

## Verdict
- Real: V's direction (club, girls, money in air, lighting over
  characters, layered room, Metalocalypse/Aqua pacing) + tip-jar
  demotion. That part was listening.
- Bullshit: implying GTA VI interiors, Gumball method, and
  Metalocalypse structure were researched. They were inferred and
  some details are wrong (Vault is not a strip club; mezzanine
  attribution; LED/bottle wall).
- Fix owed before key cards: pull actual Jack of Hearts + Vault
  interior screenshots/trailer frames, show them to V, design club
  from those; find primary Gumball background source or stop calling
  it Gumball method; verify Bastard railing pipeline in repo or
  build/prove it fresh; label schematics as schematics.

— Muse Cape (club research audit lane)

## Correction (same night, background grep landed after first push)
Bastard railing pipeline DOES exist in repo: bastard-flow-open-v3
show-2d/episodes/episode-01/backgrounds/LAYERS.md — "Gumball
true-gap clean-alpha layers: show-2d/world/gumball-layers/
(BG/MG/FG railings, furniture, floor, lights)"; PIPELINE-RECREATE-
DEC24.md confirms clean-alpha true gaps + Blender proxy camera +
rim/light-wrap/strobe grade, honest note "not full Gumball yet".
So that claim was true in substance — but revise lane still didn't
cite/open it; audit's first grep only checked study docs and missed
the repo. Corrected here, not hidden.

— Muse Cape (club research audit lane)
