#!/usr/bin/env python3
"""Roxie DEFAULT attire 40-angle pack. Generation of default two-piece turnaround
was safety-blocked (see README/gate). Only real default cell in hand is approved
golden front (pitch 0 front). Remaining 39 are MISSING, never faked, catsuit
never substituted. NOT APPROVED."""
import os, json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT=os.path.expanduser('~/workspace/cape-default-attire-fix-dec20/roxie')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; H=1400
YAW=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
PITCH=[('+60-top-down',60),('+30-high',30),('0-level',0),('-30-low',-30),('-60-bottom-up',-60)]
for d in ['cells','proof','sheets','refs']: os.makedirs(f'{ROOT}/{d}',exist_ok=True)
# --- the one real default cell: approved golden front, silhouette cut, clean alpha ---
im=Image.open(f'{ROOT}/refs/approved-front-ref.jpg').convert('RGB')
a=np.asarray(im).astype(int); fg=~(a.min(2)>232)
lab,k=ndimage.label(fg); sizes=ndimage.sum(fg,lab,range(1,k+1))
mask=lab==(int(np.argmax(sizes))+1)
mask=ndimage.binary_fill_holes(mask); mask=ndimage.binary_erosion(mask,iterations=1)
ys,xs=np.where(mask); x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max()
rgba=np.dstack([np.asarray(im)[y0:y1+1,x0:x1+1],np.where(mask[y0:y1+1,x0:x1+1],255,0).astype(np.uint8)])
cell=Image.fromarray(rgba,'RGBA'); s=H/cell.height
cell=cell.resize((round(cell.width*s),H),Image.LANCZOS)
out=Image.new('RGBA',(cell.width+16,H+16),(0,0,0,0)); out.alpha_composite(cell,(8,8))
out.save(f'{ROOT}/cells/pitch+0_front.png')
ba=np.array(out)[...,3]
border=int(max(ba[0].max(),ba[-1].max(),ba[:,0].max(),ba[:,-1].max()))
records=[]
for pr,pd in PITCH:
    for yi,yc in enumerate(YAW):
        name=f'pitch{pd:+d}_{yc}'; present=(pd==0 and yc=='front')
        rec={'cell':name,'yaw':yc,'yaw_index':yi,'pitch_deg':pd,'pitch_label':pr,'present':present,
             'file':f'cells/{name}.png' if present else None,
             'source':'approved golden front ref (refs/approved-front-ref.jpg), silhouette-component cut, clean alpha, similarity-only scale to 1400px' if present else None,
             'missing_reason':None if present else 'default-attire turnaround generation safety-blocked; no existing default-attire source for this angle; catsuit not substituted, cell not faked'}
        if present:
            rec['sha256']=hashlib.sha256(open(f'{ROOT}/cells/{name}.png','rb').read()).hexdigest()[:16]
            rec['size']=list(out.size); rec['figure_height_px']=H; rec['border_alpha_max']=border
        records.append(rec)
present=sum(r['present'] for r in records)
gate={'character':'roxie','status':'NOT APPROVED pending owner verdict',
 'attire':'DEFAULT original: orange tiger-print two-piece, halter top with center ring, side-tie bottoms, bare midriff/arms/legs, gold pendant, pink platform heels, long red hair, blunt bangs covering eyes (eyes NEVER shown), red lips, fair skin, tallest',
 'chowder_pattern':'orange tiger identity pattern; screen-space moving texture in scenes, never baked random recolor',
 'catsuit_swap_separate':'~/workspace/cape-roxie-sable-complete-dec20/roxie/ (40 spy-catsuit cells) kept untouched as catsuit-swap-separate; NOT default, not presented as default, not deleted',
 'generation_blocker':'media.image_gen safety-blocked the identity-locked animation-production / costume-design turnaround sheet (rows +60/+30/0 x front/3q-front-right/side-right/3q-back-right/back, refs original sheet + approved front). Exact tool error: integrity_check_failed / "The image request was blocked by a safety check." Prior pack record also notes cold-open two-piece generation was media-safety-blocked twice. No retry/rewrite/substitute was made after the block.',
 'cells_total':40,'cells_present':present,'cells_missing':40-present,
 'count_explicit':f'{present}/40 present, {40-present}/40 missing',
 'per_pitch_present':{pr:sum(1 for r in records if r['pitch_deg']==pd and r['present']) for pr,pd in PITCH},
 'per_pitch_missing':{pr:sum(1 for r in records if r['pitch_deg']==pd and not r['present']) for pr,pd in PITCH},
 'per_yaw_present':{yc:sum(1 for r in records if r['yaw']==yc and r['present']) for yc in YAW},
 'per_yaw_missing':{yc:sum(1 for r in records if r['yaw']==yc and not r['present']) for yc in YAW},
 'border_alpha_all_zero_present_cells':border==0,
 'defects_eye_checked':[
   'BLOCKER: 39/40 default-attire cells missing — generation safety-blocked (see generation_blocker); pack is NOT a complete 40-angle default pack',
   'only pitch+0_front is real default attire (approved golden front); all other angles have no default-attire source on disk (checked cape-spherical-40-dec20, cape-cast-8dir-dec20, cape-spherical-all-dec20: front only, rest MISSING)',
   'approved front itself: small grey smudge at crotch/hem center and faint joint circles at elbows/knees inherited from source ref; eyes correctly covered by bangs, pendant/ring/side-ties/heels present'],
 'cells':records}
json.dump(gate,open(f'{ROOT}/proof/gate.json','w'),indent=1)
# chart 8x5, missing = labeled empty cell (no fake figure)
CW,CH=300,470
sh=Image.new('RGB',(CW*8,CH*5),(24,18,44)); d=ImageDraw.Draw(sh)
for ri,(pr,pd) in enumerate(PITCH):
    for yi,yc in enumerate(YAW):
        x,y=yi*CW,ri*CH; rec=[r for r in records if r['pitch_deg']==pd and r['yaw']==yc][0]
        d.rectangle([x+2,y+2,x+CW-3,y+CH-3],outline=(120,110,160),width=2)
        if rec['present']:
            t=Image.open(f"{ROOT}/cells/{rec['cell']}.png").convert('RGBA'); t.thumbnail((CW-16,CH-52))
            sh.paste(t,(x+(CW-t.width)//2,y+4),t)
        else:
            d.text((x+70,y+CH//2-30),'MISSING',font=ImageFont.truetype(FONT,34),fill=(255,90,90))
            d.text((x+38,y+CH//2+16),'default attire',font=ImageFont.truetype(FONT,20),fill=(200,200,220))
            d.text((x+30,y+CH//2+44),'generation blocked',font=ImageFont.truetype(FONT,20),fill=(200,200,220))
        d.text((x+8,y+CH-42),f"{pd:+d} {yc}",font=ImageFont.truetype(FONT,19),fill=(255,255,255))
sh.save(f'{ROOT}/proof/roxie-default-40cell-chart.jpg',quality=90)
print('present',present,'/40 missing',40-present,'border',border,'cell',out.size)
