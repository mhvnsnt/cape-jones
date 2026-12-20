# Synfig + Krita + Pencil2D wire — Cape Jones, 2026-12-20

All three pulled in, run headless, and wired to Cape Jones sliced pieces
(`../../sliced/`, locked T-pose v8 layout, canvas 550x750 = half of 1100x1500).
Movement test (each tool): 12 frames @12fps, body bob + cape sway + head bob
+ right-arm raise. Originals untouched. No repo PR (parent lands).

## Versions / downloads (official)
- Synfig Studio 1.5.5 — https://github.com/synfig/synfig/releases/download/v1.5.5/SynfigStudio-1.5.5-2026.03.15-linux64-79bf7.appimage
  115,539,968 B, sha256 b85aabc26f690a0c150d2143c656c17f358b73abbedf8d01007f15a7a95740e9
  -> `~/workspace/tools-industry/` (verified copy)
- Krita 5.3.5 (git 1706bc8) — https://download.kde.org/stable/krita/5.3.5/krita-5.3.5-x86_64.AppImage
  364 MB, sha256 05bfa8e17d61c5f626842892f48c9074503708d1ddd1d87ad841dd2d2af19fa8
  -> staged `/opt/tools-industry-wire/` only: home-quota copy truncated at 66 MB
     (removed); re-copy when quota allows.
- Pencil2D v0.7.2 — https://github.com/pencil2d/pencil/releases/download/v0.7.2/pencil2d-linux-amd64-v0.7.2.AppImage
  60,471,800 B, sha256 4034b036258b6a13d4540911ebce085f31ee18a9dacf438845ac71998d42ff91
  -> `~/workspace/tools-industry/` (verified copy)

## Environment blockers + free ways around (all actually used)
- /tmp 100% full (512M tmpfs), home disk quota exceeded repeatedly (parallel
  lanes; ~35 MB headroom at worst) despite 37 GB free on volume. AppImages
  staged on system overlay `/opt/tools-industry-wire/` (ephemeral, 7.2 GB free),
  TMPDIR there; small outputs copied to workspace. Synfig+Pencil2D AppImages
  later copied into workspace/tools-industry when quota freed; Krita still owed.
- No /dev/fuse: Synfig type-1 AppImage fails `libfuse.so.2` then
  `fuse: device not found / Could not mount AppImage` (libfuse2t64 .deb extracted
  to overlay; apt install blocked by unsigned mirror + dpkg lock held by another
  lane). Way around: 7zip .deb extracted, ISO listed/extracted, zisofs files
  decompressed in Python (2314 files, 0 failed; script `/opt/tools-industry-wire/unzisofs.py`),
  soname symlinks recreated (+libmlt++.so.3/libmlt.so.3). `synfig --version` -> `synfig 1.5.5`.
- Krita/Pencil2D Qt: no offscreen plugin (xcb only / wayland+xcb). Xvfb unix
  socket/lock in full /tmp fails; used `Xvfb :99 -listen tcp -nolisten unix -nolock -ac`,
  DISPLAY=127.0.0.1:99. AppImages `--appimage-extract`ed once, AppRun reused.
  Versions: `krita 5.3.5 (git 1706bc8)`, `Pencil2D v0.7.2`.
- Krita Python: GUI plugin + kritarunner both need
  `PYTHONHOME=<extracted>/usr` else `Failed to import encodings module`.
  kritarunner headless: `importAnimation` segfaults (no view), `add_blank_frame`
  action is None, setPixelData creates no keyframes. Way around: GUI Krita under
  Xvfb + pykrita plugin (`krita/capewire_plugin.py`, enable_capewire=true in
  kritarc) -> importAnimation ok=True, .kra saved; quit didn't exit (timeout
  kill after save). Then CLI `--export-sequence` rendered 12 PNGs.

## Per tool
### Synfig — `synfig/`
`python3 build_assets.py && python3 synfig/build_sif.py`
`./synfig/run_synfig.sh -i synfig/cape-jones.sif -o synfig/frames/cape.png -t png --fps=12 --begin-time=0f --end-time=11f`
- `cape-jones.sif`: 11 import layers (sliced PNGs; transformed arms in
  `synfig/assets/`), animated tl/br waypoints (transform animation), grey bg.
  File layer order is bottom-first. Warnings: solid_color point1/point2/expand/
  antialias/feather rejected (defaults used, bg still fills).
- Out: `synfig/frames/cape.0000-0011.png` (12, hashes differ), `synfig/cape-jones-synfig.mp4` (ffmpeg from PNGs).

### Krita — `krita/`
Plugin creates 550x750 doc, paint layer + enableAnimation, importAnimation(12 frames).
`./krita/run_krita.sh --nosplash` (plugin installed in overlay HOME pykrita)
`./krita/run_krita.sh --export-sequence --export-filename krita/frames/cape.png krita/cape-jones.kra`
- Out: `krita/cape-jones.kra` (3.1 MB), `krita/frames/cape0000-0011.png`, `krita/cape-jones-krita.mp4`.

### Pencil2D — `pencil2d/`
`python3 pencil2d/build_pclx.py`
`./pencil2d/run_pencil2d.sh pencil2d/cape-jones.pclx --export pencil2d/cape-jones-pencil2d.mp4 --width 550 --height 750 --start 1 --end 12`
- `cape-jones.pclx` (2.7 MB): camera 550x750 + 11 bitmap layers x 12 keyframes,
  per-piece topLeft offsets. Gotcha: decimal topLeft values are ignored
  (render at 0,0) — integers required; topLeft is relative to canvas centre.
- Out: `pencil2d/cape-jones-pencil2d.mp4` (550x750, 12 frames, Pencil2D-rendered),
  check frames in `pencil2d/frames/`.

## Shared
`build_assets.py` (locked layout + offsets + 12 composite frames in `frames/`,
used by Krita import; Synfig/Pencil2D use pieces directly), `placements.json`, `logs/`.
Staging/extracted trees (ephemeral): `/opt/tools-industry-wire/{synfig,krita,pencil}-extracted`.
