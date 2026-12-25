# Dancers wardrobe: different cuts, moving Chowder texture, outfit trope

Owner Dec 20 14:50 CST. Status: NOT APPROVED pending owner verdict.
Approved rigs only (Velvet/Roxie golden APPROVED PERFECT, Sable only rig
APPROVED PERFECT). Supersedes the Dec 20 13:10 same-cut recolor outfits:
these are different CUTS with different silhouettes, vibes, colours and
textures, swapped in the rigs at the same scale/placement/pegging.

## Character language (locked, do not make him repeat it)
- Moving Chowder pattern/texture on their clothes, always. Her identity
  print (Velvet cheetah spots, Roxie tiger stripes, Sable snow-leopard
  spots, seed 19) is sampled in FINAL FRAME coordinates, masked to outfit
  fill only, shaded by the outfit's own luminance so cel shadows sit over
  it, ink linework never patterned. Body dances through the pattern:
  pattern fixed to screen, clothes move. Texture behind linework/shadows.
- Outfit consistent per scene. Changes happen off camera, on a cut, as a
  trope, never random: sometimes one girl changes, sometimes two,
  sometimes all three; sometimes matching outfits, sometimes similar
  colourway sets, sometimes own colours. Who changes is written per beat
  in the state machine (proof_build.py BEATS), never mid-shot.
- Every outfit, every cut, always carries the moving texture. Identity
  pattern/colour changes only on owner order.

## Cuts (silhouette-changing, gate proof/gate.json)
- cold-open: her identity outfit.
- spy-catsuit: torso + pants pieces (thigh/calf fill), zipper, belt.
- detective-trench: lapels, buttons, belt, flared coat overlay pegged to
  lower_torso (z 44, under forearms/hands).
- disco-dress: sash, pleated mini skirt overlay.
- evening-gown: sash bodice, long skirt overlay with slit.
- varsity-cheer: cropped top with midriff, stripe hem, pleated skirt.
Each cut has own colourways per girl plus a matching/similar colourway
set for trope beats. Registry wardrobe-registry.json.

## Proof
- proof/wardrobe-contact.jpg: 3 girls x 6 cuts, pattern in sheet coords.
- proof/velvet-roxie-sable-wardrobe-trope.mp4 (12s): matching spy ->
  one changes (Velvet trench) -> two change (Roxie+Sable disco) -> all
  matching gowns similar colourway -> all cheer dance. Subtitles exact,
  lines respond to what was actually said, Three Girls Dancing bed low.
- proof/gate.json: silhouette area/bbox per cut, pattern screen-fixed
  while body centroid moves, trope changes [1,2,3,3] on cuts only.
- Scene architecture: girls rendered clean as key poses, composited into
  the final frame, THEN print applied in final-frame coordinates. Baking
  pattern into a moving sprite is the banned regression.
