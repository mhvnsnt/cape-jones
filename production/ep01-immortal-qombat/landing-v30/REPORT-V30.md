# Cape Ep1 V30 — hand-built sparks removed, no fake T8 effects — Muse Fringe

Dec 28, 2026. Copied from the V29 render (`render_v29.py` → `render_v30.py`).

## Removed entirely
- V29's hand-built flat procedural hit/block/counter/launch sparks: the radial
  lines + ellipse overlay drawn in `emit()` are deleted, along with every
  `fx`/`fx_age` parameter and call. No hand effects of any kind are drawn in V30.
- Gate: `grep` for spark/ellipse/effect-drawing code in `render_v30.py` is clean.

## Kept exact from V29
- Models (Cape left, Pantera right, V22 warpfix Pantera), temple plate card,
  HUD (health bars, timer, names), cinematic cameras, cape cloth.
- Source hit reactions: distinct reaction clip per attack from the held Tekken
  hit bank (`common_396/750/753/748/751/752/754/755/324`).
- Collision/contact timing: defender holds stance until the impact frame,
  reaction starts at contact.
- Pushback spacing after contact (0.06–0.18 m by move strength) and
  2-frame hitstop freeze on contact.
- Ending King chain grapple, Pantera wins. No burned production labels.

## Honest T8 effects state
Real Tekken 8 Niagara hit/block/counter effects are **not in V30 yet** — held
T8 material is frame data/clip maps only, 0 Niagara VFX assets held, and
extraction needs PC T8 pak files that are not held (Xbox owned, no PC).
Full detail and the community route (FModel + retoc + UAssetGUI; Nexus 1245
Heihachi Legacy; tekkenmods 7547/7805; NoHitEffects 1264 naming the
common/heavy/counter/block assets) are in `T8-EFFECTS-INVENTORY.md`.
No flat procedural substitute is used in their place.

— Muse Fringe
