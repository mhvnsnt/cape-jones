#!/usr/bin/env python3
"""Build a real OpenToonz/Tahoma2D .tnz scene programmatically.

Skeleton (properties block) cloned from the official opentoonz_sample
cleanup.tnz (OpenToonz 1.2.0, tnz version 71.0); levelSet / xsheet columns /
pegbars / fxnodes generated here. Units: camera 1100x1500 px at
100 px/inch => cameraSize 11 x 15, level dpi 100 => PNG px map 1:1.
Pegbar x/y in inches from canvas centre, y up. rot in degrees.
"""
import json, os, re, sys
from PIL import Image

V = "/var/tmp/tahoma-wire-20261220"
SLICED = os.path.expanduser("~/workspace/cape-jones-rig/sliced")
CW, CH, PPI = 1100, 1500, 100.0
FRAMES = 36

def props_block():
    lines = open(f"{V}/scene/sample-cleanup.tnz").read().splitlines(True)
    # lines 5..342 (1-based) = <properties> .. </properties>
    block = "".join(lines[4:342])
    # first camera -> ours; drop second camera
    block = re.sub(r"<camera>\s*<cameraSize>.*?</camera>\s*</cameras>",
                   "</cameras>", block, flags=re.S, count=0)
    # simpler: rebuild cameras section
    block = re.sub(r"<cameras>.*?</cameras>",
        "<cameras>\n      <camera>\n        <cameraSize>\n          11 15 \n"
        "        </cameraSize>\n        <cameraRes>\n          1100 1500 \n"
        "        </cameraRes>\n        <cameraXPrevalence>\n          1 \n"
        "        </cameraXPrevalence>\n        <interestRect>\n          0 0 -1 -1 \n"
        "        </interestRect>\n        </camera>\n      </cameras>",
        block, flags=re.S)
    block = block.replace('"+outputs\\\\.rgb"', '"+outputs\\\\cape-jones-dance.png"')
    block = block.replace('"+outputs\\\\.tif"', '"+outputs\\\\cape-jones-dance.png"')
    block = re.sub(r"(<bgColor>\s*)255 255 255 0", r"\g<1>40 44 64 255", block)
    return block

def param(tag, default, keys=None):
    s = f"        <{tag}>\n          <default>\n            {default} \n          </default>\n"
    if keys:
        s += "          <keyframes>\n"
        for i, (f, v) in enumerate(keys):
            if i == 0:
                s += f"            <L>\n              {f} {v} \n            </L>\n"
            else:
                s += (f"            <L>\n              <prev>\n                {v} \n"
                      f"              </prev>\n              {f} {v} \n            </L>\n")
        s += "          </keyframes>\n"
    return s + f"          </{tag}>\n"

def pegbar(pid, parent, x=0.0, y=0.0, rot=None, sc=1.0, center=(0,0,0,0),
           xkeys=None, ykeys=None, rotkeys=None, camera=False, active=False):
    a = ' activeboth="yes"' if active else ''
    s = f'      <pegbar{a} id="{pid}">\n'
    s += f'        <parent handle="B" id="{parent}" parentHandle="B">\n          </parent>\n'
    s += "        <isOpened>\n          0 \n        </isOpened>\n"
    s += f"        <center>\n          {center[0]} {center[1]} {center[2]} {center[3]} \n        </center>\n"
    s += "        <status>\n          0 \n        </status>\n"
    if xkeys or x: s += param("x", 0, xkeys or [(0, x)])
    if ykeys or y: s += param("y", 0, ykeys or [(0, y)])
    if rotkeys or rot: s += param("rot", 0, rotkeys or [(0, rot)])
    s += param("sx", 1); s += param("sy", 1); s += param("sc", sc if sc != 1 else 1,
                                                        [(0, sc)] if sc != 1 else None)
    s += "        <nodePos>\n          24500 25500 \n        </nodePos>\n"
    if camera:
        s += ("        <camera>\n          <cameraSize>\n            11 15 \n"
              "          </cameraSize>\n          <cameraRes>\n            1100 1500 \n"
              "          </cameraRes>\n          <cameraXPrevalence>\n            1 \n"
              "          </cameraXPrevalence>\n          <interestRect>\n            0 0 -1 -1 \n"
              "          </interestRect>\n          </camera>\n")
    return s + "        </pegbar>\n"

