#!/usr/bin/env python3
"""Slice Flow/Gemini v2 sheets (downloaded Dec21 16:40-16:53 CST), eye-gate FAIL.
Reference only, never rig base. Reuses figure_alpha/canonical from slice_actual.py."""
import os, glob, json, hashlib, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT = os.path.expanduser('~/workspace/cape-flow-roxie-sable-dec21')
src = open(os.path.join(ROOT, 'slice_actual.py')).read()
exec(src[src.index('def figure_alpha'):src.index('allres={}')])

dl = sorted(glob.glob(os.path.expanduser(
    '~/workspace/browser_downloads/node-session-595eef56-bb85-46fb-9d19-c3b733cce8a8/*')))
meta = [
 ('roxie','v2a-10fig',5,2,'cartoon-ish, eyes visible, halter+shorts'),
 ('sable','v2a-15fig',5,3,'small figures, shorts+garter, floor grid'),
 ('sable','v2b-10fig',5,2,'larger, shorts+garter, floor grid'),
 ('roxie','v2b-15fig-panels',5,3,'panel borders, small, eyes visible'),
 ('roxie','v2c-15fig-chibi',5,3,'chibi proportions, big visible eyes, wrong outfit'),
]
os.makedirs(f'{ROOT}/sheets-v2', exist_ok=True)
allres, sheets = {}, []
for f, (char, kind, cols, rows, note) in zip(dl, meta):
    ext = 'webp' if open(f,'rb').read(4) == b'RIFF' else 'jpg'
    name = f'{char}-{kind}.{ext}'; dst = f'{ROOT}/sheets-v2/{name}'
    shutil.copyfile(f, dst)
    sheets.append({'file':name,'char':char,'kind':kind,'cols':cols,'rows':rows,
      'figures':cols*rows,'bytes':os.path.getsize(dst),
      'sha256':hashlib.sha256(open(dst,'rb').read()).hexdigest(),
      'eye_note':note,'source_download':os.path.basename(f)})
    im = Image.open(dst).convert('RGB'); W,H = im.size
    outdir = f'{ROOT}/cells-v2/{char}'; os.makedirs(outdir, exist_ok=True); res = []
    for r in range(rows):
        for c in range(cols):
            cell = im.crop((round(c*W/cols)+3, round(r*H/rows)+3,
                            round((c+1)*W/cols)-3, round((r+1)*H/rows)-3))
            fig,_ = figure_alpha(cell)
            if (np.array(fig)[...,3] > 16).sum() < 50:
                rgb = np.array(cell.convert('RGB')).astype(np.int16)
                d = 255 - rgb.min(axis=2)
                alpha = np.clip((d.astype(np.int32)-18)*255//40, 0, 255).astype(np.uint8)
                fig = Image.fromarray(np.dstack([np.array(cell.convert('RGB')), alpha]), 'RGBA')
            canon, gate = canonical(fig)
            cname = f'{kind}-r{r+1}c{c+1}.png'; canon.save(f'{outdir}/{cname}')
            res.append({'cell':cname,'row':r,'col':c,'gate':gate,
              'sha256':hashlib.sha256(open(f'{outdir}/{cname}','rb').read()).hexdigest()})
    allres[f'{char}-{kind}'] = res
    print(name, cols*rows, 'alpha_pass', sum(x['gate']['alpha_pass'] for x in res),
          'src_h', min(x['gate']['source_figure_h'] for x in res),
          max(x['gate']['source_figure_h'] for x in res), flush=True)

gate = {'date':'2026-12-21 17:04 CST','status':'NOT APPROVED pending owner verdict',
 'canonical_40_gate':'FAIL','eye_gate':'FAIL','sheets':sheets,
 'fail_reasons':[
  'Roxie all 3 v2 sheets: eyes visible in every front figure; approved bangs completely cover eyes, eyes never shown',
  'Roxie outfit wrong: tiger halter/crop top + shorts/skirt, no side-tie bikini bottom, gold pendant missing/inconsistent; approved orange tiger two-piece with side ties + gold pendant + pink platform heels',
  'Roxie proportions/style drift: v2c chibi big-head proportions; others semi-real cartoon, not approved retro TV-cartoon likeness/proportions',
  'Sable both v2 sheets: snow-leopard top + longer shorts with garter straps, short bob hair, lighter skin; approved long brown waves, exact thin black straps, silver rings, crossed midriff straps, boy-short bottom with ring details, pink platform heels',
  'Angles: yaw side-to-side front hemisphere only in 15-fig sheets (no 3q-back/back as spec 5-figure pitch rows front/3q/side/3q-back/back); pitch mild high/level/low, not +60/+30/0/-30/-60; 10-fig sheets are 2 rows not spec rows',
  'Baked panel borders (roxie v2b) and floor grid lines (sable) in sheets',
  'Resolution 1344x756 originals (not 2K), source figures small, multi-x upscale to canonical 1400, not FLA source resolution'],
 'sliced_reference_cells':{k:len(v) for k,v in allres.items()},
 'fla_extraction':'BLOCKED by eye gate fail - no FLA pieces from v2 sheets; wrong likeness/outfit must not enter rig',
 'default_40_state':'Roxie/Sable default outfit still 1/40 approved each; Velvet only dancer default 40/40; catsuit swap-only unchanged',
 'browser_owed':'Parent/main browser route: regenerate with approved front + Velvet chart actually attached as references (v2 likeness drifted as if text-only), one 5-figure pitch row per generation front/3q-front/side/3q-back/back, 5 rows/char +60/+30/0/-30/-60, exact identity locks in flow-prompts-v2.json, no text/panels/floor, 2K download, eye-check first row before batching. Gemini latest image model route owner-named Dec21 16:47 CST - same references/locks, plain request, record exact block message if blocked, no rewording around a block.',
 'cells':allres}
json.dump(gate, open(f'{ROOT}/gate-flow-v2.json','w'), indent=1)

W = 1100; parts = []
for label,p in [('APPROVED Roxie front','~/workspace/cape-default-attire-fix-dec20/roxie/cells/pitch+0_front.png'),
                ('APPROVED Sable front','~/workspace/cape-default-attire-fix-dec20/sable/cells/pitch+0_front.png')]:
    im = Image.open(os.path.expanduser(p)).convert('RGBA'); im.thumbnail((360,520))
    bg = Image.new('RGBA',(W//2,560),(245,245,245,255))
    bg.alpha_composite(im,((W//2-im.width)//2,560-im.height)); parts.append(bg.convert('RGB'))
top = Image.new('RGB',(W,560),'white'); top.paste(parts[0],(0,0)); top.paste(parts[1],(W//2,0))
rows = [('APPROVED FRONTS (Roxie bangs cover eyes/side ties/pendant; Sable long waves/crossed straps/rings) vs v2 - EYE GATE FAIL, NOT APPROVED', top)]
for s in sheets:
    im = Image.open(f"{ROOT}/sheets-v2/{s['file']}").convert('RGB'); im.thumbnail((W,700))
    rows.append((f"{s['file']} - {s['eye_note']}", im))
H = sum(im.height+30 for _,im in rows)
proof = Image.new('RGB',(W,H),'white'); d = ImageDraw.Draw(proof); y = 0
for label,im in rows:
    d.text((8,y+8),label,fill='black'); y += 30
    proof.paste(im,((W-im.width)//2,y)); y += im.height
proof.save(f'{ROOT}/proof/flow-v2-eye-gate-fail-proof.jpg', quality=88)
print('proof', proof.size)
