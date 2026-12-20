#!/usr/bin/env python3
"""Generate cape-jones-blender-gpu.ipynb (ready to upload to Kaggle)."""
import json, pathlib
here = pathlib.Path(__file__).resolve().parent
render_py = (here / "cape_jones_gpu_render.py").read_text()

def md(s): return {"cell_type": "markdown", "metadata": {}, "source": s.splitlines(True)}
def code(s): return {"cell_type": "code", "execution_count": None,
                     "metadata": {}, "outputs": [], "source": s.splitlines(True)}

cells = [
md("""# Cape Jones - Blender GPU Render (full quality, no lowered settings)
Mars 2026-12-20 quality rule: optimized highest-quality route only.
**BEFORE RUNNING - quota check first:** Kaggle editor right panel /
kaggle.com/notebooks header shows GPU quota used/remaining this week
(free tier ~30 GPU-hours/week, T4 x2, 12h session cap). Never quote an
old figure - read the live number. If quota is exhausted, STOP and
report; do not switch to a lowered-quality CPU render.
Settings required: **Accelerator = GPU T4 x2**, **Internet = On**.
Account: Mars FMMG (fmmg.mars@gmail.com). If that login is rejected,
stop and report - do not try another account. Free only, no paid run.
Optional: attach a Kaggle Dataset containing the sliced Cape Jones PNGs
(folder `cape-jones-sliced/`); without it a material/lighting test
scene renders instead (labelled as such in output).
"""),
code("""# Cell 1 - GPU + quota sanity (quota itself is read in the editor UI)
import subprocess, os
print(subprocess.run(['nvidia-smi'], capture_output=True, text=True).stdout)
assert os.system('nvidia-smi -L | grep -i tesla') == 0, 'No Tesla GPU: set Accelerator=GPU T4 x2, check quota, stop if exhausted'
print('GPU OK - confirm remaining weekly quota in editor UI before long renders')
"""),
code("""# Cell 2 - Install Blender 5.2.3 LTS (pinned; mirrors verified 2026-12-20)
import os, subprocess
URLS = [
 'https://mirrors.ocf.berkeley.edu/blender/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz',
 'https://mirror.clarkson.edu/blender/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz',
 'https://ftp.nluug.nl/pub/graphics/blender/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz',
 'https://download.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz']
if not os.path.exists('/kaggle/working/blender-5.2.3-linux-x64/blender'):
    for u in URLS:
        print('trying', u)
        if subprocess.run(['wget','-q','-O','/kaggle/working/blender.tar.xz',u]).returncode == 0 \\
           and os.path.getsize('/kaggle/working/blender.tar.xz') > 100_000_000:
            break
    subprocess.run(['tar','-xf','/kaggle/working/blender.tar.xz','-C','/kaggle/working'], check=True)
print(subprocess.run(['/kaggle/working/blender-5.2.3-linux-x64/blender','--version'],
                     capture_output=True, text=True).stdout)
"""),
code("# Cell 3 - Write the full-quality render script (self-contained)\n"
     "open('/kaggle/working/cape_jones_gpu_render.py','w').write(" + repr(render_py) + ")\n"
     "print('script written', len(open('/kaggle/working/cape_jones_gpu_render.py').read()), 'bytes')\n"),
code("""# Cell 4 - Render FULL QUALITY (Cycles 512 samples, OIDN, AgX, 1920x1080,
# 16-bit PNG, dual-light + volumetric atmosphere). Do not lower these.
import subprocess, glob, os
assets = '/kaggle/input/cape-jones-sliced'
if not os.path.isdir(assets):
    hits = glob.glob('/kaggle/input/**/Cape_Back_Main.png', recursive=True)
    assets = os.path.dirname(hits[0]) if hits else assets
print('assets dir:', assets, os.path.isdir(assets))
r = subprocess.run(['/kaggle/working/blender-5.2.3-linux-x64/blender','-b',
    '--factory-startup','--python','/kaggle/working/cape_jones_gpu_render.py','--',
    '--assets', assets, '--out', '/kaggle/working/output',
    '--engine','CYCLES','--frames','1'], capture_output=True, text=True)
print(r.stdout[-4000:]); print(r.stderr[-2000:])
assert 'RENDER DONE' in r.stdout, 'Render failed - read log above, do not lower quality to force it'
"""),
code("""# Cell 5 - Verify + show output (evidence gate: frames in hand)
import glob, os
for f in sorted(glob.glob('/kaggle/working/output/*')):
    print(f, os.path.getsize(f))
from IPython.display import Image, display
pngs = sorted(glob.glob('/kaggle/working/output/*.png'))
assert pngs, 'No PNG output'
display(Image(pngs[0]))
print('Download PNG + .blend from the Output panel. Then STOP the session')
print('(Active Events -> stop) so idle time does not burn weekly quota.')
"""),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3",
      "language": "python", "name": "python3"},
      "language_info": {"name": "python", "version": "3.12"}},
      "nbformat": 4, "nbformat_minor": 5}
out = here / "cape-jones-blender-gpu.ipynb"
out.write_text(json.dumps(nb, indent=1))
print(out, out.stat().st_size, "cells", len(cells))
