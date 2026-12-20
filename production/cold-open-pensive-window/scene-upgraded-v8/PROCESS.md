# Pensive Window v8 — process / gate

Base: v7-audio exact (boss voice, Roxie Chowder stripes, v6 gate post).
Changes ONLY boss 2026-12-19 21:19 + 21:21:

1. Sable front crossing both ways, layer swap only at crossings:
   - Layout (original): Sable x 820->3330 f270-380, back layer (y<1950)
     meant Jones drawn over her while crossing (f340 v7 own-eyes).
   - v8 int_world: sable_front = 336 <= f < 644. Front list drawn after
     Jones. f336 centre x~2420 reaches Jones left edge (chair_cx 2720).
   - Pull-back x returns 3330->820 f600-680, interior dissolves 624-648:
     she crosses back right-to-left IN FRONT, f644 (x~1850, clear of
     Cape/chair) returns to original back layer left side behind girls.
   - Before f336 / after f644: v7 layering exact, frames 192-335 cached
     byte-identical v7-audio; eye insert 408-455 cached.
2. Exterior moving yard light (ext_light_spill in build_scene_v8.py):
   world-coordinate pink spill trapezoid sill->yard (sway+pulse), 4
   projected disco colour pools drifting, 240 precomputed twinkling
   flecks drifting down/out, breathing window halo (pane masked).
   Quarter-res soft overlay upscaled; camera zoom carries it beginning
   zoom-in and end zoom-out. Measured world overlay movement:
   f30->60 meanabs 13.67, f690->710 meanabs 10.82 (yard region).
   Pure exterior frames: same overlay extracted on black, exact
   ext_camera crop, screen-blended onto cached v7 frames (fast_ext.py);
   gate f30 fast vs full-render meanabs 0.61/255, own-eyes same look.
   Dissolve/interior frames full-rendered by build_scene_v8.py.

Render route: no GPU on VM; Kaggle/Colab blocked boss no-tap/no-outsource;
Blender EEVEE/Godot wired-ready (render-studio/README.md). Studio CPU:
precomputed flecks, cached unchanged frames, Pool(3)=cores-1, resumable
skip-existing, libx264 crf18 veryfast. Machine heavily shared with other
lanes (load 8-19) — wall time long, user CPU small; one corrupt frame
(f629, killed pool mid-write) detected by PNG verify + re-rendered.

Gate own-eyes: gate-f030/690 exterior yard pools/flecks; gate-f340 Sable
in front of Cape; gate-f630 crossing back in front; mp4-f340 extract same.
Verified: 720/720 frames, 30.00s, 1920x1080, 24fps, H.264+AAC (v7 mix),
full-decode OK, sha256 c15af7fb...e678. No repo push/spend/taps.
