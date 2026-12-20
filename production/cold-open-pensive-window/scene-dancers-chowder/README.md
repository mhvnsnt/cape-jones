# Dancers Chowder outfit attached to model (Dec 20, 2026)
Owner Dec 20 12:44 CST: Sable elbow rig perfect, save as ONLY rig used
for her; Chowder texture on clothes attached to her model always like
cold open, never re-attached per scene; same Velvet and Roxie.

## How it is set up now
Each dancer rig carries it in SPEC and render_character applies it:
- SPEC['chowder_outfit'] = dict(default=True, pattern=cheetah/tiger/
  snow-leopard, seed=19, strength=0.80)
- render_character(pose, canvas=...) with NO spots/chowder arguments
  auto-generates the screen-space Unmoving Plaid pattern for ANY canvas
  (chowder_spots cache), masks it to the outfit only, ink/shadow kept.
- Pattern is screen-fixed while the body moves through it (Chowder).
- chowder=False is the only opt-out, owner order only.
Old bug: pattern was faint (x0.93, sparse) and SPOTS was fixed to the
1080x1350 spec canvas, so other canvases broke/mismatched and scenes
had to pass spots manually. Now denser, x0.80, canvas-auto.

## Sable only rig
rigs-golden/sable/rig.py = elbow upgrade (sensed elbow joints, forearm
z19 behind bicep, eye fix exact) + Chowder attached. Owner approved
perfect Dec 20 12:44 CST; this is the only Sable rig from now on,
older Sable rigs superseded.
Gate: chowder_px velvet 6105 / roxie 6630 / sable 6701 on outfit,
outside-outfit 0 all three. Proof dance rendered with no texture
arguments passed anywhere.
