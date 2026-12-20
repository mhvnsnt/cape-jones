# CHOWDER TEXTURE DEFAULT (owner Dec 20, 2026 15:40 CST)
Velvet and Roxie Chowder patterns are PERFECT as-is. Sable fixed to
cold-open pale snow-leopard rosettes. This method is the DEFAULT for
all dancers/outfits/textures/colours: pattern features in RIG UNITS x
SPEC scale (never absolute canvas pixels), screen-space Unmoving Plaid
masked to outfit only, clean plate underneath so shadows/linework stay
over the print, body moves through the pattern, scenes pass
scale=scene_scale, supersample below 0.65, seed 19.
Default pixel sizing: Velvet cheetah step30 rx3.5-7 ry2.5-5; Roxie tiger
period34 width9; Sable snow-leopard APPROVED Dec 20 16:30 CST: irregular blotch clusters
step46 rig units, rgb130,126,134, seed19 (scene-sable-chowder-moving-visible,
main 4381093dc255). Tiny pale rosette sizing SUPERSEDED (invisible in motion).
Never bigger, smaller, or different, and never randomize/recolor
identity pattern/colour, unless owner orders it. Pattern/texture/colour
replacements keep this sizing method by default.
Rig source: production/cold-open-pensive-window/rigs-golden/{velvet,roxie,sable}/rig.py
Proof: production/cold-open-pensive-window/scene-sable-chowder-default/

## Masking law (owner Dec20 15:56 CST)
Pattern/masking behind/within clothing only, never covering rig/body parts. Visible-surface owner map in z-order: mask = outfit fill is topmost visible surface, minus dilated ink linework; detail pixels excluded; scene print applied per character before another character covers her. Union-of-torso mask with post-composite stamp is banned (spots arms/hands/hair over outfit).

## Zoom + slow proof gate (owner Dec 20 15:57 CST)
To prove Chowder movement, zoom in (>=2x screen-fixed outfit crop) and slow the proof to <=1/4 speed. Proof-only inspection: finished scenes keep normal speed/framing and default pixel sizing. Never judge movement from a small full-frame normal-speed clip alone.

## Sable pattern movement APPROVED (owner Dec 20 16:30 CST)
Owner Dec 20 16:30 CST: "Yep that pattern movement is good. You can save that as her pattern scale and pattern movement how we can do when we replace the color or pattern for her cut to her outfits just like how we did with Roxy and Velvet and then that movement that motion was a little weird that might have just been a test motion it was still kind of a little weird we would need to make better walks and that it was a little fast and a little stiff not really a good walk but either way it's good for the test for the movement of the texture and the scale and everything. So it did good on what it did but we need to improve the walks going forward and now we can keep working on the rest of the stuff. This is approved"
Saved as Sable's pattern scale AND pattern movement default, same standing
as Velvet/Roxie perfect: screen-fixed Unmoving Plaid in final-frame
coordinates, masked inside outfit only behind linework/shadows/body,
percentile clean plate (no baked print moving with body), blotch step46
rig units x SPEC scale. When colour/pattern is replaced on her outfit
cuts, keep this scale and movement unless owner orders bigger/smaller/
different. Test traverse motion itself is NOT an approved walk: a little
fast, a little stiff, not a good walk. Improve dancer walks going
forward (natural speed, loose, feminine, floor-planted) before walk
scenes; pattern approval does not approve that walk.

## ARMS-FRONT LAW (owner Dec 20 16:56 CST)
Dancer upper arms/biceps, forearms and hands in front of the torso stay on the TOP layer, never phase beneath the torso (Cape Jones rule), any time they cross in front of themselves. Forearm behind bicep at the elbow, whole arm chain in front of torso stack: forearm z47, upper_arm z48, hand z50 via rig arm_zmap(pose). Arms go behind her only on purpose: Pose(arms_behind=True) or arms_behind_L/R (hand16/forearm17/upper18). Every renderer (render_character, wardrobe, outfit-rigs) composites through arm_zmap; Chowder pattern stays inside outfit outlines behind linework/shadows/body, arms over torso never patterned.
