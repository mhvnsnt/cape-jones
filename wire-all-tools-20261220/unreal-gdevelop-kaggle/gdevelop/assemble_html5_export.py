#!/usr/bin/env python3
"""Assemble HTML5 export from the OFFICIAL bundled GDJS runtime.

Why manual: GDevelop 5.6.289 CLI EXPORT_HTML5_EXTERNAL stalls on this
VM after editor load (logs/gdevelop-export3.log; SSL fetch to
resources.gdevelop.io fails through proxy, no output in 280s), while
LIST_EDITOR_FUNCTIONS and RUN_EDITOR_FUNCTIONS inspect succeed and
validate the project in the real editor (logs/gdevelop-inspect.log).
This script does what the exporter does for a no-events project:
copy GDJS Runtime files + assets, write data.js (gdjs.projectData),
fill Runtime/index.html template's GDJS_CODE_FILES placeholder.
No quality reduction: original PNGs, MSAA, 1920x1080, lighting layer.
Re-run the official exporter on a machine with working network/login
to replace this assembly; project game.json is the source of truth.
"""
import json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent
RUNTIME = ROOT / "squashfs-root/resources/GDJS/Runtime"
PROJ = ROOT / "cape-jones-project"
OUT = ROOT / "cape-jones-html5-export"
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

# Curated load order: libs -> gd core -> base classes -> subclasses ->
# pixi -> renderers -> extensions -> data last.
ORDER_HEAD = ["libs/jshashtable.js", "libs/rbush.js", "gd.js",
              "affinetransformation.js", "polygon.js", "logger.js",
              "timer.js", "timemanager.js", "variable.js",
              "variablescontainer.js", "force.js", "inputmanager.js",
              "runtimeobject.js", "CustomRuntimeObject.js",
              "CustomRuntimeObject2D.js", "spriteruntimeobject.js",
              "runtimebehavior.js", "layer.js", "RuntimeLayer.js",
              "runtimescene.js", "scenestack.js", "runtimegame.js"]
include_dirs = ["libs", "events-tools", "howler-sound-manager",
                "fontfaceobserver-font-manager", "object-capabilities",
                "pixi-renderers", "Extensions/Lighting", "Extensions/Effects"]
files = []
for p in sorted(RUNTIME.glob("*.js")):
    files.append(p.relative_to(RUNTIME).as_posix())
for d in include_dirs:
    for p in sorted((RUNTIME / d).rglob("*.js")):
        if "draco" in p.parts:
            continue
        files.append(p.relative_to(RUNTIME).as_posix())
files = [f for f in files if not f.endswith(".map")]
ordered = [f for f in ORDER_HEAD if f in files]
ordered += [f for f in files if f not in ordered and "pixi" not in f]
ordered += [f for f in files if f not in ordered]  # pixi + renderers last-ish
# pixi.js itself must precede pixi-renderers/*
if "pixi-renderers/pixi.js" in ordered:
    ordered.remove("pixi-renderers/pixi.js")
    idx = next(i for i, f in enumerate(ordered) if f.startswith("pixi-renderers/"))
    ordered.insert(idx, "pixi-renderers/pixi.js")

for rel in ordered:
    dest = OUT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(RUNTIME / rel, dest)
shutil.copytree(PROJ / "assets", OUT / "assets")

game = json.loads((PROJ / "game.json").read_text())
(OUT / "data.js").write_text(
    "gdjs.projectData = " + json.dumps(game) + ";\n")
scripts = "\n".join(f'<script src="{f}"></script>' for f in ordered)
scripts += '\n<script src="data.js"></script>'
html = (RUNTIME / "index.html").read_text()
html = html.replace("<!-- GDJS_CODE_FILES -->", scripts)
html = html.replace("/* GDJS_CUSTOM_STYLE */", "")
html = html.replace("<!-- GDJS_CUSTOM_HTML -->", "")
(OUT / "index.html").write_text(html)
(OUT / "manifest.webmanifest").write_text(json.dumps(
    {"name": "Cape Jones", "short_name": "CapeJones",
     "start_url": "index.html", "display": "fullscreen",
     "background_color": "#181c30", "theme_color": "#000000"}))
total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
print(f"export files={len(ordered)+3} runtime_js={len(ordered)} bytes={total}")
print(OUT)
