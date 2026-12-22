#!/usr/bin/env python3
"""Measure every Cape Jones eye/mouth/brow label. Nothing guessed."""
import json, os
from PIL import Image
ROOT=os.path.dirname(os.path.abspath(__file__)); BANKS=os.path.join(ROOT,'assets/banks')
bank=json.load(open(os.path.join(BANKS,'bank.json')))
# Face units: 100 units = eye-pair socket width 96px on 450x222 head canvas.
PX_PER_UNIT=0.96
CENTRES={'eyes':[238,96],'mouths':[239,154],'brows':[238,80]}
DEFAULTS={'eyes':'default-blank','mouths':'stern-default','brows':'stern'}
def measure(path):
    im=Image.open(path).convert('RGBA'); a=im.getchannel('A')
    bbox=a.getbbox() or (0,0,0,0)  # empty piece (brows-neutral = none)
    px=list(im.getdata())
    alpha_px=sum(1 for p in px if p[3]>10)
    white=[(i%im.width,i//im.width) for i,p in enumerate(px) if p[3]>10 and p[0]>235 and p[1]>235 and p[2]>235]
    dark=sum(1 for p in px if p[3]>10 and p[0]<60 and p[1]<60 and p[2]<60)
    w=bbox[2]-bbox[0]; h=bbox[3]-bbox[1]
    d={'canvas_px':list(im.size),'alpha_bbox_px':list(bbox),'width_px':w,'height_px':h,
       'width_units':round(w/PX_PER_UNIT,1),'height_units':round(h/PX_PER_UNIT,1),
       'aspect_w_h':round(w/h,2) if h else None,'alpha_area_px':alpha_px,
       'fill_ratio':round(alpha_px/(w*h),3) if w*h else None,'dark_line_px':dark,
       'bbox_centre_px':[round((bbox[0]+bbox[2])/2,1),round((bbox[1]+bbox[3])/2,1)]}
    if white:
        xs=[p[0] for p in white]; ys=[p[1] for p in white]
        d['white_bbox_px']=[min(xs),min(ys),max(xs)+1,max(ys)+1]
        d['white_area_px']=len(white)
    return d
out={'character':'cape-jones','date':'2026-12-22',
 'units':'100 face-units = 96px eye-pair socket width on 450x222 head canvas; 1 unit=0.96px',
 'head_canvas_px':[450,222],'centres_px':CENTRES,'defaults':DEFAULTS,
 'sockets':{'eye_L_white':[193,90,224,102],'eye_R_white':[253,90,283,102],
            'eye_pair_white':[190,87,286,105],'tan_face':[194,121,288,203],
            'stern_mouth_width_px':52},'banks':{}}
for bank_name in ('eyes','mouths','brows'):
    entries={}
    for label,meta in bank[bank_name].items():
        f=meta.get('file','')
        path=os.path.join(ROOT,f)
        if not os.path.exists(path): continue
        m=measure(path); m['file']=f; m['provenance']=meta.get('provenance','actual-source')
        if 'placement' in meta: m['placement']=meta['placement']
        entries[label]=m
    dflt=entries[DEFAULTS[bank_name]]
    for label,m in entries.items():
        m['scale_vs_default']=[round(m['width_px']/(dflt['width_px'] or 1),3),
                               round(m['height_px']/(dflt['height_px'] or 1),3)]
        m['area_vs_default']=round(m['alpha_area_px']/(dflt['alpha_area_px'] or 1),3)
        notes=[]
        sx,sy=m['scale_vs_default']
        if sx>=1.15: notes.append('much wider than default')
        elif sx>=1.05: notes.append('wider')
        elif sx<=0.85: notes.append('much narrower')
        elif sx<=0.95: notes.append('narrower')
        if sy>=1.5: notes.append('much taller/open')
        elif sy>=1.15: notes.append('taller/open')
        elif sy<=0.6: notes.append('much flatter/closed')
        elif sy<=0.85: notes.append('flatter')
        if 'pupils' in label: notes.append('PUPILS expression-only')
        m['shape_notes']='; '.join(notes) or 'near default size'
    out['banks'][bank_name]=entries
    print(bank_name,len(entries),'default',DEFAULTS[bank_name],
          dflt['width_px'],dflt['height_px'])
json.dump(out,open(os.path.join(BANKS,'expression-measurements.json'),'w'),indent=1)

# Markdown tables
def table(name):
    rows=[f"### {name} ({len(out['banks'][name])} labels, default `{DEFAULTS[name]}`)",
          "| Label | W×H px | W×H units | Scale vs default | Area× | Aspect | Shape notes |",
          "|---|---|---|---|---|---|---|"]
    for label,m in out['banks'][name].items():
        rows.append(f"| {label} | {m['width_px']}×{m['height_px']} | {m['width_units']}×{m['height_units']} | "
                    f"{m['scale_vs_default'][0]}×{m['scale_vs_default'][1]} | {m['area_vs_default']} | {m['aspect_w_h']} | {m['shape_notes']} |")
    return '\n'.join(rows)
open(os.path.join(ROOT,'_expr_tables.md'),'w').write('\n\n'.join(table(n) for n in ('eyes','mouths','brows')))
print('wrote expression-measurements.json + _expr_tables.md')
