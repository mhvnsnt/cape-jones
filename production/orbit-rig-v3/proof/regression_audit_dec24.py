#!/usr/bin/env python3
"""REGRESSION AUDIT Dec24 — STOP corrective processing.
Audits current 48fps clean sequence vs approved base (360 keys, main 6844fed
+ owner redraws in clean-360-manifest) and every superseded/disapproved file.
Classes: disapproved-in-render, broken alpha, weird crop, mask splotch
(processing-introduced: speckle vs keys + diff vs archived pre-smoothing).
No image is modified. — Muse Cape (regression audit lane)"""
import json, os, hashlib, glob, statistics
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
B=os.path.expanduser("~/workspace/cape-jones-rig")
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
man=json.load(open(f"{B}/proof/clean-360-manifest.json"))
frames=json.load(open(f"{B}/proof/drone-orbit-360-clean-48fps-frame-order.json"))
# unique sequence in render order
seq=[]; seen=set()
for i,f in enumerate(frames["frames"]):
    if f["label"] not in seen:
        seen.add(f["label"]); seq.append((f["kind"],f["label"],i))
keyfile={c["label"]:c["file"] for c in man}
def file_of(kind,label):
    return keyfile[label] if kind=="original" else f"assets/inbetween-path/{label.split()[0]}.png"
# superseded hashes
sup={}
for p in glob.glob(f"{B}/assets/superseded-do-not-use/**/*.png",recursive=True):
    sup.setdefault(sha(p),[]).append(os.path.relpath(p,B))
def speckle(rgb,alpha):
    r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40)
    lab,n=ndimage.label(purple)
    if not n: return 0.0
    sizes=ndimage.sum(purple,lab,range(1,n+1)); order=np.argsort(-sizes)+1
    comp=ndimage.binary_erosion(np.isin(lab,order[:2]),iterations=3)
    if comp.sum()<500: return 0.0
    rr=r.astype(float); d=np.abs(rr-np.roll(rr,2,axis=1))+np.abs(rr-np.roll(rr,2,axis=0))
    return float((d[comp]>35).mean())
rows=[]
for kind,label,fi in seq:
    rel=file_of(kind,label); p=os.path.join(B,rel)
    im=Image.open(p).convert("RGBA"); a=np.array(im); alpha=a[:,:,3]; rgb=a[:,:,:3].astype(int)
    ys,xs=np.where(alpha>10)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1] if len(xs) else [0,0,0,0]
    bw,bh=bbox[2]-bbox[0],bbox[3]-bbox[1]
    fill=float((alpha>10).sum()/max(1,bw*bh))
    corners=[int(alpha[y,x]) for x,y in [(2,2),(im.width-3,2),(2,im.height-3),(im.width-3,im.height-3)]]
    semi=float(((alpha>10)&(alpha<245)).sum()/max(1,(alpha>10).sum()))
    rows.append(dict(kind=kind,label=label,file=rel,first_frame=fi,timestamp_s=round(fi/48,2),
        sha=sha(p),size=list(im.size),bbox=bbox,bw=bw,bh=bh,fill=round(fill,3),
        corners=corners,semi_frac=round(semi,4),speckle=round(speckle(rgb,alpha),4),
        superseded_match=sup.get(sha(p),[])))
# crop: bbox vs seq neighbors (median of +-2)
for i,r in enumerate(rows):
    nb=[rows[j] for j in range(max(0,i-2),min(len(rows),i+3)) if j!=i]
    mh=statistics.median(x["bh"] for x in nb); mw=statistics.median(x["bw"] for x in nb)
    r["bh_dev"]=round(abs(r["bh"]-mh)/mh,3); r["bw_dev"]=round(abs(r["bw"]-mw)/mw,3)
    r["edge_touch"]=bool(r["bbox"][0]<=2 or r["bbox"][1]<=2 or r["bbox"][2]>=r["size"][0]-2 or r["bbox"][3]>=r["size"][1]-2)
