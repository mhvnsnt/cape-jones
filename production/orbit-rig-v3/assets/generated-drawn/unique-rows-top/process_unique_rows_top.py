#!/usr/bin/env python3
"""Lane unique-rows-top Dec22: magenta-key generated sheets, register panels
800x1200 to prior transform cell bbox, archive replaced, manifest provenance
generated-drawn-unique, row proof sheets. One resample per installed cell.
Rejected: y303.75 p+75 oversized oval eye lens (identity drift), not installed.
— Muse Cape (lane unique-rows-top)"""
import json, os, shutil, hashlib
from collections import Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GEN = "assets/generated-drawn/unique-rows-top"
SHEETS = {
 "p75-a": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-791f6c80-ec03-409c-a835-89c562be9531.webp",
           [11.25,22.5,33.75,56.25,67.5,78.75,101.25,112.5], 75),
 "p75-b": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-f516c9b7-5f1f-4c0c-83eb-706b6ac68757.webp",
           [123.75,146.25,157.5,168.75,191.25,202.5,213.75,236.25], 75),
 "p75-c": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-980ec696-7568-445c-b309-df8b87a042a8.webp",
           [247.5,258.75,281.25,292.5,303.75,326.25,337.5,348.75], 75),
 "p60-a": (f"{GEN}/media-generation-create-one-animation-turnaroun-0-0b7b799f-6aec-4861-9a6c-a1eab816fec5.webp",
           [11.25,22.5,33.75,56.25,67.5,78.75,101.25,112.5], 60),
}
REJECT = {(303.75,75): "oversized oval eye lens, identity drift"}

def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r,g,b = a[:,:,0],a[:,:,1],a[:,:,2]
    m = np.minimum(r,b)-g
    alpha = (np.clip((150-m)/90.0,0,1)*255).astype(np.uint8)
    rgb = a.copy(); semi=(alpha>0)&(alpha<255)
    for ch in (0,2):
        rgb[:,:,ch]=np.where(semi,np.minimum(rgb[:,:,ch],g+60),rgb[:,:,ch])
    return Image.fromarray(np.dstack([np.clip(rgb,0,255).astype(np.uint8),alpha]),"RGBA")

