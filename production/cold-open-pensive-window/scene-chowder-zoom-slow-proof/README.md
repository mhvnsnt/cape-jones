# Chowder zoom + slow movement proof gate

Owner Dec 20 15:57 CST: stop worrying about size; zoom in and slow it down
to see/prove the Chowder movement. Slow/zoom is proof-only inspection,
never the finished product speed or framing.

## Gate (every Chowder proof, from now on)
1. Zoom crop >=2x on the outfit, crop held fixed in SCREEN space (never
   follows the body), so the pattern visibly stays while the outfit
   travels through it.
2. Slowed to <=1/4 speed in the proof video only.
3. Measured: pattern layer byte-identical all frames, outfit centroid
   travel >250px, pattern-on-outfit >250px, outside-outfit = 0.
4. Screen-fixed guide lines allowed in proof only, labelled proof only.
5. Finished scenes keep normal speed/framing and default pixel sizing
   (docs/CHOWDER-TEXTURE-DEFAULT.md); zoom/slow never changes pattern
   scale, colour, or identity.

Proof: chowder-zoom-slow-proof.mp4 (Velvet, Roxie, Sable travelling
through screen-fixed identity print, 2-2.7x zoom, 1/4 speed),
zoom-slow-contact.jpg, gate.json. NOT APPROVED pending owner verdict.
