#!/usr/bin/env python3
"""Roxie spherical 40 cells, spy-catsuit variant (approved outfit swap Dec20 16:55).
Generated sheets identity-locked from approved golden front; cold-open two-piece
generation was safety-blocked twice, so ALL 40 cells wear full-coverage orange tiger
spy catsuit + gold pendant + pink platform heels. NOT APPROVED pending owner verdict.
Cut = silhouette connected components (no square crop), clean alpha border0,
canonical height 1400 similarity-only scale, left yaws baked vertical-axis mirrors,
GP color overlays skeleton/full-linework/combined per cell (build.py patterns)."""
import os, json, hashlib, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from skimage.morphology import skeletonize
from rtmlib import Wholebody

ROOT = os.environ.get('ROXIE_ROOT') or os.path.expanduser('~/workspace/cape-roxie-sable-complete-dec20/roxie')
WS = '/home/hatch/workspace/cape-roxie-sable-complete-dec20/roxie'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; H = 1400
YAW = ['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
PITCH = [('+60-top-down',60),('+30-high',30),('0-level',0),('-30-low',-30),('-60-bottom-up',-60)]
NAMES = ["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R","wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R","foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES = [("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),("nose","shoulder_L"),("nose","shoulder_R"),("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R")]
PAL = {'outline':(0,200,255),'inner':(255,46,166),'shadow':(51,85,255),'highlight':(255,140,0),'medial':(0,200,90),'bone':(255,60,60),'joint':(255,220,0),'face':(120,255,60)}
det = Wholebody(to_openpose=False, mode=os.environ.get("RTM_MODE","lightweight"), backend="onnxruntime", device="cpu")

SHEETS = [
 ('sheets/media-generation-animation-production-character-0-bde65a8f-16ab-44c3-b070-1e1534589110.webp', [60,30,0]),
 ('sheets/media-generation-animation-production-character-0-337a0ed1-f165-4462-9c3d-42353f8c23c1.webp', [-30,-60]),
]

def cut_sheet(path, pitches):
    """Return {(pitch,yaw5): RGBA cut} via silhouette components, row/col by centroid."""
    im = Image.open(os.path.join(WS, path)).convert('RGB')
    a = np.asarray(im).astype(int)
    fg = ~(a.min(2) > 232)
    lab, k = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab, range(1, k+1))
    order = np.argsort(sizes)[::-1]
    n = len(pitches) * 5
    comps = []
    for idx in order[:n]:
        mask = lab == (idx + 1)
        ys, xs = np.where(mask)
        comps.append({'mask': mask, 'cx': xs.mean(), 'cy': ys.mean(),
                      'bbox': (xs.min(), ys.min(), xs.max(), ys.max()), 'size': int(sizes[idx])})
    assert len(comps) == n and min(c['size'] for c in comps) > 20000, [c['size'] for c in comps]
    # rows by cy clusters (sorted, chunked), cols by cx within row
    comps.sort(key=lambda c: c['cy'])
    out = {}
    for r, pitch in enumerate(pitches):
        row = sorted(comps[r*5:(r+1)*5], key=lambda c: c['cx'])
        for ci, c in enumerate(row):
            x0, y0, x1, y1 = c['bbox']
            mask = ndimage.binary_fill_holes(c['mask'][y0:y1+1, x0:x1+1])
            mask = ndimage.binary_erosion(mask, iterations=1)
            rgb = np.asarray(im)[y0:y1+1, x0:x1+1]
            rgba = np.dstack([rgb, np.where(mask, 255, 0).astype(np.uint8)])
            out[(pitch, YAW[ci])] = Image.fromarray(rgba, 'RGBA')
    return out

def normalize(im):
    a = np.array(im); a[...,3] = np.where(a[...,3] > 40, 255, 0); im = Image.fromarray(a, 'RGBA')
    im = im.crop(im.split()[3].getbbox()); s = H / im.height
    im = im.resize((round(im.width*s), H), Image.LANCZOS)  # similarity only
    out = Image.new('RGBA', (im.width+16, H+16), (0,0,0,0)); out.alpha_composite(im, (8,8)); return out

def measure(im):
    a = np.array(im); alpha = a[...,3] > 16; ys, xs = np.where(alpha)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    white = np.full(a.shape[:2]+(3,), 255, np.uint8); al = a[...,3:4]/255
    comp = (a[...,:3]*al + white*(1-al)).astype(np.uint8)
    kpts, scores = det(comp[...,::-1].copy()); lm = {}
    if len(kpts):
        for i, n in enumerate(NAMES):
            x, y, v = float(kpts[0][i][0]), float(kpts[0][i][1]), float(scores[0][i])
            inbb = bbox[0]-20 <= x <= bbox[2]+20 and bbox[1]-20 <= y <= bbox[3]+20
            xi, yi = int(round(x)), int(round(y))
            near = bool(alpha[max(0,yi-15):yi+16, max(0,xi-15):xi+16].any()) if inbb else False
            lm[n] = {'xy':[round(x,1),round(y,1)], 'visibility':round(v,3), 'valid':bool(inbb and near and v >= 0.3)}
    lab, k = ndimage.label(~alpha)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:,0], lab[:,-1]]))) - {0}
    holes = [int((lab == i).sum()) for i in range(1, k+1) if i not in border]
    ba = a[...,3]
    return {'bbox':bbox, 'figure_height_px':int(bbox[3]-bbox[1]+1),
            'border_alpha_max':int(max(ba[0].max(), ba[-1].max(), ba[:,0].max(), ba[:,-1].max())),
            'enclosed_transparent_holes_px':sorted(holes, reverse=True)[:8],
            'pose_found':bool(lm), 'landmarks':lm,
            'valid_landmarks':sum(1 for v in lm.values() if v['valid'])}

