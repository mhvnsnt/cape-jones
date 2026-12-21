#!/usr/bin/env python3
"""Slice downloaded Flow sheets with ACTUAL labels (eye-checked Dec21 16:11 CST).
Sheets do NOT match spec: photoreal/render style, front-hemisphere Sheet A
(-90..+90 yaw, pitch -25/0/+25 Roxie, -15/0/+15 Sable), Sheet B full-circle
single low pitch. Cells are reference-only, NOT canonical 40, NOT rig base.
Alpha: distance-from-light-bg, keep tall figure components, drop text/floor/
panel borders. Canonical canvas 1100x1500, height 1400, baseline 1460,
similarity only, border alpha 0. Source figure height recorded (upscale).
"""
import json, os, hashlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))
# grid area (x0,y0,x1,y1), cols, rows per sheet
SHEETS = {
 ("roxie","A"): ("sheets-inbox/roxie/roxie-sheet-A.jpg",(18,92,1326,732),5,3,
   ["yaw-90_side-left","yaw-45_3q-front-left","yaw0_front","yaw+45_3q-front-right","yaw+90_side-right"],
   ["pitch-25_high-label","pitch0_level-label","pitch+25_low-label"]),
 ("roxie","B"): ("sheets-inbox/roxie/roxie-sheet-B.jpg",(0,58,1344,756),5,2,
   ["seq01_back","seq02_3q-back","seq03_side","seq04_3q-front","seq05_3q-front"],
   ["low-angle-row1","low-angle-row2"]),
 ("sable","A"): ("sheets-inbox/sable/sable-sheet-A.jpg",(0,46,1344,756),5,3,
   ["yaw-90_side-left","yaw-45_3q-front-left","yaw0_front","yaw+45_3q-front-right","yaw+90_side-right"],
   ["pitch-15_label","pitch0_label","pitch+15_label"]),
 ("sable","B"): ("sheets-inbox/sable/sable-sheet-B.jpg",(0,52,1344,756),5,2,
   ["back","3q-back","side","3q-front","front"],
   ["low-angle-row1","low-angle-row2"]),
}
# Sheet B bottom rows are shuffled sequences, name by position not assumed yaw
B_ROW2 = {("roxie","B"):["seq06_front","seq07_3q-front","seq08_3q-front","seq09_side","seq10_3q-back"],
          ("sable","B"):["3q-front-b","side-b","3q-back-b","3q-front-c","3q-front-d"]}

