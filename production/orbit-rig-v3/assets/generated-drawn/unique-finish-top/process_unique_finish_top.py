#!/usr/bin/env python3
"""Lane unique-finish-top Dec22: finish remaining transform cells pitch
+45 (28) + pitch +60 (16) in cells354. Identity-locked image-model sheets
(14+14+8+8 panels, magenta #FF00FF, master ref), magenta-key clean alpha,
register 800x1200 to prior transform bbox, ONE LANCZOS resample, archive
replaced transforms, manifest provenance generated-drawn-unique, row proof
sheets proof/sheets354-unique/p+45.png + p+60.png.
Rejected: y56.25 p+45 round oval eye lens (identity drift, prior-lane
precedent), NOT installed, transform kept, redraw owed.
Installs ONLY pitch +45/+60 transform cells; pre-existing unique kept.
— Muse Cape (lane unique-finish-top)"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-finish-top"
ARCH = "assets/superseded-do-not-use/transform-cells-unique-finish-top/cells354"
# sheet -> (yaws row-major, pitch, cols)
SHEETS = {
 "p45-a": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-a0bfcf87-7254-477d-899c-49d51282d228.webp",
           [0.0,11.25,33.75,45.0,56.25,78.75,90.0,101.25,112.5,123.75,135.0,146.25,157.5,168.75], 45, 7),
 "p45-b": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-d6d57534-c447-4ecc-ba4c-6a5323edfab1.webp",
           [180.0,191.25,202.5,213.75,225.0,236.25,247.5,258.75,270.0,281.25,303.75,315.0,326.25,348.75], 45, 7),
 "p60-b": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-f0b5c3b0-062c-4505-8920-587c6342f1ff.webp",
           [123.75,146.25,157.5,168.75,191.25,202.5,213.75,236.25], 60, 4),
 "p60-c": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-b3fa9c98-fa7c-4161-a370-cbc777575999.webp",
           [247.5,258.75,281.25,292.5,303.75,326.25,337.5,348.75], 60, 4),
}
REJECT = {(56.25,45): "round oval eye lens, identity drift (angular white lens required)"}

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r,g,b = a[:,:,0],a[:,:,1],a[:,:,2]
    m = np.minimum(r,b)-g
    alpha = (np.clip((150-m)/90.0,0,1)*255).astype(np.uint8)
    rgb = a.copy(); semi=(alpha>0)&(alpha<255)
    for ch in (0,2):
        rgb[:,:,ch]=np.where(semi,np.minimum(rgb[:,:,ch],g+60),rgb[:,:,ch])
    return Image.fromarray(np.dstack([np.clip(rgb,0,255).astype(np.uint8),alpha]),"RGBA")

def panels(path, cols, expect):
    im = key_magenta(Image.open(os.path.join(ROOT,path)))
    mask = np.asarray(im)[:,:,3]>40
    lab,n = ndimage.label(mask); comps=[]
    for i,sl in enumerate(ndimage.find_objects(lab),1):
        area=int((lab[sl]==i).sum())
        if area<5000: continue
        ys,xs=np.where(lab[sl]==i)
        comps.append((sl,area,xs.mean()+sl[1].start,ys.mean()+sl[0].start))
    assert len(comps)==expect, f"{path}: {len(comps)} components, expected {expect}"
    rows = expect//cols
    comps.sort(key=lambda c:(int(c[3]//(im.height/rows)), int(c[2]//(im.width/cols))))
    arr=np.asarray(im).copy(); figs=[]
    for sl,area,cx,cy in comps:
        crop=arr[sl].copy()
        keep=ndimage.binary_dilation(lab[sl]>0,iterations=2)
        crop[~keep,3]=0; figs.append(Image.fromarray(crop,"RGBA"))
    return figs

def bbox_of(path):
    a=np.asarray(Image.open(path).convert("RGBA"))[:,:,3]
    ys,xs=np.where(a>10)
    return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]

def register(fig,tb):
    tx0,ty0,tx1,ty1=tb; tw,th=tx1-tx0+1,ty1-ty0+1
    a=np.asarray(fig)[:,:,3]; ys,xs=np.where(a>10)
    fig=fig.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    s=th/fig.height
    if fig.width*s>760: s=760/fig.width
    nw,nh=max(1,round(fig.width*s)),max(1,round(fig.height*s))
    fig=fig.resize((nw,nh),Image.LANCZOS)  # the single resample
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    x=round((tx0+tx1)/2-nw/2); y=ty0+(th-nh)//2
    canvas.alpha_composite(fig,(x,y))
    return canvas,[x,y,x+nw-1,y+nh-1]

def main():
    mp=os.path.join(ROOT,"assets/cells354/manifest.json")
    man=json.load(open(mp))  # fresh read; only +45/+60 transform entries touched
    by={(c["yaw_deg"],c["pitch_deg"]):c for c in man["cells"]}
    report={"lane":"unique-finish-top","installed":[],"rejected":[],"skipped_not_transform":[]}
    hashes={}
    for name,(sheet,yaws,pitch,cols) in SHEETS.items():
        figs=panels(sheet,cols,len(yaws))
        for panel,yaw in enumerate(yaws):
            if (yaw,pitch) in REJECT:
                report["rejected"].append({"yaw":yaw,"pitch":pitch,"sheet":sheet,"panel":panel,
                                           "reason":REJECT[(yaw,pitch)]})
                continue
            cell=by[(yaw,pitch)]
            if "unique_finish_top" in cell:
                continue  # idempotent re-run guard
            if not cell["type"].startswith("transform"):
                report["skipped_not_transform"].append({"id":cell["id"],"type":cell["type"]})
                continue
            dest=os.path.join(ROOT,cell["file"])
            arch=os.path.join(ROOT,ARCH,os.path.basename(cell["file"]))
            os.makedirs(os.path.dirname(arch),exist_ok=True)
            if not os.path.exists(arch): shutil.copy2(dest,arch)
            tb=bbox_of(arch)
            img,placed=register(figs[panel],tb)
            a=np.asarray(img).astype(int)
            mag=int(((a[:,:,3]>200)&(a[:,:,0]>200)&(a[:,:,1]<80)&(a[:,:,2]>200)).sum())
            halo=int(((a[:,:,3]>10)&(a[:,:,3]<240)&(a[:,:,:3].sum(axis=2)<90)).sum())
            opaque=max(1,int((a[:,:,3]>200).sum()))
            img.save(dest)
            sha=hashlib.sha256(open(dest,"rb").read()).hexdigest()
            hashes.setdefault(sha,[]).append(cell["id"])
            cell["previous_type"]=cell["type"]; cell["type"]="generated-drawn-unique"
            cell["source"]=(f"image-model generated UNIQUE drawn cell Dec22 lane unique-finish-top, identity-locked to "
                f"assets/master/MASTER-figure-front-nopupils-native.png + anchor cell, sheet {sheet} panel {panel}, "
                f"magenta #FF00FF keyed clean alpha, registered 800x1200 to prior transform bbox {tb}, one resample; "
                f"all-white NO pupils, purple cowl/white suit/black cape, stern closed mouth muted tan-rose lips")
            cell["default_eyes"]="all-white NO PUPILS"
            cell["unique_finish_top"]={"sheet":sheet,"panel":panel,"placed_bbox":placed,"target_bbox":tb,
                "archived_transform":os.path.relpath(arch,ROOT),"opaque_magenta_px":mag,
                "halo_pct":round(100*halo/opaque,3),"sha256":sha}
            report["installed"].append({"id":cell["id"],"yaw":yaw,"pitch":pitch,"sheet":sheet,"panel":panel,
                "placed_bbox":placed,"target_bbox":tb,"opaque_magenta_px":mag,
                "halo_pct":round(100*halo/opaque,3),"sha256":sha})
    report["duplicate_hashes"]={k:v for k,v in hashes.items() if len(v)>1}
    # re-read counts from cells (parallel lanes may have moved other rows;
    # this manifest object was read fresh at start and only our rows changed)
    man["counts"]=dict(Counter(c["type"] for c in man["cells"]))
    rows={p:[c for c in man["cells"] if c["pitch_deg"]==p] for p in (45,60)}
    summary={f"p+{p}":dict(Counter(c["type"] for c in rows[p])) for p in (45,60)}
    report["row_counts"]=summary
    man["unique_finish_top_dec22"]={"lane":"unique-finish-top","pitch_rows":[45,60],
        "installed":len(report["installed"]),"rejected":report["rejected"],
        "row_counts":summary,
        "note":"Finish batch: p+45 owed 28 + p+60 owed 16 transform cells; 44 panels drawn "
               "(4 sheets 14+14+8+8), installed per report, y56.25 p+45 rejected round oval eye lens "
               "redraw owed. Pre-existing source-art/generated-drawn-key/unique cells kept, not overwritten. "
               "Angle/pitch accuracy approximate (p+45 sheet B pitch reads shallower than nominal; "
               "some yaw compressed). Owner verdict pending. — Muse Cape"}
    json.dump(man,open(mp,"w"),indent=1)
    # row proof sheets 32 each
    os.makedirs(os.path.join(ROOT,"proof/sheets354-unique"),exist_ok=True)
    tag={"generated-drawn-unique":"UNI","generated-drawn-key":"GEN","source-art":"SRC"}
    for pitch in (45,60):
        row=sorted(rows[pitch],key=lambda c:c["yaw_deg"])
        assert len(row)==32
        W,H=8*260,4*430
        sheet_img=Image.new("RGB",(W,H),(24,24,24)); d=ImageDraw.Draw(sheet_img)
        for i,c in enumerate(row):
            x,y=(i%8)*260,(i//8)*430
            im=Image.open(os.path.join(ROOT,c["file"])).convert("RGBA"); im.thumbnail((250,395))
            sheet_img.paste(im,(x+(260-im.width)//2,y+28),im)
            t=tag.get(c["type"],"REJ" if (c["yaw_deg"],pitch) in REJECT else "TRF")
            d.text((x+6,y+6),f"y{c['yaw_deg']} p+{pitch} {t}",
                   fill=(255,255,0) if t not in ("TRF","REJ") else (255,120,120))
        out=os.path.join(ROOT,f"proof/sheets354-unique/p+{pitch}.png"); sheet_img.save(out)
        json.dump({"sources":["assets/cells354/cells/","assets/master/MASTER-figure-front-nopupils-native.png"],
                   "resamples":1,"lane":"unique-finish-top",
                   "note":f"row p+{pitch} 32 yaw; UNI=generated-drawn-unique, GEN/SRC pre-existing unique, "
                          f"REJ rejected panel transform kept (redraw owed), TRF transform still owed. — Muse Cape"},
                  open(out+".gate.json","w"),indent=1)
        print("sheet",out,sheet_img.size)
    json.dump(report,open(os.path.join(ROOT,GEN,"install-report.json"),"w"),indent=1)
    print("installed",len(report["installed"]),"rejected",report["rejected"],
          "skipped",report["skipped_not_transform"],"dup",report["duplicate_hashes"])
    print("counts",man["counts"]); print("rows",summary)
    if report["installed"]:
        print("magenta max",max(r["opaque_magenta_px"] for r in report["installed"]),
              "halo max%",max(r["halo_pct"] for r in report["installed"]))

if __name__=="__main__": main()
