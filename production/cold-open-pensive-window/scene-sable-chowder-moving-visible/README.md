# Sable Chowder pattern actually moving (owner Dec 20 15:56 CST)

Owner: "The patterns not moving like childhood [Chowder] why do you keep
bullshitting on that?" He was right about what he could see.

## Root cause, measured
Her baked outfit print is LARGE grey snow-leopard blotches (~18-28 rig
units). The clean-plate median filter never removed them, so the print
that reads on screen was the baked print moving WITH her body. The tiny
pale rosettes laid screen-space on top were invisible in motion. That is
not Chowder.

## Fix (Sable rig only, Velvet/Roxie untouched perfect)
- Clean plate: block 92nd-percentile background estimate (white top to
  grey shadow bottom) removes the large baked blotches; cel shadow and
  linework stay over the print.
- Print: irregular blotch clusters at baked-print scale, step 46 rig
  units x SPEC scale, rgb 130,126,134, seed 19, coverage ~0.16 on outfit.
- Screen-space Unmoving Plaid: pattern generated once in final-frame
  coordinates, masked to outfit only, body moves through it. Scenes pass
  `spots=chowder_pattern(final_canvas)[y0:y1, x0:x1]`.

## Gate PASS (gate.json)
- Outfit centroid travel left to right: 680px. Pattern shift: 0px,
  pattern hash identical every frame.
- Pattern-on-outfit Jaccard left vs right: 0.0 (print she wears on the
  left is a completely different part of the screen-fixed pattern than
  on the right).
- Pattern on outfit 1570-1688px, contrast ~90 grey levels.
- Outside-outfit changed pixels: 0 (pattern inside clothing only,
  behind linework/shadows/body, owner Dec 20 15:56 CST).

## Proof
- `sable-chowder-moving-visible.mp4` 1280x720, 2s traverse left-right-left,
  static camera, big in frame.
- `slide-strip-left-center-right.jpg` same screen-x guide lines in all
  three panels; blotches sit on the same guides, body moves.
- `zoom-sable-torso-moving.jpg`

APPROVED owner Dec 20 16:30 CST: pattern scale + movement saved as Sable default (any colour/pattern replacement on her cuts, same as Velvet/Roxie). Traverse motion is test-only, NOT an approved walk: fast/stiff, improve dancer walks going forward.