keys=[r for r in rows if r["kind"]=="original"]; ibs=[r for r in rows if r["kind"]=="inbetween"]
def cls(r):
    c=[]
    if r["superseded_match"]: c.append("disapproved-in-render")
    if r["fill"]>0.90 or max(r["corners"])>10: c.append("broken-alpha-rectangle")
    if r["semi_frac"]>0.08: c.append("broken-alpha-semi")
    if r["edge_touch"] or r["bh_dev"]>0.15 or r["bw_dev"]>0.20: c.append("weird-crop")
    if r["kind"]=="inbetween" and r["speckle"]>0.025: c.append("mask-splotch")
    return c
for r in rows: r["defects"]=cls(r)
# splotch source diff: archived pre-smoothing ib vs current (processing stack evidence)
arch=f"{B}/assets/superseded-do-not-use/eye-mask-purple-ib-dec24"
src_diff=[]
for r in ibs:
    ap=os.path.join(arch,os.path.basename(r["file"]))
    if os.path.exists(ap):
        a1=np.array(Image.open(ap).convert("RGBA")).astype(int)
        a2=np.array(Image.open(os.path.join(B,r["file"])).convert("RGBA")).astype(int)
        if a1.shape==a2.shape:
            src_diff.append(dict(label=r["label"],changed_px=int((np.abs(a1-a2).max(axis=2)>8).sum()),
                                 archived_speckle=None))
summary=dict(
  render_frames=frames["stats"]["frames"],unique_seq=len(rows),keys=len(keys),inbetweens_used=len(ibs),
  skipped_inbetweens=frames["stats"]["skipped_inbetweens"],
  disapproved_in_render=[r["label"] for r in rows if "disapproved-in-render" in r["defects"]],
  broken_alpha=[(r["label"],r["timestamp_s"],r["fill"],r["semi_frac"]) for r in rows if any(d.startswith("broken-alpha") for d in r["defects"])],
  weird_crop=[(r["label"],r["timestamp_s"],r["bbox"],r["bh_dev"],r["bw_dev"],r["edge_touch"]) for r in rows if "weird-crop" in r["defects"]],
  mask_splotch_ib=[(r["label"],r["timestamp_s"],r["speckle"]) for r in ibs if "mask-splotch" in r["defects"]],
  key_speckle_median=round(statistics.median(r["speckle"] for r in keys),4),
  ib_speckle_median=round(statistics.median(r["speckle"] for r in ibs),4),
  ib_smoothed_vs_archive=len(src_diff),
  quarantine_ib=[r["label"] for r in ibs if r["defects"]],
)
json.dump(dict(summary=summary,rows=rows),open(f"{B}/proof/regression-audit-dec24.json","w"),indent=1)
print(json.dumps(summary,indent=1)[:6000])
# before/after sheet: worst splotch + crop + alpha examples on green, current vs archived/key neighbor
bad=sorted([r for r in rows if r["defects"]],key=lambda r:-r["speckle"])[:12]
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
except: font=ImageFont.load_default()
sheet=Image.new("RGB",(1600,300*len(bad)+60),(20,20,28)); d=ImageDraw.Draw(sheet)
d.text((16,14),"REGRESSION AUDIT Dec24 — defect cells (green=alpha) — Muse Cape",fill=(255,220,80),font=font)
for i,r in enumerate(bad):
    y=60+i*300
    for j,path in enumerate([os.path.join(B,r["file"]),
            os.path.join(arch,os.path.basename(r["file"]))]):
        bg=Image.new("RGBA",(260,280),(0,160,0,255))
        if os.path.exists(path):
            im=Image.open(path).convert("RGBA"); im.thumbnail((250,270)); bg.alpha_composite(im,((260-im.width)//2,(280-im.height)//2))
        sheet.paste(bg.convert("RGB"),(16+j*280,y))
    d.text((600,y+10),f"{r['label']}\nt={r['timestamp_s']}s frame {r['first_frame']}\n{','.join(r['defects'])}\nspeckle {r['speckle']} fill {r['fill']} semi {r['semi_frac']}\nbbox {r['bbox']} bh_dev {r['bh_dev']}",fill=(255,255,255),font=font)
    d.text((16,y+282),"current",fill=(255,220,80),font=font); d.text((296,y+282),"archived pre-smoothing",fill=(255,220,80),font=font)
sheet.save(f"{B}/proof/regression-audit-dec24-sheet.png")
print("sheet rows",len(bad))
