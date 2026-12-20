#!/usr/bin/env python3
"""Build a GDevelop 5 project (game.json) from Cape Jones sliced pieces.
Schema cloned from official GDevelop-examples change-sprite-animation.json
(fetched 2026-12-20, kept in ../logs/example-schema.json). No quality
reduction: original PNGs copied byte-for-byte, smoothed=true, 1920x1080,
linear scale mode, lighting layer with ambient light kept ON.
"""
import json, shutil, uuid, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SLICED = ROOT.parents[2] / "sliced"          # ~/workspace/cape-jones-rig/sliced
PROJ = ROOT / "cape-jones-project"
ASSETS = PROJ / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

schema = json.loads((ROOT.parent / "logs/example-schema.json").read_text())
manifest = json.loads((SLICED / "MANIFEST.json").read_text())

# Extra cleaned pieces on disc not in manifest
extras = ["Leg_Front_CLEAN.png", "Leg_Back_CLEAN.png", "Leg_Back_GRAFTED.png"]
pieces = [(m["name"], m["file"], m["size"]) for m in manifest]
for f in extras:
    if (SLICED / f).exists():
        pieces.append((f[:-4], f, None))

resources, objects, instances = [], [], []
# Approximate assembly positions (x, y, zOrder) at 1920x1080, scale ~1.
# This is a scene/wiring test layout, NOT a final rig pose.
POS = {
    "Cape_Back_Main": (715, 180, 1), "Leg_Back": (880, 430, 2),
    "Leg_Front": (960, 430, 3), "Arm_Back": (800, 300, 4),
    "Pelvis": (845, 520, 5), "Torso_Chest": (802, 300, 6),
    "Belt_Overlay": (852, 560, 7), "Neck": (908, 260, 8),
    "Head_Front": (900, 110, 9), "Cape_Collar": (780, 240, 10),
    "Arm_Front": (1030, 300, 11), "Hand_1_Fist": (1080, 760, 12),
}
grid_i = 0
for name, fname, size in pieces:
    shutil.copy2(SLICED / fname, ASSETS / fname)  # byte-for-byte, no recompress
    resources.append({"alwaysLoaded": False, "file": f"assets/{fname}",
                      "kind": "image", "metadata": "", "name": fname,
                      "smoothed": True, "userAdded": True})
    objects.append({
        "name": name, "tags": "", "type": "Sprite", "updateIfNotVisible": False,
        "variables": [], "effects": [], "behaviors": [],
        "animations": [{"name": "Idle", "useMultipleDirections": False,
                        "directions": [{"looping": True, "timeBetweenFrames": 0.1,
                                        "sprites": [{"hasCustomCollisionMask": False,
                                                     "image": fname, "points": [],
                                                     "originPoint": {"name": "origine", "x": 0, "y": 0},
                                                     "centerPoint": {"automatic": True, "name": "centre", "x": 0, "y": 0},
                                                     "customCollisionMask": []}]}]}]})
    if name in POS:
        x, y, z = POS[name]
    else:  # remaining face/hand variants: labelled grid row at bottom
        x, y, z = 60 + (grid_i % 12) * 155, 900 - (grid_i // 12) * 0, 20 + grid_i
        grid_i += 1
    instances.append({"angle": 0, "customSize": False, "height": 0, "layer": "",
                      "locked": False, "name": name,
                      "persistentUuid": str(uuid.uuid4()), "width": 0,
                      "x": x, "y": y, "zOrder": z, "numberProperties": [],
                      "stringProperties": [], "initialVariables": []})

proj = json.loads(json.dumps(schema))  # deep copy
proj["firstLayout"] = "CapeJonesScene"
p = proj["properties"]
p.update({"name": "Cape Jones - GDevelop Wire Test 20261220",
          "packageName": "com.capejones.gdevelopwire",
          "windowWidth": 1920, "windowHeight": 1080,
          "scaleMode": "linear", "pixelsRounding": False,
          "adaptGameResolutionAtRuntime": True,
          "projectUuid": str(uuid.uuid4()), "version": "1.0.0"})
proj["resources"] = {"resources": resources, "resourceFolders": []}
lay = proj["layouts"][0]
lay.update({"name": "CapeJonesScene", "mangledName": "CapeJonesScene",
            "r": 24, "v": 28, "b": 48, "title": "Cape Jones"})
lay["objects"], lay["instances"], lay["events"], lay["variables"] = objects, instances, [], []
cam = {"defaultSize": True, "defaultViewport": True, "height": 0,
       "viewportBottom": 1, "viewportLeft": 0, "viewportRight": 1,
       "viewportTop": 0, "width": 0}
lay["layers"] = [
    {"ambientLightColorR": 255, "ambientLightColorG": 240, "ambientLightColorB": 220,
     "followBaseLayerCamera": False, "isLightingLayer": False, "name": "",
     "visibility": True, "cameras": [cam], "effects": []},
    {"ambientLightColorR": 120, "ambientLightColorG": 130, "ambientLightColorB": 160,
     "followBaseLayerCamera": True, "isLightingLayer": True, "name": "Lighting",
     "visibility": True, "cameras": [cam], "effects": []},
]
out = PROJ / "game.json"
out.write_text(json.dumps(proj, indent=2))
print(f"pieces={len(pieces)} resources={len(resources)} objects={len(objects)} instances={len(instances)}")
print(out, out.stat().st_size)