def gp(name, im, m):
    a = np.array(im); alpha = a[...,3] > 16; lum = a[...,:3].astype(float).mean(2)
    inkfill = alpha & (lum < 70); ink = inkfill & ~ndimage.binary_erosion(inkfill, iterations=2)
    shadow = alpha & (lum >= 70) & (lum < 140); hi = alpha & (lum > 205)
    edge = np.array(im.split()[3].filter(ImageFilter.FIND_EDGES)) > 40
    full = np.zeros(im.size[::-1]+(4,), np.uint8)
    full[shadow] = PAL['shadow']+(110,); full[hi] = PAL['highlight']+(110,); full[ink] = PAL['inner']+(255,)
    sk = skeletonize(alpha[::2,::2]); ys, xs = np.where(sk); full[ys*2, xs*2] = PAL['medial']+(255,)
    full[edge] = PAL['outline']+(255,); full = Image.fromarray(full, 'RGBA')
    skel = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(skel); lm = m['landmarks']
    for p, q in BONES:
        if p in lm and q in lm and lm[p]['valid'] and lm[q]['valid']:
            d.line([tuple(lm[p]['xy']), tuple(lm[q]['xy'])], fill=PAL['bone']+(255,), width=6)
    for n, v in lm.items():
        if v['valid']:
            x, y = v['xy']; c = PAL['face'] if n in NAMES[:5] else PAL['joint']
            d.ellipse([x-10,y-10,x+10,y+10], fill=c+(255,), outline=(0,0,0,255), width=3)
    for suf, ovs in [('skeleton',[skel]), ('full-linework',[full]), ('combined',[full,skel])]:
        bg = Image.new('RGBA', im.size, (255,255,255,255)); bg.alpha_composite(im)
        for ov in ovs: bg.alpha_composite(ov)
        dd = ImageDraw.Draw(bg); dd.text((12,10), f'GP roxie {name} {suf}', font=ImageFont.truetype(FONT,28), fill=(200,0,0))
        lx = 12
        for kk, c in PAL.items():
            dd.rectangle([lx, im.height-34, lx+22, im.height-12], fill=c, outline=(0,0,0))
            dd.text((lx+26, im.height-32), kk, font=ImageFont.truetype(FONT,16), fill=(0,0,0)); lx += 30+11*len(kk)
        bg.convert('RGB').save(f'{ROOT}/gp/gp-{name}-{suf}.jpg', quality=88)

# ---- gather ----
cells = {}
for path, pitches in SHEETS:
    for (pitch, yaw), im in cut_sheet(path, pitches).items():
        cells[(pitch, yaw)] = (normalize(im),
            f'generated sheet {os.path.basename(path)} identity-locked from approved golden front, '
            f'spy-catsuit variant, eye-checked standalone sheet; silhouette-component cut, clean alpha')
for pitch in [60,30,0,-30,-60]:
    for src, dst in [('3q-front-right','3q-front-left'), ('side-right','side-left'), ('3q-back-right','3q-back-left')]:
        cells[(pitch, dst)] = (cells[(pitch, src)][0].transpose(Image.FLIP_LEFT_RIGHT),
            f'baked vertical-axis mirror of {src} pitch {pitch:+d}, never runtime negative scale')

for d in ['cells','gp','proof']: os.makedirs(f'{ROOT}/{d}', exist_ok=True)
records = []; present = 0
for pr, pdeg in PITCH:
    for yi, yc in enumerate(YAW):
        name = f'pitch{pdeg:+d}_{yc}'
        im, src = cells[(pdeg, yc)]
        im.save(f'{ROOT}/cells/{name}.png')
        m = measure(im); gp(name, im, m); present += 1
        records.append({'cell':name, 'yaw':yc, 'yaw_index':yi, 'pitch_deg':pdeg, 'pitch_label':pr,
            'present':True, 'source':src, 'file':f'cells/{name}.png',
            'gp':[f'gp/gp-{name}-{s}.jpg' for s in ['skeleton','full-linework','combined']],
            'sha256':hashlib.sha256(open(f'{ROOT}/cells/{name}.png','rb').read()).hexdigest()[:16],
            'size':list(im.size),
            **{k:m[k] for k in ['figure_height_px','border_alpha_max','enclosed_transparent_holes_px','pose_found','valid_landmarks','bbox']},
            'landmarks':{k:v['xy'] for k,v in m['landmarks'].items() if v['valid']}})
        print(name, im.size, 'pose', m['pose_found'], 'validlm', m['valid_landmarks'], 'border', m['border_alpha_max'], flush=True)

