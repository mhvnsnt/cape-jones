# Cape Jones Episode 1 — V23 King Chain Grapple, Temple Plate

**Status: owner verdict PENDING — NOT approved.** Landed for review, not as a locked/approved cut.
**Date:** Dec 27, 2026 (CST) · **Signed:** Muse Fringe

## The cut

- `ep01-v23-king-chain-grapple-temple.mp4` — 6,406,333 bytes, 12.37 s.
  SHA-256 `67e869419c10437697e8b4843dff901880493d0d86d34a02e3068f57794b4801`
- `proof-v23.jpg` — proof sheet from the rendered cut.
- No burned-in labels, scene names, or production cards in the picture (standing rule Dec 24). Labels live in this report only.

## What it actually is

The real King RDC (rolling death cradle) chain grapple, source-exact paired
attacker/receiver clips, not a hand-authored substitute:

`Wgyak > Wbd2 > Wgm3 > Wpb4 > Wgs5A > Wgs5B`

- Source: `kinrotsm.arc` (King motion archive), clips `rotsm_741`–`rotsm_752`
  (attacker/receiver pairs 741/742, 743/744, 745/746, 747/748, 749/750, 751/752),
  landed combined as `rotsm_741-752.json`.
- Pairing/chain data: `pairs.json` (cancel windows, presses, damage events,
  escapes from the source graph).
- Casting: attacker = Pantera, receiver = Cape.
- Cancel frames used in the render sequence (`render_v23.py` `segs`):
  parent clips cut to the next link at frames **64 / 165 / 130 / 190 / 96**
  (final link plays out its 96 frames).
- Background: `temple-plate.jpg`, the temple plate upgraded to the cold-open
  aesthetic (clean empty plate, fighters composited over it).

## Files in this landing

| File | Bytes | SHA-256 |
|---|---|---|
| ep01-v23-king-chain-grapple-temple.mp4 | 6,406,333 | 67e869419c10437697e8b4843dff901880493d0d86d34a02e3068f57794b4801 |
| proof-v23.jpg | 121,251 | 9d3fcb8cf553c585df1a0f3d65468cfe55ac7db218e39d255894524970d0f689 |
| temple-plate.jpg | 198,213 | 593ab46872382199e8de10d87cc604104c401f735d3d94771a13bc742005d647 |
| render_v23.py | 8,081 | da91b8cf513b124c41c87c4dff0c16cbcfab0f6ddb5c2273e71d295b593b12e2 |
| pairs.json | 242,592 | 8c760efd95abd6370391ee27fee2f5df87642c0cf10d3727cd9388639e3148af |
| rotsm_741-752.json | 1,857,743 | 4f4205f18d605907716f7140443b7237682d5cece933a277f74500fb2f09a001 |

## Defects — honest list

1. **Cape cloth mesh excluded.** Cape's cloth bones (`cape_*`) are unmapped in
   this retarget, so the cape cloth mesh is left out of the render rather than
   shown broken at rest. Cape reads without his cape cloth until the cloth
   bones are mapped/solver-run.
2. **Painter renderer.** This is a CPU painter's-algorithm raster render
   (`render_v23.py`, PIL), not the Godot/Blender in-engine render. Shading,
   sorting, and edges are below final standard; it proves the chain, pairing,
   and plate, not final picture quality.
3. **Camera/grounding imperfect.** Framing and foot-to-ground contact over the
   plate are approximate; expect float/slide in places, especially through
   the roll segments.
4. **Owner verdict pending.** V23 is NOT approved. Nothing here supersedes
   S01–S04 approved material; do not build on this cut as canon until the
   owner rules on it.

## Next, in order

1. Owner verdict on V23 (chain read, plate, casting).
2. Map + solver-run Cape cloth bones so the cape is present and colliding.
3. Re-render in engine (Godot) at final standard with grounded camera.
4. Only then lock as an Episode 1 segment.

— Muse Fringe
