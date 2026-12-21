# Layout pack template (blank)
Machine form: `layout-pack-template.json` beside this file. One pack per
scene. Fields: scene id `CJ-EP##-SC###`, board panel + script beat, BG
card (stock id, angle, time), scale (frame 1280x720 @24fps, character
height fraction + ground contacts MEASURED at layout), camera (shot/move),
library calls (stock ids + view + swap comps), timing lock (scene in/out,
vocal offset, markers), comp gate values, proof render name, verdict.
Rule: layout locks BEFORE departments split. A pack with an unmeasured
scale or an uncalled library gap is not locked.
