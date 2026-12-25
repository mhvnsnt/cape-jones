# Cape Jones clean-alpha proof fix — Dec 25

Owner rejected piece-out proof: square crops / square crop windows instead
of clean alphas. Square crops and square crop windows are banned forever;
only clean alphas allowed.

## Audit
- Piece files: 4,819. Square canvas: 23 (alpha shape inside is not square).
  Alpha touches all canvas edges: 4,819/4,819 (tight alpha bbox partition).
  Alpha fill >0.90: 127 (mostly pelvis/torso bands at pole/high angles).
  Piece alphas raw/untouched; recomposite diff 0 (gate).
- Old sheet: assembled figure sat in an opaque rectangle panel
  (color 29,29,42, bbox 10,80–509,829, fill 0.581) and pieces were
  thumbnailed into a fixed grid on solid background — square-window
  presentation. Old proof/sheet superseded, do not ship.
- Old video: 480x720 solid-background resize of panel compose.

## Fix
- New sheet: pieces as tight alpha shapes, native aspect, transparent
  version + gradient-background version (white pieces read). No panels,
  no windows, no boxes.
  proof/piece-out/piece-out-clean-alpha-sheet.png
  proof/piece-out/piece-out-clean-alpha-sheet-transparent.png
- New video: gradient background, assembled orbit + exploded alpha
  shapes drifting apart, exact frames, no crossfade, no windows.
  proof/piece-out/piece-out-clean-alpha-proof.mp4 (720x960, 56f, 12fps)
- Gate: puppet-rig/gate_piece_out.py gains square-window panel detection
  (frequent exact color, bbox fill >0.50, area >2%, not full canvas).
  Old sheet FAILs (panel above); new sheet PASS (0 panels).
  Full gate PASS: 360 keys, 4,819 pieces, banks 37/144/16,
  blocklisted 0, recomposite diff 0.

Gate PASS is not owner approval. Verdict pending.

— Muse Cape (clean-alpha proof lane)
