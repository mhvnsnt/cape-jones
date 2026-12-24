#!/usr/bin/env python3
"""Integrate drawn batches of 3 (final batch may be partial, e.g. 2) into clean sheet sequence. — Muse Cape
Usage: integrate_clean.py start_count batch_spec.json
batch_spec: [{"after":"y180 p+60","cells":[["y191.25 p+60","assets/...png"],...]}, ...]
Each batch -> clean-(n+3)-sheet.png + manifest, NEW labels only latest batch.
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFilter
ROOT="/home/hatch/workspace/cape-jones-rig/"
start=int(sys.argv[1]); batches=json.load(open(sys.argv[2]))
man=json.load(open(ROOT+f"proof/clean-{start}-manifest.json"))
entries=[{"label":e["label"].replace(" NEW",""),"file":e["file"]} for e in man]
n=start
for b in batches:
    for label,f in b["cells"]:
        assert os.path.exists(ROOT+f), f
    idx=next(i for i,e in enumerate(entries) if e["label"]==b["after"])
    new=[{"label":l+" NEW","file":f} for l,f in b["cells"]]
    entries=entries[:idx+1]+new+entries[idx+1:]
    # strip NEW from earlier, keep latest: earlier entries already stripped at load only;
    # strip all then re-add latest
    latest={l for l,_ in b["cells"]}
    for e in entries:
        base=e["label"].replace(" NEW","")
        e["label"]=base+(" NEW" if base in latest else "")
    for i,e in enumerate(entries):
        entries[i]={"n":i+1,"label":e["label"],"file":e["file"]}
    n+=len(b["cells"])  # partial final batch support (p+45 row: 32 = 10x3+2), Dec23 — Muse Cape
    assert len(entries)==n,(len(entries),n)
    json.dump(entries,open(ROOT+f"proof/clean-{n}-manifest.json","w"),indent=1)
    cols,cw,ch=8,220,330; rows=(len(entries)+cols-1)//cols
    sheet=Image.new("RGB",(cols*cw,rows*ch),(40,40,50)); d=ImageDraw.Draw(sheet)
    for i,e in enumerate(entries):
        im=Image.open(ROOT+e["file"]).convert("RGBA"); im.thumbnail((cw-10,ch-30))
        x,y=(i%cols)*cw,(i//cols)*ch
        sheet.paste(im,(x+(cw-im.width)//2,y+25),im)
        d.text((x+5,y+5),f"{e['n']} {e['label']}",fill=(255,255,0) if "NEW" in e["label"] else (255,255,255))
    sheet=sheet.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
    p=ROOT+f"proof/clean-{n}-sheet.png"; sheet.save(p)
    json.dump({"sources":[e["file"] for e in entries],"resamples":1,"signed":"— Muse Cape"},open(p+".gate.json","w"),indent=1)
    print(n,p)