def panels(path):
    im = key_magenta(Image.open(os.path.join(ROOT,path)))
    mask = np.asarray(im)[:,:,3]>40
    lab,n = ndimage.label(mask); comps=[]
    for i,sl in enumerate(ndimage.find_objects(lab),1):
        area=int((lab[sl]==i).sum())
        if area<5000: continue
        ys,xs=np.where(lab[sl]==i)
        comps.append((sl,area,xs.mean()+sl[1].start,ys.mean()+sl[0].start))
    assert len(comps)==8, f"{path}: {len(comps)} components {[c[1] for c in comps]}"
    comps.sort(key=lambda c:(int(c[3]//720),int(c[2]//640)))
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
    fig=fig.resize((nw,nh),Image.LANCZOS)
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    x=round((tx0+tx1)/2-nw/2); y=ty0+(th-nh)//2
    canvas.alpha_composite(fig,(x,y))
    return canvas,[x,y,x+nw-1,y+nh-1]

def main():
    mp=os.path.join(ROOT,"assets/cells354/manifest.json")
    man=json.load(open(mp))
    by={(c["yaw_deg"],c["pitch_deg"]):c for c in man["cells"]}
    report={"installed":[],"rejected":[],"lane":"unique-rows-top"}
    for name,(sheet,yaws,pitch) in SHEETS.items():
        figs=panels(sheet)
        for panel,yaw in enumerate(yaws):
            if (yaw,pitch) in REJECT:
                report["rejected"].append({"yaw":yaw,"pitch":pitch,"sheet":sheet,"panel":panel,"reason":REJECT[(yaw,pitch)]})
                continue
            cell=by[(yaw,pitch)]
            assert cell["type"].startswith("transform"), (yaw,pitch,cell["type"])
            dest=os.path.join(ROOT,cell["file"])
            arch=os.path.join(ROOT,"assets/superseded-do-not-use/transform-cells-unique-rows-top/cells354",os.path.basename(cell["file"]))
            os.makedirs(os.path.dirname(arch),exist_ok=True)
            if not os.path.exists(arch): shutil.copy2(dest,arch)
            tb=bbox_of(arch)
            img,placed=register(figs[panel],tb)
            # audits: opaque magenta px, halo
            a=np.asarray(img).astype(int)
            mag=int(((a[:,:,3]>200)&(a[:,:,0]>200)&(a[:,:,1]<80)&(a[:,:,2]>200)).sum())
            halo=int(((a[:,:,3]>10)&(a[:,:,3]<240)&(a[:,:,:3].sum(axis=2)<90)).sum())
            opaque=max(1,int((a[:,:,3]>200).sum()))
            img.save(dest)
            cell["previous_type"]=cell["type"]; cell["type"]="generated-drawn-unique"
            cell["source"]=(f"image-model generated UNIQUE drawn cell Dec22 lane unique-rows-top, identity-locked to "
                f"assets/master/MASTER-figure-front-nopupils-native.png + source/drawn anchor cells, sheet {sheet} panel {panel}, "
                f"magenta-keyed clean alpha, registered 800x1200 to prior transform bbox {tb}, one resample; "
                f"all-white NO pupils, purple hood/white suit/black cape, lip standard (stern closed mouth, muted tan-rose)")
            cell["default_eyes"]="all-white NO PUPILS"
            cell["unique_rows_top"]={"sheet":sheet,"panel":panel,"placed_bbox":placed,"target_bbox":tb,
                "archived_transform":os.path.relpath(arch,ROOT),"opaque_magenta_px":mag,
                "halo_pct":round(100*halo/opaque,3),
                "sha256":hashlib.sha256(open(dest,"rb").read()).hexdigest()}
            report["installed"].append({"yaw":yaw,"pitch":pitch,"sheet":sheet,"panel":panel,
                "placed_bbox":placed,"target_bbox":tb,"opaque_magenta_px":mag,"halo_pct":round(100*halo/opaque,3)})
    man["counts"]=dict(Counter(c["type"] for c in man["cells"]))
    man["unique_rows_top"]={"lane":"unique-rows-top","installed":len(report["installed"]),
        "rejected":report["rejected"],
        "note":"Batch1: p+75 owed 24 (23 installed, y303.75 rejected eye lens), p+60 first 8 owed installed. "
               "Existing source-art/generated-drawn-key cells in rows kept, not overwritten. "
               "OWED: p+75 y303.75 redraw, p+60 remaining 16, p+45 28 transform cells. Angle accuracy approximate (~10-20deg drift some panels). — Muse Cape"}
    json.dump(man,open(mp,"w"),indent=1)
    # row proof sheets 32 each
    os.makedirs(os.path.join(ROOT,"proof/sheets354-unique"),exist_ok=True)
    tag={"generated-drawn-unique":"UNI","generated-drawn-key":"GEN","source-art":"SRC"}
    for pitch in (75,60,45):
        row=[c for c in man["cells"] if c["pitch_deg"]==pitch]
        row.sort(key=lambda c:c["yaw_deg"])
        W,H=8*260,4*430
        sheet=Image.new("RGB",(W,H),(24,24,24)); d=ImageDraw.Draw(sheet)
        for i,c in enumerate(row):
            x,y=(i%8)*260,(i//8)*430
            im=Image.open(os.path.join(ROOT,c["file"])).convert("RGBA"); im.thumbnail((250,395))
            sheet.paste(im,(x+(260-im.width)//2,y+28),im)
            t=tag.get(c["type"],"TRF")
            d.text((x+6,y+6),f"y{c['yaw_deg']} p+{pitch} {t}",fill=(255,255,0) if t!="TRF" else (255,120,120))
        out=os.path.join(ROOT,f"proof/sheets354-unique/p+{pitch}.png"); sheet.save(out)
        json.dump({"sources":["assets/cells354/cells/","assets/master/MASTER-figure-front-nopupils-native.png"],
                   "resamples":1,"lane":"unique-rows-top",
                   "note":f"row p+{pitch} 32 yaw; UNI=generated-drawn-unique this lane, GEN/SRC pre-existing unique, TRF transform still owed. — Muse Cape"},
                  open(out+".gate.json","w"),indent=1)
    json.dump(report,open(os.path.join(ROOT,GEN,"install-report.json"),"w"),indent=1)
    print("installed",len(report["installed"]),"rejected",report["rejected"])
    print("counts",man["counts"])
    for p in (75,60,45):
        print(p,dict(Counter(c["type"] for c in man["cells"] if c["pitch_deg"]==p)))
    print("magenta max",max(r["opaque_magenta_px"] for r in report["installed"]),
          "halo max%",max(r["halo_pct"] for r in report["installed"]))

if __name__=="__main__": main()
