# Cape Jones scene: BROTHERMAN introduces AfroBeatz v3 (Dec 20, 2026)

NO CROP WINDOW remake per owner Dec 20 00:47-00:48 CST. AfroBeatz v4 rig
is clean (owner). BROTHERMAN v14 crop window removed. Never crop a rig or
anything unless owner says so: banned from the start, in AGENTS.md, repo
docs, workflows and gates.

What was wrong in v2: BROTHERMAN rendered into a 768x960 box (his rig
canvas is 960x1200, character bbox y54..1176), so hands and boots were
cut straight at the box edge; AfroBeatz rendered into a fixed 1240x1660
box that clipped extended arms. Clean-alpha characters never get an
invisible limit, square crop window, or clip rect in rig or render.

Fix: both characters render on oversized full-canvas alpha (BROTHERMAN
2400x1600, AfroBeatz 3400x2800) and composite onto the scene with the
scene frame as the only bounds. Gate (gate-nocrop.json): every distinct
character layer border alpha = 0, asserted in build_scene.py before any
frame is written; a nonzero border fails the build, never shown.
BROTHERMAN scaled 0.55 so his full body, boots included, fits the frame
with feet planted; AfroBeatz scale and placement unchanged from v2.

Beats, voices, subtitles unchanged from v2: title card Cape Jones name
only, no em dash, exact subtitles, BROTHERMAN locked approved funny
voice exact lines, AfroBeatz owner vocal deep official candidate mix v4
snippet (not AI), katana chain ON whole scene.
Supersedes afrobeatz-intro v2 crop-window scene.
Status NOT APPROVED pending owner verdict.
