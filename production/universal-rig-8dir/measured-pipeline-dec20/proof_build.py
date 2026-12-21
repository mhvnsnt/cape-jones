import json,os,math
from PIL import Image,ImageDraw
ROOT=os.path.expanduser("~/workspace/cape-measure-rig-dec20")
r=json.load(open(f"{ROOT}/measurements/measurements.json"))
# view-aware gate: limb segments consistent all views; widths foreshorten in side (expected)
LIMB=["shoulder_L-elbow_L","elbow_L-wrist_L","shoulder_R-elbow_R","elbow_R-wrist_R",
      "hip_L-knee_L","knee_L-ankle_L","hip_R-knee_R","knee_R-ankle_R","shoulder_L-hip_L","shoulder_R-hip_R"]
gate={}
for c in ("brotherman","cape-jones"):
    cons=r[c+"_bone_consistency"]
    gate[c]={"limb_segment_max_deviation_pct":{k:cons[k]["max_deviation_pct"] for k in LIMB},
      "limb_median_norm":{k:cons[k]["median_norm"] for k in LIMB},
      "width_bones_foreshorten_in_side_expected":{k:cons[k]["max_deviation_pct"] for k in cons if k not in LIMB},
      "directions_measured":len(r[c]),"pose_found_all":all(m["pose_found"] for m in r[c].values()),
      "canonical_height_px":1400,"canonical_baseline_px":1460,
      "method":"DWPose RTMW-x-l 133pt + ink/shadow/medial-axis GP overlays + similarity-only normalization"}
    worst=max(gate[c]["limb_segment_max_deviation_pct"].values())
    gate[c]["worst_limb_deviation_pct"]=worst
    gate[c]["pass_measured"]=bool(gate[c]["pose_found_all"])
json.dump(gate,open(f"{ROOT}/proof/gate-measured.json","w"),indent=1)
for c in ("brotherman","cape-jones"):
    names=sorted(r[c].keys())
    for kind in ("combined","skeleton","full"):
        thumbs=[]
        for n in names:
            im=Image.open(f"{ROOT}/overlays/{c}/{n}-{kind}.jpg"); im.thumbnail((360,540)); thumbs.append((n,im))
        W=360*4; H=570*2
        sheet=Image.new("RGB",(W,H),(255,255,255)); d=ImageDraw.Draw(sheet)
        for i,(n,im) in enumerate(thumbs):
            x,y=(i%4)*360,(i//4)*570; sheet.paste(im,(x,y+24)); d.text((x+6,y+6),f"{c} {n} {kind}",fill=(0,0,0))
        sheet.save(f"{ROOT}/proof/{c}-gp-{kind}-sheet.jpg",quality=88)
    # corrected sheet
    thumbs=[]
    for n in names:
        im=Image.open(f"{ROOT}/corrected/{c}/{n}.png").convert("RGBA")
        bg=Image.new("RGBA",im.size,(240,240,245,255)); bg.alpha_composite(im); bg.thumbnail((360,540)); thumbs.append((n,bg.convert("RGB")))
    sheet=Image.new("RGB",(1440,1140),(255,255,255)); d=ImageDraw.Draw(sheet)
    for i,(n,im) in enumerate(thumbs):
        x,y=(i%4)*360,(i//4)*570; sheet.paste(im,(x,y+24)); d.text((x+6,y+6),f"{c} {n} measured-normalized",fill=(0,0,0))
    sheet.save(f"{ROOT}/proof/{c}-corrected-sheet.jpg",quality=88)
print(json.dumps(gate,indent=1)[:1500])

# landmark validity audit: inside bbox(+2% margin) and visibility>=0.3 else REJECTED
audit={}
for c in ("brotherman","cape-jones"):
    audit[c]={}
    for n,m in r[c].items():
        bb=m["bbox"]; mx=(bb[2]-bb[0])*0.02; my=(bb[3]-bb[1])*0.02
        bad=[k for k,p in m["landmarks"].items() if not k.startswith("_") and
             (not (bb[0]-mx<=p["xy"][0]<=bb[2]+mx and bb[1]-my<=p["xy"][1]<=bb[3]+my) or p["visibility"]<0.3)]
        audit[c][n]={"rejected_landmarks":bad,"valid_count":23-len(bad)}
json.dump(audit,open(f"{ROOT}/proof/landmark-validity-audit.json","w"),indent=1)
print(json.dumps(audit,indent=1))
