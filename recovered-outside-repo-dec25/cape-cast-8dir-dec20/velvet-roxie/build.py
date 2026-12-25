#!/usr/bin/env python3
"""Velvet+Roxie 8-dir measured rig packs Dec20. Velvet full 8 (approved front
assembly + generated identity-locked refs eye-checked + baked mirrors).
Roxie: generation of missing dirs BLOCKED by media safety check 2026-12-20
(4/4 calls); front-only measured pack, 7 dirs honestly MISSING, no fakes.
DWPose RTMW 133pt landmarks, GP color standard overlays, canonical H=1400."""
import os, json, hashlib, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from skimage.morphology import skeletonize
from rtmlib import Wholebody

ROOT = os.path.expanduser('~/workspace/cape-cast-8dir-dec20/velvet-roxie')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TARGET_H = 1400
ORDER = ['front','3q-front-right','side-right','3q-back-right','back',
         '3q-back-left','side-left','3q-front-left']
NAMES = ["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R",
 "elbow_L","elbow_R","wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R",
 "ankle_L","ankle_R","foot_bigtoe_L","foot_smalltoe_L","heel_L",
 "foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES = [("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),
 ("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),
 ("shoulder_R","hip_R"),("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),
 ("hip_R","knee_R"),("knee_R","ankle_R"),("nose","shoulder_L"),("nose","shoulder_R"),
 ("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R")]
PAL = {'outline':(0,200,255),'inner':(255,46,166),'shadow':(51,85,255),
 'highlight':(255,140,0),'medial':(0,200,90),'bone':(255,60,60),
 'joint':(255,220,0),'face':(120,255,60)}
detector = Wholebody(to_openpose=False, mode="balanced", backend="onnxruntime", device="cpu")

def key_white(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(int)
    white = a.min(axis=2) > 232
    lab, k = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = ndimage.binary_erosion(alpha > 0, iterations=1).astype(np.uint8) * 255
    return Image.fromarray(np.dstack([np.asarray(im), alpha]), 'RGBA')

def normalize(im):
    a = np.array(im); a[...,3] = np.where(a[...,3] > 40, 255, 0)
    im = Image.fromarray(a, 'RGBA').crop(Image.fromarray(a).split()[3].getbbox())
    s = TARGET_H / im.height
    im = im.resize((round(im.width*s), TARGET_H), Image.LANCZOS)
    out = Image.new('RGBA', (im.width+16, im.height+16), (0,0,0,0))
    out.alpha_composite(im, (8,8)); return out

def measure(im):
    a = np.array(im); alpha = a[...,3] > 16
    ys, xs = np.where(alpha)
    bbox = [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    white = np.full(a.shape[:2]+(3,), 255, np.uint8)
    al = a[...,3:4].astype(float)/255
    comp = (a[...,:3]*al + white*(1-al)).astype(np.uint8)
    kpts, scores = detector(comp[..., ::-1].copy())
    lm = {}
    if len(kpts):
        for i, name in enumerate(NAMES):
            x, y, v = float(kpts[0][i][0]), float(kpts[0][i][1]), float(scores[0][i])
            inbb = bbox[0]-20 <= x <= bbox[2]+20 and bbox[1]-20 <= y <= bbox[3]+20
            # landmark-in-silhouette: alpha near point (15px radius)
            xi, yi = int(round(x)), int(round(y))
            near = bool(alpha[max(0,yi-15):yi+16, max(0,xi-15):xi+16].any()) if inbb else False
            lm[name] = {'xy':[round(x,1),round(y,1)], 'visibility':round(v,3),
                        'valid': bool(inbb and near and v >= 0.3)}
    segs = {}
    for p, q in BONES:
        if p in lm and q in lm and lm[p]['valid'] and lm[q]['valid']:
            d = math.dist(lm[p]['xy'], lm[q]['xy']) / TARGET_H
            segs[f'{p}-{q}'] = round(d,4)
    ba = a[...,3]
    return {'bbox':bbox,'figure_height_px':int(bbox[3]-bbox[1]+1),
      'height_deviation_pct':round(abs(bbox[3]-bbox[1]+1-TARGET_H)/TARGET_H*100,3),
      'baseline_y':bbox[3],'center_x':round(float(xs.mean()),1),
      'border_alpha_max':int(max(ba[0].max(),ba[-1].max(),ba[:,0].max(),ba[:,-1].max())),
      'pose_found':bool(lm),'landmarks':lm,'segment_lengths_norm':segs}

def gp_overlays(char, name, im, m):
    a = np.array(im); alpha = a[...,3] > 16
    lum = a[...,:3].astype(float).mean(2)
    inkfill = alpha & (lum < 70)
    ink = inkfill & ~ndimage.binary_erosion(inkfill, iterations=2)  # linework strokes, not dark-fill flood
    shadow = alpha & (lum >= 70) & (lum < 140)
    hi = alpha & (lum > 205)
    edge = np.array(im.split()[3].filter(ImageFilter.FIND_EDGES)) > 40
    # full linework layer
    full = Image.new('RGBA', im.size, (0,0,0,0)); fa = np.array(full)
    fa[shadow] = PAL['shadow'] + (110,); fa[hi] = PAL['highlight'] + (110,)
    fa[ink] = PAL['inner'] + (255,)
    sk = skeletonize(alpha[::2,::2]); ys, xs = np.where(sk)
    fa[ys*2, xs*2] = PAL['medial'] + (255,)
    fa[edge] = PAL['outline'] + (255,)
    full = Image.fromarray(fa, 'RGBA')
    # skeleton layer from DWPose valid landmarks
    skel = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(skel)
    lm = m['landmarks']
    for p, q in BONES:
        if p in lm and q in lm and lm[p]['valid'] and lm[q]['valid']:
            d.line([tuple(lm[p]['xy']), tuple(lm[q]['xy'])], fill=PAL['bone']+(255,), width=6)
    for n, v in lm.items():
        if not v['valid']: continue
        x, y = v['xy']; col = PAL['face'] if n in ('nose','eye_L','eye_R','ear_L','ear_R') else PAL['joint']
        d.ellipse([x-10,y-10,x+10,y+10], fill=col+(255,), outline=(0,0,0,255), width=3)
    for suffix, ovs in [('skeleton',[skel]),('full-linework',[full]),('combined',[full,skel])]:
        bg = Image.new('RGBA', im.size, (255,255,255,255)); bg.alpha_composite(im)
        for ov in ovs: bg.alpha_composite(ov)
        dd = ImageDraw.Draw(bg)
        dd.text((12,10), f'GP {char} {name} {suffix}', font=ImageFont.truetype(FONT,30), fill=(200,0,0))
        # legend
        lx = 12
        for k, c in PAL.items():
            dd.rectangle([lx, im.height-34, lx+22, im.height-12], fill=c, outline=(0,0,0))
            dd.text((lx+26, im.height-32), k, font=ImageFont.truetype(FONT,17), fill=(0,0,0))
            lx += 30 + 11*len(k)
        bg.convert('RGB').save(f'{ROOT}/{char}/grease-pencil/gp-{name}-{suffix}.jpg', quality=90)

CHARS = {
 'velvet': {'gen':['3q-front-right','side-right','3q-back-right','back'],
   'identity':'deep brown skin, big dark-brunette afro curls covering eyes, yellow cheetah one-piece (Chowder pattern inside outfit), gold hip medallion, pink platform heels',
   'swaps':{'mouth':['rest','A/AH','E','O','U/OO','F/V'],'hands':['relaxed','open','fist','point','grip','gesture'],
     'outfits':['cold-open cheetah','spy-catsuit','detective-trench','disco-dress','evening-gown','varsity-cheer (approved outfit rigs Dec20 16:55)'],
     'chowder':'yellow cheetah screen-space pattern inside outfit fill, behind linework (seed19 step30 rx3.5-7 locked)'}},
 'roxie': {'gen':[],
   'identity':'fair skin, long red hair blunt bangs covering eyes (eyes never shown), orange tiger two-piece (Chowder pattern inside outfit), gold pendant necklace, pink platform heels, tallest',
   'swaps':{'mouth':['neutral/rest','smile','AH','OH','EE','M-P-B'],'hands':['relaxed','fist','pointing','grasp','open palm','gesture'],
     'outfits':['cold-open tiger','spy-catsuit','detective-trench','disco-dress','evening-gown','varsity-cheer (approved outfit rigs Dec20 16:55)'],
     'chowder':'orange tiger screen-space pattern inside outfit fill, behind linework (period34 width9 seed19 locked)'}},
}
SRC = {'front':'approved golden front rig assembly rendered from approved rig+outfit pieces (existing material, unchanged design)',
 '3q-front-right':'generated whole-figure ref identity-locked from approved front, eye-checked standalone (v1 weak-turn rejected, v2 used)',
 'side-right':'generated whole-figure ref identity-locked, eye-checked standalone',
 '3q-back-right':'generated whole-figure ref, true ~45deg back, dorsal hands thumbs inner, eye-checked',
 'back':'generated whole-figure ref, dorsal hands thumbs inner/top, eye-checked',
 '3q-front-left':'baked vertical-axis mirror of 3q-front-right (hand anatomy re-checked: thumbs inner)',
 'side-left':'baked vertical-axis mirror of side-right','3q-back-left':'baked vertical-axis mirror of 3q-back-right'}

allgate = {}
for char, cfg in CHARS.items():
    dirs = {}
    dirs['front'] = normalize(Image.open(f'{ROOT}/{char}/refs/approved-front-assembly.png').convert('RGBA'))
    for n in cfg['gen']:
        dirs[n] = normalize(key_white(f'{ROOT}/{char}/refs/gen-{n}.webp'))
    if '3q-front-right' in dirs:
        dirs['3q-front-left'] = dirs['3q-front-right'].transpose(Image.FLIP_LEFT_RIGHT)
        dirs['side-left'] = dirs['side-right'].transpose(Image.FLIP_LEFT_RIGHT)
        dirs['3q-back-left'] = dirs['3q-back-right'].transpose(Image.FLIP_LEFT_RIGHT)
    present = [n for n in ORDER if n in dirs]; missing = [n for n in ORDER if n not in dirs]
    meas = {}
    for n in present:
        p = f'{ROOT}/{char}/directions/{char}-{n}.png'; dirs[n].save(p)
        meas[n] = measure(dirs[n]); gp_overlays(char, n, dirs[n], meas[n])
        meas[n]['source'] = SRC[n]; meas[n]['size'] = list(dirs[n].size)
        meas[n]['sha256'] = hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]
    # segment deviation vs median across present dirs
    segdev = {}
    allsegs = set().union(*[set(meas[n]['segment_lengths_norm']) for n in present]) if present else set()
    for s in sorted(allsegs):
        vals = [meas[n]['segment_lengths_norm'][s] for n in present if s in meas[n]['segment_lengths_norm']]
        if len(vals) >= 3:
            med = float(np.median(vals))
            segdev[s] = {'median_norm':round(med,4),'n':len(vals),
              'max_deviation_pct':round(max(abs(v-med)/med*100 for v in vals),1)}
    worst = max((v['max_deviation_pct'],k) for k,v in segdev.items()) if segdev else (None,None)
    gate = {'character':char,'status':'NOT APPROVED pending owner verdict',
      'canonical_height_px':TARGET_H,'directions_present':present,'directions_missing':missing,
      'border_alpha_all_zero':all(meas[n]['border_alpha_max']==0 for n in present),
      'max_height_deviation_pct':max(meas[n]['height_deviation_pct'] for n in present),
      'pose_found':{n:meas[n]['pose_found'] for n in present},
      'valid_landmarks':{n:sum(1 for v in meas[n]['landmarks'].values() if v['valid']) for n in present},
      'segment_deviation_vs_median':segdev,'worst_segment':{'segment':worst[1],'max_deviation_pct':worst[0]},
      'directions':meas}
    json.dump(gate, open(f'{ROOT}/{char}/proof/gate.json','w'), indent=1)
    manifest = {'character':char,'status':'NOT APPROVED pending owner verdict; front approved unchanged',
      'identity':cfg['identity'],'turn_dial':{str(i):n for i,n in enumerate(ORDER)},
      'directions_present':present,'directions_missing':missing,
      'canonical':{'height_px':TARGET_H,'normalization':'similarity only (uniform scale+translation), baseline at bbox bottom+8 pad'},
      'mirror_law':'opposite dirs baked vertical-axis flip, never runtime negative scale; hand anatomy/text re-checked after mirror',
      'layer_law':'arms crossing front of torso = top layer; behind only authored reason; elbow flexion forward only; back-view hands dorsal, thumb inner/top',
      'gp_palette':{k:'#%02X%02X%02X'%v for k,v in PAL.items()},
      'pivots_landmarks_per_direction':{n:{k:v['xy'] for k,v in meas[n]['landmarks'].items() if v['valid']} for n in present},
      'substitution_swaps':cfg['swaps'],
      'files':{n:f'directions/{char}-{n}.png' for n in present}}
    json.dump(manifest, open(f'{ROOT}/{char}/rig-manifest.json','w'), indent=1)
    # 8-dir sheet (missing = labeled empty panel, never faked)
    CW, CH = 460, 760
    sheet = Image.new('RGB',(CW*4,CH*2),(24,18,44)); d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT,26)
    for i, n in enumerate(ORDER):
        x, y = (i%4)*CW, (i//4)*CH
        if n in dirs:
            im = dirs[n].copy(); im.thumbnail((CW-24,CH-64))
            sheet.paste(im,(x+(CW-im.width)//2,y+6),im)
        else:
            d.rectangle([x+30,y+60,x+CW-30,y+CH-120],outline=(255,80,80),width=4)
            d.text((x+70,y+CH//2-40),'MISSING',font=ImageFont.truetype(FONT,44),fill=(255,80,80))
            d.text((x+40,y+CH//2+20),'generation blocked',font=f,fill=(255,160,160))
        d.text((x+12,y+CH-44),f'{i} {n}',font=f,fill=(255,255,255))
    sheet.save(f'{ROOT}/{char}/proof/{char}-8dir-sheet.jpg',quality=92)
    # GP combined sheet
    gps = Image.new('RGB',(CW*4,CH*2),(255,255,255)); d = ImageDraw.Draw(gps)
    for i, n in enumerate(ORDER):
        x, y = (i%4)*CW, (i//4)*CH
        if n in dirs:
            im = Image.open(f'{ROOT}/{char}/grease-pencil/gp-{n}-combined.jpg'); im.thumbnail((CW-16,CH-56))
            gps.paste(im,(x+(CW-im.width)//2,y+4))
        else:
            d.text((x+70,y+CH//2),'MISSING',font=ImageFont.truetype(FONT,44),fill=(255,0,0))
        d.text((x+12,y+CH-44),f'GP {n}',font=f,fill=(200,0,0))
    gps.save(f'{ROOT}/{char}/proof/{char}-gp-sheet.jpg',quality=90)
    # zoom joints sheet: head/hand/elbow/knee/feet crops from present dirs
    zoomdirs = [n for n in ('front','3q-front-right','side-right','back') if n in dirs]
    crops = [('head',0.0,0.30),('torso-arms',0.22,0.55),('hips-hands',0.42,0.68),('legs-feet',0.62,1.0)]
    ZW, ZH = 430, 430
    zoom = Image.new('RGB',(ZW*len(zoomdirs),ZH*len(crops)),(24,18,44)); d = ImageDraw.Draw(zoom)
    for i, n in enumerate(zoomdirs):
        im = dirs[n]
        for j,(lab,f0,f1) in enumerate(crops):
            c = im.crop((0,int(im.height*f0),im.width,int(im.height*f1))); c.thumbnail((ZW-16,ZH-50))
            zoom.paste(c,(i*ZW+(ZW-c.width)//2,j*ZH+4),c)
            d.text((i*ZW+12,j*ZH+ZH-40),f'{n} {lab}',font=ImageFont.truetype(FONT,22),fill=(255,255,255))
    zoom.save(f'{ROOT}/{char}/proof/{char}-zoom-joints.jpg',quality=92)
    # turntable mp4 whole figure, present dirs in dial order
    frames = f'{ROOT}/{char}/proof/frames'; os.makedirs(frames,exist_ok=True)
    VW, VH = 640, 1120; fi = 0
    seq = present if len(present) > 1 else present*2
    for n in seq:
        im = dirs[n].copy(); im.thumbnail((VW-60,VH-120))
        fr = Image.new('RGB',(VW,VH),(24,18,44)); fr.paste(im,((VW-im.width)//2,10),im)
        dd = ImageDraw.Draw(fr)
        dd.text((24,VH-60),f'{char} {n}' + ('' if not missing else ' INCOMPLETE'),font=ImageFont.truetype(FONT,34),fill=(255,255,255))
        for k in range(16):
            fr.save(f'{frames}/t{fi:04d}.jpg',quality=88); fi += 1
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',f'{frames}/t%04d.jpg',
      '-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',
      f'{ROOT}/{char}/proof/{char}-turntable.mp4'],check=True)
    subprocess.run(['rm','-rf',frames])
    allgate[char] = {k:gate[k] for k in ('directions_present','directions_missing',
      'border_alpha_all_zero','max_height_deviation_pct','pose_found','valid_landmarks','worst_segment')}
    print(char, json.dumps(allgate[char]))
json.dump(allgate, open(f'{ROOT}/proof/gate-summary.json','w'), indent=1)
print('DONE')