# column spec: dict(name, level file(s), cx, top, scale, cells=[(start,len,levelname)],
#                   rot/rotkeys, xoff/yoff keys in px, center_px=(dx,dy) pivot offset from img centre, parent)
def build(cols, out, frames=FRAMES, table_ykeys=None, table_sc=1.0):
    levels = {}  # name -> (id, file)
    for c in cols:
        for ln, lf in c["levels"].items():
            if ln not in levels:
                levels[ln] = (len(levels) + 1, lf)
    nid = len(levels) + 1
    col_ids, fx_ids = [], []
    for _ in cols:
        col_ids.append(nid); fx_ids.append(nid + 1); nid += 2
    xsh_fx, out_fx = nid, nid + 1

    s = f'<tnz framecount="{frames}" version="71.0">\n  <generator>\n    "Tahoma2D 1.6.3 scene built programmatically 2026-12-20 (skeleton: opentoonz_sample cleanup.tnz)"\n  </generator>\n'
    s += props_block()
    s += "  <levelSet>\n    <levels>\n"
    for ln, (lid, lf) in levels.items():
        path = os.path.join(SLICED, lf)
        s += (f"      <level id='{lid}'>\n        {ln} \n"
              f'        <info dpix="100.000000" dpiy="100.000000"/>\n'
              f'        <path>\n          "{path}"\n        </path>\n        \n      </level>\n')
    s += '    </levels>\n    <folder name="Cast" type="default">\n      <levels>\n'
    s += "".join(f"        <level id='{lid}'/>\n" for lid, _ in levels.values())
    s += '      </levels>\n      </folder>\n    <folder name="Audio">\n      </folder>\n    </levelSet>\n'

    s += "  <xsheet>\n    <columns>\n"
    for c, cid, fid in zip(cols, col_ids, fx_ids):
        s += f"      <levelColumn id='{cid}'>\n        \n        <status>\n          0 \n        </status>\n        <cells>\n"
        for (start, length, ln) in c["cells"]:
            lid = levels[ln][0]
            s += f'          <cell>\n            {start} {length} <level id=\'{lid}\'/>"-"0 \n          </cell>\n'
        s += ("          </cells>\n        <fx>\n"
              f"          <Toonz_columnFx id='{fid}'>\n            \n            <params>\n              </params>\n"
              "            <ports>\n              </ports>\n            <numberId>\n              0 \n            </numberId>\n"
              "            <name>\n              LevelColumn \n            </name>\n            <fxId>\n              \"\" \n            </fxId>\n"
              "            <opened>\n              0 \n            </opened>\n            \n          </Toonz_columnFx>\n          \n        </fx>\n        \n      </levelColumn>\n")
    s += "      \n    </columns>\n    <pegbars>\n"
    s += pegbar("Camera1", "None", camera=True, active=True)
    s += pegbar("Table", "None", ykeys=table_ykeys, sc=table_sc)
    for i, c in enumerate(cols, 1):
        lf = next(iter(c["levels"].values()))
        w, h = Image.open(os.path.join(SLICED, lf)).size
        sc = c.get("scale", 0.95)
        cx, cy = c["cx"], c["top"] + h * sc / 2
        x = (cx - CW / 2) / PPI
        y = (CH / 2 - cy) / PPI
        xk = [(f, x + dx / PPI) for f, dx in c["xkeys_px"]] if c.get("xkeys_px") else None
        yk = [(f, y + dy / PPI) for f, dy in c["ykeys_px"]] if c.get("ykeys_px") else None
        cen = c.get("center_px", (0, 0))
        center = (cen[0] / PPI, -cen[1] / PPI, 0, 0)
        s += pegbar(f"Col{i}", c.get("parent", "Table"), x=x, y=y,
                    rot=c.get("rot"), rotkeys=c.get("rotkeys"), sc=sc,
                    center=center, xkeys=xk, ykeys=yk)
    s += "      <grid_dimension>\n        1 \n      </grid_dimension>\n      </pegbars>\n"
    s += "    <fxnodes>\n      <terminal>\n"
    for fid in fx_ids:
        s += f"        <fxnode>\n          <Toonz_columnFx id='{fid}'/>\n        </fxnode>\n"
    s += ("        </terminal>\n      <xsheet>\n"
          f"        <Toonz_xsheetFx id='{xsh_fx}'>\n          \n          <params>\n            </params>\n"
          "          <ports>\n            </ports>\n          <numberId>\n            0 \n          </numberId>\n"
          "          <name>\n            Xsheet \n          </name>\n          <fxId>\n            \"\" \n          </fxId>\n"
          "          <opened>\n            0 \n          </opened>\n          \n        </Toonz_xsheetFx>\n        \n      </xsheet>\n"
          "      <output>\n"
          f"        <Toonz_outputFx id='{out_fx}'>\n          \n          <params>\n            </params>\n"
          f"          <ports>\n            <source>\n              <Toonz_xsheetFx id='{xsh_fx}'/>\n            </source>\n            </ports>\n"
          "          <numberId>\n            0 \n          </numberId>\n          <name>\n            Output \n          </name>\n"
          "          <fxId>\n            \"\" \n          </fxId>\n          <opened>\n            0 \n          </opened>\n          \n"
          "        </Toonz_outputFx>\n        \n      </output>\n      <grid_dimension>\n        1 \n      </grid_dimension>\n"
          "      </fxnodes>\n    </xsheet>\n  <history>\n  </history>\n  </tnz>\n")
    open(out, "w").write(s)
    print(out, len(s), "bytes,", len(cols), "columns,", len(levels), "levels")
    return out