def figure_alpha(cell):
    rgb = np.array(cell.convert("RGB")).astype(np.int16)
    d = 255 - rgb.min(axis=2)
    mask = d > 48
    lab, n = ndimage.label(mask)
    keep = np.zeros_like(mask)
    H, W = mask.shape
    objs = ndimage.find_objects(lab)
    areas = ndimage.sum_labels(mask, lab, range(1, n+1)) if n else []
    for i, sl in enumerate(objs, 1):
        if sl is None: continue
        h, w = sl[0].stop-sl[0].start, sl[1].stop-sl[1].start
        # figure parts tall+dense; text/floor/shadow thin; panel frame sparse
        if h > 0.22*H and areas[i-1]/(h*w) > 0.12:
            keep[lab == i] = True
    alpha = np.clip((d.astype(np.int32)-38)*255//40, 0, 255).astype(np.uint8)
    alpha[~ndimage.binary_dilation(keep, iterations=2)] = 0
    # zero alpha where mask component dropped but dilation leaked: keep soft edge only near keep
    out = np.dstack([np.array(cell.convert("RGB")), alpha])
    return Image.fromarray(out, "RGBA"), keep

def canonical(cell):
    a = np.array(cell)[...,3]
    ys, xs = np.where(a > 16)
    box = (int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1)
    fig = cell.crop(box)
    src_h = fig.height
    scale = 1400/src_h
    fig2 = fig.resize((max(1,round(fig.width*scale)),1400), Image.LANCZOS)
    canvas = Image.new("RGBA",(1100,1500),(0,0,0,0))
    canvas.paste(fig2,((1100-fig2.width)//2,60),fig2)
    arr = np.array(canvas)[...,3]
    gate = {"source_figure_h":src_h,"upscale_to_1400":round(scale,2),
      "border_alpha_max":int(max(arr[0].max(),arr[-1].max(),arr[:,0].max(),arr[:,-1].max())),
      "coverage":round(float((arr>16).mean()),4)}
    gate["alpha_pass"] = gate["border_alpha_max"]==0 and 0.03<gate["coverage"]<0.9
    return canvas, gate

allres={}
for (char,kind),(rel,(x0,y0,x1,y1),cols,rows,colnames,rownames) in SHEETS.items():
    im = Image.open(os.path.join(ROOT,rel))
    outdir = os.path.join(ROOT,"cells-flow-actual",char)
    os.makedirs(outdir,exist_ok=True)
    res=[]
    for r in range(rows):
        for c in range(cols):
            cx0,cy0 = round(x0+c*(x1-x0)/cols), round(y0+r*(y1-y0)/rows)
            cx1,cy1 = round(x0+(c+1)*(x1-x0)/cols), round(y0+(r+1)*(y1-y0)/rows)
            cell = im.crop((cx0+3,cy0+3,cx1-3,cy1-3))
            fig,_ = figure_alpha(cell)
            canon,gate = canonical(fig)
            cname = B_ROW2[(char,kind)][c] if (char,kind) in B_ROW2 and r==1 else colnames[c]
            name = f"sheet{kind}-{rownames[r]}_{cname}.png"
            canon.save(os.path.join(outdir,name))
            res.append({"cell":name,"sheet":kind,"row":r,"col":c,"gate":gate,
              "sha256":hashlib.sha256(open(os.path.join(outdir,name),'rb').read()).hexdigest(),
              "bytes":os.path.getsize(os.path.join(outdir,name))})
    allres[f"{char}-{kind}"]=res
    print(char,kind,len(res),"alpha_pass",sum(x["gate"]["alpha_pass"] for x in res),
          "src_h",min(x["gate"]["source_figure_h"] for x in res),"-",max(x["gate"]["source_figure_h"] for x in res))

gate = {
 "date":"2026-12-21 16:11 CST","status":"NOT APPROVED pending owner verdict",
 "canonical_40_gate":"FAIL",
 "fail_reasons":[
  "style: photorealistic 3D-render figures, not retro TV-cartoon thin-ink flat cel (both characters)",
  "roxie identity/outfit: eyes visible (bangs must cover eyes), tiger halter top + shorts, no center ring/side ties as approved default",
  "sable outfit: snow-leopard top + full leggings/harness, not approved default two-piece with exact thin black straps/silver rings/crossed midriff straps",
  "angles: Sheet A front hemisphere only yaw -90..+90, no 3q-back/back; pitch labels -25/0/+25 Roxie, -15/0/+15 Sable, not +60/+30/0; Sheet B single low pitch full circle, not -30/-60 rows",
  "text/labels/panel borders/floor grids baked into sheets (removed in slicing, still a spec fail)",
  "resolution: 1344x756 sheets, source figures ~150-300px tall, 5-9x upscale to canonical 1400, not production FLA source"],
 "sliced_reference_cells":{"roxie":25,"sable":25},
 "fla_extraction":"BLOCKED by gate fail - extracting FLA pieces would lock wrong style/outfit into rig; no pieces made from these sheets",
 "default_40_state":"Roxie/Sable default outfit still 1/40 approved each; catsuit swap-only unchanged",
 "cells":allres}
json.dump(gate,open(os.path.join(ROOT,"gate-flow-actual.json"),"w"),indent=1)
print("gate written FAIL canonical, reference cells 25+25")

# proof chart: 25 per character, labels, white bg
for char in ("roxie","sable"):
    cells = allres[f"{char}-A"]+allres[f"{char}-B"]
    thumb_w,thumb_h,lab_h = 220,300,28
    chart = Image.new("RGB",(thumb_w*5,(thumb_h+lab_h)*5+40),"white")
    d = ImageDraw.Draw(chart)
    d.text((10,10),f"{char.upper()} Flow sheets sliced actual - REFERENCE ONLY, canonical 40 GATE FAIL, NOT APPROVED",fill="black")
    for i,cell in enumerate(cells):
        im = Image.open(os.path.join(ROOT,"cells-flow-actual",char,cell["cell"]))
        bg = Image.new("RGBA",(1100,1500),(245,245,245,255)); bg.alpha_composite(im)
        bg = bg.resize((thumb_w,thumb_h))
        x,y = (i%5)*thumb_w, 40+(i//5)*(thumb_h+lab_h)
        chart.paste(bg.convert("RGB"),(x,y))
        d.text((x+4,y+thumb_h+4),cell["cell"][:38],fill="black")
    chart.save(os.path.join(ROOT,"proof",f"{char}-flow-actual-25.jpg"),quality=88)
    print("proof",char)
