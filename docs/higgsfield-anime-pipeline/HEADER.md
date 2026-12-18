# cape-jones — both (2D version + 3D version, separate)

Copy this whole `pack/` folder into the show repo. Then replace the two
placeholders above, in this file only:

- `cape-jones` — the name of the repo this pack now lives in.
- `both (2D version + 3D version, separate)` — the class of that show: `2D-only`, `3D-only`, or `2D + 3D`
  (both versions, kept separate).

Nothing else in the pack names a specific repo or show. Every other file
works as-is in any show repo.

Class reminder:

- **2D-only** — use `ROUTE_2D.md`. Generated video is a 2D-route tool.
- **3D-only** — use `ROUTE_3D.md`. Generated video is previz / reference /
  inserts only. Final shots are real 3D models and rigs.
- **2D + 3D** — use both routes, as two separate versions of the show.
  Never merge them unless the owner says to merge them.

Classification note (2026-12-16, from actual README/tree): README show repo; root 3d-assets/, blender rigs, donor-fla-rig-pull/, toon-boom-linux/. 2D route for 2D version, 3D previz-only route for 3D version, never merged unless owner says.