def col(name, lf, cx, top, scale=0.95, **kw):
    d = dict(name=name, levels={name: lf}, cx=cx, top=top, scale=scale,
             cells=[(0, FRAMES, name)])
    d.update(kw); return d

if __name__ == "__main__" and sys.argv[1] == "probe":
    # 1 torso centred + 1 arm rotated +90: verify centering/dpi/rot sign
    cols = [col("Torso_Chest", "Torso_Chest.png", 550, 400),
            col("Arm_Front", "Arm_Front.png", 300, 380, rot=90)]
    build(cols, f"{V}/scene/probe.tnz", frames=2)

def dance():
    F = FRAMES
    cols = [
        col("Cape_Back_Main", "Cape_Back_Main.png", 550, 410),
        col("Leg_Front", "Leg_Front.png", 460, 705,
            rotkeys=[(0,-8),(12,8),(24,-8),(35,-8)], center_px=(35,-248)),
        col("Leg_Back_GRAFTED", "Leg_Back_GRAFTED.png", 640, 705,
            rotkeys=[(0,8),(12,-8),(24,8),(35,8)], center_px=(-35,-248)),
        col("Arm_Front_L", "Arm_Front.png", 300, 380,
            rotkeys=[(0,70),(9,112),(18,70),(27,112),(35,70)], center_px=(130,-178)),
        col("Arm_Back_R", "Arm_Back.png", 800, 380,
            rotkeys=[(0,-112),(9,-70),(18,-112),(27,-70),(35,-112)], center_px=(-130,-178)),
        col("Pelvis", "Pelvis.png", 550, 680),
        col("Cape_Collar", "Cape_Collar.png", 550, 370),
        col("Torso_Chest", "Torso_Chest.png", 550, 400),
        col("Belt_Overlay", "Belt_Overlay.png", 550, 670),
        col("Neck", "Neck.png", 550, 360, scale=1.05),
        col("Head_Front", "Head_Front.png", 550, 250,
            rotkeys=[(0,-5),(9,5),(18,-5),(27,5),(35,-5)], center_px=(0,40),
            ykeys_px=[(0,0),(6,10),(12,0),(18,10),(24,0),(30,10),(35,0)]),
        dict(name="Mouth", levels={"Mouth_Smile":"Mouth_Smile.png","Mouth_Open":"Mouth_Open.png"},
             cx=550, top=298, scale=0.95,
             cells=[(0,12,"Mouth_Smile"),(12,12,"Mouth_Open"),(24,12,"Mouth_Smile")],
             ykeys_px=[(0,0),(6,10),(12,0),(18,10),(24,0),(30,10),(35,0)]),
    ]
    bob = [(0,0.35),(6,0.49),(12,0.35),(18,0.49),(24,0.35),(30,0.49),(35,0.35)]
    build(cols, f"{V}/scene/cape-jones-dance-v2-20261220.tnz", frames=F, table_ykeys=bob, table_sc=0.9)
    json.dump({"scene":"cape-jones-dance-20261220.tnz","frames":F,"fps":24,
               "columns":[c["name"] for c in cols],
               "peg_hierarchy":"Camera1 / Table(root,bob) -> Col1..Col12 (arm/leg/head pivots via center)",
               "mouth_substitution":"Mouth_Smile f0-11, Mouth_Open f12-23, Mouth_Smile f24-35"},
              open(f"{V}/scene/cape-jones-dance-20261220.json","w"), indent=1)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "dance":
    dance()