gate = {'character':'roxie', 'status':'NOT APPROVED pending owner verdict',
  'identity':'fair skin, long red hair blunt bangs covering eyes (eyes NEVER shown under bangs), red lips, gold pendant, pink platform heels, tallest',
  'outfit_variant':'ALL 40 cells wear approved full-coverage spy catsuit (orange tiger, long sleeves, full-length legs; outfit swap approved Dec20 16:55). Cold-open orange tiger two-piece generation was media-safety-blocked twice; two-piece exists only as approved golden front ref (refs/approved-front-ref.jpg) and prior 1/40 pack. Catsuit pack is internally consistent across all 40 cells.',
  'sheets':[s for s,_ in SHEETS],
  'cells_total':40, 'cells_present':present, 'cells_missing':40-present,
  'count_explicit':f'{present}/40 present, {40-present}/40 missing',
  'per_pitch_present':{pr:sum(1 for r in records if r['pitch_deg']==pd and r['present']) for pr,pd in PITCH},
  'per_yaw_present':{yc:sum(1 for r in records if r['yaw']==yc and r['present']) for yc in YAW},
  'border_alpha_all_zero':all(r['border_alpha_max']==0 for r in records),
  'pose_found_count':sum(1 for r in records if r['pose_found']),
  'gp_files':present*3,
  'defects_eye_checked':[
    '+30 row reads mild high angle (pitch separation from level is subtle)',
    '-30 row reads near-level mild low angle (pitch separation from level is subtle)',
    '-60 row pink platform heels oversized in foreground (bottom-up foreshortening exaggerated)',
    '+60 side/back and +30 3q/back feet in slight stepping offset, not perfectly symmetrical neutral stance',
    'proportions slightly fuller than approved front ref; hair/face/pendant/heels identity held, eyes covered in all front-facing cells'],
  'cells':records}
json.dump(gate, open(f'{ROOT}/proof/gate.json','w'), indent=1)

# charts 8x5
CW, CH = 300, 470
for kind in ['chart','gp-chart']:
    sh = Image.new('RGB', (CW*8, CH*5), (24,18,44)); d = ImageDraw.Draw(sh)
    for ri, (pr, pd) in enumerate(PITCH):
        for yi, yc in enumerate(YAW):
            x, y = yi*CW, ri*CH; rec = [r for r in records if r['pitch_deg']==pd and r['yaw']==yc][0]
            p = f"{ROOT}/cells/{rec['cell']}.png" if kind=='chart' else f"{ROOT}/gp/gp-{rec['cell']}-combined.jpg"
            im = Image.open(p).convert('RGBA'); im.thumbnail((CW-16, CH-52))
            sh.paste(im, (x+(CW-im.width)//2, y+4), im)
            d.text((x+8, y+CH-42), f"{pd:+d} {yc}", font=ImageFont.truetype(FONT,19), fill=(255,255,255))
    sh.save(f'{ROOT}/proof/roxie-spherical-40cell-{kind}.jpg', quality=90)

# turntable proof: yaw tour at every pitch (40 frames) + chart hold
frames = []
def frame(im, label):
    c = Image.new('RGB', (720,960), (24,18,44)); t = im.copy().convert('RGBA'); t.thumbnail((680,860))
    c.paste(t, ((720-t.width)//2, 10), t)
    ImageDraw.Draw(c).text((16,900), label, font=ImageFont.truetype(FONT,30), fill=(255,255,255)); return c
for pr, pd in PITCH:
    for yc in YAW:
        frames.append(frame(Image.open(f'{ROOT}/cells/pitch{pd:+d}_{yc}.png'), f'Roxie catsuit {pd:+d} {yc}'))
ch = Image.open(f'{ROOT}/proof/roxie-spherical-40cell-chart.jpg'); ch.thumbnail((720,880))
c = Image.new('RGB', (720,960), (24,18,44)); c.paste(ch, ((720-ch.width)//2, 10))
ImageDraw.Draw(c).text((16,900), 'Roxie 40/40 spy-catsuit variant', font=ImageFont.truetype(FONT,30), fill=(255,255,255))
frames += [c]*4
os.makedirs(f'{ROOT}/proof/frames', exist_ok=True)
for i, f in enumerate(frames): f.save(f'{ROOT}/proof/frames/{i:03d}.png')
r = subprocess.run(['ffmpeg','-y','-framerate','4','-i',f'{ROOT}/proof/frames/%03d.png',
                    '-c:v','libx264','-pix_fmt','yuv420p',f'{ROOT}/proof/roxie-spherical-turntable.mp4'],
                   capture_output=True, text=True)
print('present', present, '/40  gp', present*3, 'frames', len(frames), 'ffmpeg rc', r.returncode)
if r.returncode: print(r.stderr[-2000:])
