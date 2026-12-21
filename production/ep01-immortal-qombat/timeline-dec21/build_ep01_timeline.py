"""Build an openable Blender VSE timeline for Cape Jones EP01 (V18 base).

Owner correction Dec 21 2026: the both-3D temple-arena fight with health
bars IS Episode 1. The 2D-rig Cape vs Pantera cut is NOT episode material
and is deliberately not in this timeline.

Picture: V18 full cut, split at scene cuts detected with ffmpeg
(scene threshold 0.35) and eye-checked against contact frames:
  0.00-17.04   house exterior, night, pink window (cold open)
  17.04-19.04  mask close-up
  19.04-81.04  purple room: dancers + Jones, then Jones seated/standing
  81.04-130.04 3D temple arena fight, CAPE/PANTERA health bars, knockdown
  130.04-134.88 IMMORTAL QOMBAT title card
Audio: echo vocal master placed at episode 27.0s (vocal t=0 = title-card
fade per landed README; dry until episode 2:02, echo to end).
V18's baked audio is kept on a muted strip for reference so the echo
master never stacks on top of baked vocal.
Markers: 27.0s vocal in, 81.04s fight in, 122.0s echo in, 130.04s title.
"""
import bpy, os

FPS = 24
PICTURE = os.path.expanduser(
    "~/workspace/cape-ep1-v18-show-dec21/EP01-PARTIAL-scenes-V18-full.mp4")
ECHO = os.path.expanduser(
    "~/workspace/cape-ep1-vocal-echo-dec21/"
    "EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.mp3")
OUT = os.path.expanduser(
    "~/workspace/proactivity/cape-jones-ep01-timeline/EP01-V18-timeline.blend")

CUTS = [
    (0.00, 17.04, "01 cold open house exterior"),
    (17.04, 19.04, "02 mask close-up"),
    (19.04, 81.04, "03 purple room dancers and Jones"),
    (81.04, 130.04, "04 EPISODE FIGHT both 3D temple arena health bars"),
    (130.04, 134.88, "05 IMMORTAL QOMBAT title card"),
]
MARKERS = [(27.0, "VOCAL IN title-card fade"), (81.04, "FIGHT IN both 3D"),
           (122.0, "ECHO IN 2m02s"), (130.04, "TITLE CARD")]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.frame_start = 1
scene.frame_end = int(round(134.88 * FPS))
if not scene.sequence_editor:
    scene.sequence_editor_create()
seq = scene.sequence_editor.sequences

for start, end, name in CUTS:
    # frame_start is the untrimmed strip start; final start = frame_start
    # + frame_offset_start, so frame_start=1 puts each cut at its episode time.
    strip = seq.new_movie(name=name, filepath=PICTURE, channel=2, frame_start=1)
    strip.frame_offset_start = int(round(start * FPS))
    strip.frame_final_duration = int(round((end - start) * FPS))

baked = seq.new_sound(name="V18 baked audio REFERENCE muted do not stack",
                      filepath=PICTURE, channel=3, frame_start=1)
baked.mute = True

echo = seq.new_sound(name="EP01 echo vocal dry to 2m02 echo to end",
                     filepath=ECHO, channel=4,
                     frame_start=int(round(27.0 * FPS)) + 1)

for t, name in MARKERS:
    scene.timeline_markers.new(name, frame=int(round(t * FPS)) + 1)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
for s in seq:
    print("STRIP", s.name, s.channel, s.frame_final_start, s.frame_final_end)
