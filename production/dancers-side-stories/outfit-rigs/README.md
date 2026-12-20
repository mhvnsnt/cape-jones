# Dancer outfit rigs: Chowder pattern inside outfit outlines

Owner Dec 20 15:56-15:58 CST: patterns and masking behind, within their
clothing like Chowder, not covering up their rig and body parts. Make rigs
of them with all these outfits, textures and patterns inside their outfit
outlines within their linework and shadows.

## Layer order (per outfit piece)

1. **Fill plate** - flat outfit colour clipped to the outfit outline
   (`pieces/<girl>/<cut>/<piece>-fill.png`)
2. **Chowder pattern** - screen-space Unmoving Plaid, masked to fill only
   (`<piece>-mask.png`); body moves through pattern, pattern stays on screen
3. **Shadow + linework overlay** - cel shadow multiply, ink, trim
   (`<piece>-shadow-linework.png`), drawn over the pattern
4. **Body pieces** in rig z-order (forearms, hands, head, hair) over outfit

Previous wardrobe proof applied print after whole-frame composite, so it
could paint over arms/body in front. This renderer applies pattern at the
outfit piece's own z, before shadow/linework and before body pieces.

## Pieces

Velvet, Roxie, Sable x cold-open, spy-catsuit, detective-trench,
disco-dress, evening-gown, varsity-cheer. Each piece pegged to approved
rig slot/pivot/parent/z in `pieces/outfit-rig-registry.json`. Same scale,
placement, pegging for every outfit swap.

Identity defaults locked Dec 20 15:40 CST: Velvet yellow cheetah step30
rx3.5-7, Roxie orange tiger period34 width9, Sable white snow-leopard pale
rosette step40 ring4.4-6.4 dot0.9-1.6, seed 19, rig units x SPEC scale.
Never bigger/smaller/different/randomize/recolor unless owner orders.

## Proof

- `proof/outfit-rigs-contact.jpg` - all girls x all outfits
- `proof/dancers-outfit-rigs-chowder-inside.mp4` - travel proof
- `proof/dancers-outfit-rigs-zoom-slow-proof.mp4` - zoomed slow proof
  (proof only; finished product normal speed)
- `proof/zoom-slide-strip.jpg` - bodies travel, pattern screen-fixed
- `proof/gate.json` - GATE PASS: pattern diff outside outfit = 0 px all
  girls (arms-over-torso pose), ink core diff <= 4 px AA edge only,
  pattern subset of outfit mask, pattern layer screen-fixed

APPROVED by owner Dec 20 2026 16:55 CST (see Approval below).

## Approval (Dec 20 2026 16:55 CST)

Owner, verbatim: "Yep, those are approved and landed and then we can do different textures, different colors and always have them where when they're on screen they have the chowder moving texture effect on them and then we'll make more outfits for them later and more different cuts and styles and things like that but this is enough for now and then for now we'll just swap out different textures and different effects and different things on the little chowder universe like texture moving pattern thing so this is approved so far."

Locked from this approval:

- These outfit rigs are APPROVED and landed; use them as the dancers'
  outfit base. Velvet/Roxie/Sable x cold-open, spy-catsuit,
  detective-trench, disco-dress, evening-gown, varsity-cheer.
- Whenever the dancers are on screen, their outfits always carry the
  Chowder moving texture effect: screen-space pattern inside the outfit
  outline, behind linework/shadows/body, body moves through pattern.
  Never baked into a moving sprite, never stamped after composite.
- For now: swap different textures, colours and effects on this same
  Chowder moving-pattern system. Identity pattern/colour/scale changes
  only on owner order (default pixel sizing locked Dec 20 15:40 CST;
  Sable pattern scale/movement approved Dec 20 16:30 CST).
- More outfits, cuts and styles later, owner-ordered; this set is
  enough for now. New cuts enter NOT APPROVED until owner verdict and
  must use the same fill/mask/shadow-linework split, same scale,
  placement, pegging, pivot, parent and z.

## Next scenes (ranked)

1. Next dancers side-story scene rendered direct final-frame with
   `outfit_rigs.render_girl` on these approved rigs, texture/colour
   swaps on the Chowder system, outfit consistent per scene, changes
   only on cuts/off camera as written trope (one/two/all matching).
2. Rebuild wardrobe trope scene/contact on fixed mask + approved rigs.
3. More FLA pieces per cut later (hats, sunglasses, trench collar) in
   the same fill/mask/shadow-linework split, pending owner verdict.
