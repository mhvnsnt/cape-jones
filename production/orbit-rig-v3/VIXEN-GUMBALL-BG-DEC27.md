# VIXEN Gumball-method layered background — Dec 27

Status: **VERDICT OWED, not approved.** Wide magenta key card owner liked ("good start", Dec 27 23:21 CST), preserved exact (sha in manifest).

## Gumball research (checked, cited)
- Mixed media against live-action/photo backgrounds; Maya CG, Photoshop backgrounds, Flash + After Effects 2D/comp; boards → animatics → CG+2D together. https://www.animationmagazine.net/2011/05/gumball-begins-reign-of-color/
- Background Supervisor (S5, Luca Schenato): background setups combine 3D rendering + photographic + 2D elements, prepared for compositing where 2D characters integrate into layered background worlds. https://lucaschenato.com/the-amazing-world-of-gumball
- Watterson house/Elmore = manipulated photos of real places; comp lighting/shadow/grade glues styles. https://eathealthy365.com/the-unique-art-style-of-gumball-explained/
- Honest limit: no public Watterson-house PSD/layer file found. Exact layer stack below is our production adaptation, labelled as such — not claimed as their file.

## Our adaptation (highest grade we can prove now)
Depth back→front, every layer separate clean-alpha PNG, movable:
1. `L0-back-wall-cleanplate.png` — back wall, VIXEN sign, mezzanine, DJ (clean plate)
2. `L1-midground-stage-bar-booths.png` — stage, dance floor, bar, booths (shaped mask, no square cut)
3. `FX-light-beams.png` — beams sweep/pulse, never baked into plate
4. `FX-haze.png`, money-behind (`FX-money-bill-sprite.png` instances fall/rotate)
5. Character layer — grade animates per light state (CLUB-MAGENTA → CLUB-CYAN → HOUSE-UP → magenta)
6. `L2-foreground-railing-tables.png` — railing/tables in front, true-gap see-through, fastest parallax
7. Money-front instances, `FX-disco-sparkles.png` disco-ball sparkle layer

## Areas built (new angles, same club/style, verdict owed)
- `proof/ep02-club/areas/area-bar.jpg`
- `proof/ep02-club/areas/area-stage-dancefloor.jpg`
- `proof/ep02-club/areas/area-stairs-mezzanine.jpg`
- `proof/ep02-club/areas/area-outside-parking.jpg`
Each area still needs its own L0/L1/L2 separation pass before episode use — wide shot is the separated/proven one.

## Proof
- `proof/ep02-club/vixen-layered-movement-lighting-proof.mp4` — 96f/24fps 1280×720: parallax (fg fastest), beams sweep, disco sparkle, money falls front AND behind railing, Cape behind railing with magenta/cyan/house-up grade over him.
- `proof/ep02-club/areas-contact-sheet.jpg`, `layers-exploded-sheet.jpg`, `proof-frame-magenta.jpg`, `proof-frame-houseup.jpg`
- Manifest: `master/ep02-club/vixen-layers-manifest.json`; build: `master/ep02-club/build_vixen_layers.py`

## Honest defects
- Money sprite is flat/simple vs painted plate; needs painted bill art.
- Railing true-gap key leaves some holes in ironwork; hand-clean mask owed.
- Area plates are single plates, not yet separated; character scale/placement in proof is demo only.
- No 3D proxy/projection yet (Gumball S5 used 3D+photo setups); parallax layers are the 2.5D step.

— Muse Cape (VIXEN gumball bg lane)
