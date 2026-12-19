"""Wave-2 grade wiring gate: light.js values == wave-1 sources, and the
grade is actually wired through look/jones/neon/follow/sun. Run from
repo root: python3 spawn/quality/wave2_grade_gate.py"""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]
def read(p): return (R/p).read_text()
fail = []
light = read("spawn/game/light.js")
for token in ["[1.00, 0.87, 0.66]","[0.80, 0.68, 1.00]","exposure: 0.94",
              "[1.00, 0.62, 0.28]","[0.65, 0.75, 1.00]","[0.55, 0.25, 1.00]",
              "[950, 260]","[300, 1400]","cjGrade","cjRimStrength"]:
    if token not in light: fail.append(f"light.js missing {token}")
look = read("spawn/game/look.js")
for token in ["from './light'","${gradeWGSL}","cjGrade(colorIn, nightInk.w)"]:
    if token not in look: fail.append(f"look.js missing {token}")
if "mix(airFar, airWarm" in look: fail.append("look.js still hazes with daylight air")
jones = read("spawn/game/jones.js")
for token in ["cjKeyStrength(lot)","cjRimStrength(lot)","cjRimPurple","tonemap(color+rimCol*rimAmt)"]:
    if token not in jones: fail.append(f"jones.js missing {token}")
if "tonemap(neon(c.thing))" not in read("spawn/game/neon.js"):
    fail.append("neon.js not graded/tonemapped")
if "nightInk.set([...rgb[colors[1]],lotMix])" not in read("spawn/game/follow.js"):
    fail.append("follow.js does not write lotMix into nightInk.w")
if "294" not in read("spawn/game/sun.yml"): fail.append("sun.yml not purple night wash")
print("GATE FAIL: " + "; ".join(fail) if fail else "GATE PASS: wave-1 grade wired lounge->lot")
sys.exit(1 if fail else 0)
