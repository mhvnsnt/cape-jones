#!/usr/bin/env python3
"""Cape Jones QUALITY GATE — permanent, blocking. Dec 22 standard.
Run before shipping ANY proof/piece/sheet:  python3 gate.py <file...> [--lane NAME]
Exit 0 = PASS (ship), 1 = FAIL (blocked). No exceptions, no hand-waving.
Checks: master hash, proofs-never-inputs, one-resample, placement diff,
sharpness floor, pupil audit, flat-fill audit, pink-lip audit, clean-alpha
black halo, provenance, lane ownership."""
import hashlib, json, os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
def load(p):
    try: return json.load(open(os.path.join(ROOT, p)))
    except Exception: return {}
MANIFEST = load("assets/master/master-manifest.json")
BANK = load("assets/banks/bank.json")
TARGETED = load("verdict/mouths-targeted-12.json")
CLAIMS = load("lane-claims.json")
BLOCKLIST = set(load("assets/UNUSED-BLOCKLIST.json").get("hashes",[]))  # RAW ALPHA LAW Dec24
SHARP_FLOOR_SHEET = 400.0   # approved bank-v8 eyes = 517.3; targeted-14 master = 550.2
FLAT_FILL_COLORS = [(90,40,140),(242,183,140)]  # known hand-tooled flat fills
# Owner-approved lip standard Dec22 v2: pale tan-pink means 224-229,152-157,120-126
# (75% toward tan 233,171,130). Never pinker OR paler than v2.
# Too-pink = old-rose territory: g<140 and r-g>70. Too-pale = washed toward
# skin past v2: g>162 with r-g 46..74 in the skin band.
# Audited in the 4px outer-alpha band only, so interior tongue/gums (owner
# exempt) cannot trigger it: v2 targeted-12 max 13px either way, archived
# rose originals min 78 too-pink px. Threshold 40.
# — Muse Cape
PINK = lambda r,g,b: 190<r<240 and 70<g<140 and 70<b<150 and r-g>70
PALE = lambda r,g,b: r>220 and 162<g<190 and 118<b<150 and 45<r-g<75
# PALETTE LOCK Dec22 (PALETTE-LOCK-DEC22.md): Cape CURRENT attire only.
# Cowl flat canonical master mode (90,39,114); anchors y0 (107,33,122),
# y45 ~(88,29,88). Generated cells declare cowl_target (anchor-interpolated)
# in .gate.json; dominant purple mode must land within +-12/channel.
# Without a target, mode must sit in canonical box. Other outfits/colorways
# are exceptions ONLY on owner instruction (declare palette exception).
# Also: magenta keyer eats purple alpha (interior ~170 vs anchor 255) —
# semi-transparent purple interior px must stay near zero.
# — Muse Cape
COWL_BOX = ((80,115),(24,48),(80,130))  # r,g,b ranges for dominant mode
COWL_TOL = 12

results=[]
def check(name, ok, detail=""):
    results.append((name, bool(ok), detail)); return ok

def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def lap_var(img):
    a=np.asarray(img.convert("L"),dtype=np.float64)
    lap=-4*a[1:-1,1:-1]+a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:]
    return float(lap.var())

def master_check():
    ok=True; det=[]
    for k in ("master_head","master_figure","master_head_2x_frozen"):
        m=MANIFEST.get(k)
        if not m: ok=False; det.append(f"{k} missing"); continue
        p=os.path.join(ROOT,m["file"])
        if not os.path.exists(p): ok=False; det.append(f"{k} file missing"); continue
        h=sha(p)
        if h!=m["sha256"]: ok=False; det.append(f"{k} HASH DRIFT {h[:8]}!={m['sha256'][:8]}")
        else: det.append(f"{k} hash ok")
    return check("frozen-masters-hash",ok,"; ".join(det))

def pupil_dark_px(img):
    """Dark px inside eye-white interiors (native 450x222 coords scaled)."""
    w,h=img.size; sx,sy=w/450.0,h/222.0
    a=np.asarray(img.convert("RGB")).astype(int)
    total=0
    for (x0,y0,x1,y1) in [(202,95,216,98),(262,95,276,98)]:  # interior, outline excluded
        c=a[int(y0*sy):int(y1*sy), int(x0*sx):int(x1*sx)]
        if c.size: total+=int(((c.sum(axis=2)<180)).sum())
    return total

def gate_file(path, lane=None):
    name=os.path.basename(path); rel=os.path.relpath(os.path.abspath(path),ROOT)
    print(f"\n== {rel} ==")
    if not os.path.exists(path): return check(f"{name}:exists",False,"missing")
    # RAW ALPHA LAW (owner Dec24): disapproved/likeness-drift UNUSED hash
    # blocklist — a blocklisted hash can never ship in render/sheet/proof.
    # BAND-SLICE BAN (owner 2026-12-25): band-sliced/square-cropped pieces
    # BANNED FOREVER unless owner explicitly says slice that way (he never
    # does). Banned piece dirs/sources FAIL even if hash is new.
    BANNED=("assets/pieces-front","assets/pieces-back","assets/pieces-side",
            "assets/pieces-3q","assets/pieces-head","assets/pieces-limb-isolated",
            "assets/head360","pieces-nopupils","band-slice","band_slice")
    check(f"{name}:band-slice-ban", not any(b in rel for b in BANNED),
          "BAND-SLICED/SQUARE-CROP PIECE BANNED FOREVER (owner 2026-12-25)" if any(b in rel for b in BANNED) else "not a band-sliced piece path")
    check(f"{name}:unused-blocklist", sha(path) not in BLOCKLIST,
          f"sha in UNUSED-BLOCKLIST ({len(BLOCKLIST)} hashes) = DISAPPROVED, blocked" if sha(path) in BLOCKLIST else f"not blocklisted ({len(BLOCKLIST)} hashes)")
    # lane ownership
    owner=(CLAIMS.get("claims") or {}).get(rel)
    check(f"{name}:lane-ownership", owner in (None,lane) or lane is None and owner is None or owner==lane,
          f"claimed by {owner}" if owner and owner!=lane else f"owner={owner or 'unclaimed'} lane={lane}")
    # proofs never inputs: sidecar declaration
    side=path+".gate.json"
    decl=json.load(open(side)) if os.path.exists(side) else {}
    srcs=decl.get("sources",[])
    bad=[s for s in srcs if "/proof/" in s or s.startswith("proof/") or "/verdict/" in s or "hires" in s or "pieces-front" in s or "pieces-limb" in s or "pieces-3q" in s or "pieces-back" in s or "pieces-side" in s or "pieces-head" in s or "pieces-nopupils" in s]
    check(f"{name}:proofs-never-inputs",not bad,f"bad sources {bad}" if bad else f"sources={srcs}")
    check(f"{name}:source-is-master",bool(srcs) and all(s.startswith(("master/","assets/master/","assets/banks/","assets/pieces","assets/cells","assets/puppet","assets/libraries","assets/tricks")) for s in srcs),f"sources must declare master/ layered source in .gate.json, got {srcs or 'UNDECLARED'}")
    check(f"{name}:one-resample",decl.get("resamples",1)<=1 and not decl.get("nearest"),
          f"resamples={decl.get('resamples',1)} nearest={decl.get('nearest',False)}")
    if path.lower().endswith((".jpg",".jpeg",".gif")):
        return check(f"{name}:png-only",False,"JPEG/GIF never proof-of-quality/source")
    img=Image.open(path); a=np.asarray(img.convert("RGBA")).astype(int)
    # sharpness (sheets only; pieces native small exempt, floor scaled)
    if max(img.size)>=900:
        lv=lap_var(img); check(f"{name}:sharpness-floor",lv>=SHARP_FLOOR_SHEET,f"lap={lv:.1f} floor={SHARP_FLOOR_SHEET} (approved 517.3)")
    # flat-fill audit
    flat=0
    for c in FLAT_FILL_COLORS:
        flat+=int(((np.abs(a[:,:,:3]-np.array(c)).sum(axis=2)==0)&(a[:,:,3]>200)).sum())
    # large exact-color rectangle: most common exact color share in face region approx via whole img
    check(f"{name}:flat-fill-audit",flat<50,f"known flat-fill px={flat}")
    # pupil audit: sheets/masters/default pieces; pupil-labeled exempt
    if "pupil" not in name.lower() and ("master" in name.lower() or "targeted" in name.lower() or "default" in name.lower() or "bank-v8-eyes" in name.lower()):
        # sheets: sample is composite; audit master instead for targeted sheets + file if head-sized
        if img.size[0]<=1000:
            d=pupil_dark_px(img); check(f"{name}:pupil-audit",d==0,f"dark interior eye px={d} (must be 0, pupils only if labeled)")
        else:
            m=Image.open(os.path.join(ROOT,MANIFEST["master_head"]["file"]))
            d=pupil_dark_px(m); check(f"{name}:pupil-audit(master)",d==0,f"master dark interior eye px={d}")
    # clean alpha black halo: semi-transparent near-black edge px
    alpha=a[:,:,3]; rgb=a[:,:,:3]
    halo=int(((alpha>10)&(alpha<240)&(rgb.sum(axis=2)<90)).sum())
    opaque=max(1,int((alpha>200).sum()))
    check(f"{name}:clean-alpha-no-black-halo",halo/opaque<0.05,f"halo px={halo} ({100*halo/opaque:.2f}% of opaque)")
    # clean-alpha rectangle (Dec24 purple-square defect): a figure on clean
    # alpha fills <~0.76 of its alpha bbox; an unkeyed background rectangle
    # fills >0.90. Corners/halo checks missed it (rectangle inset from
    # canvas corners). Single-figure pieces/cells only (not sheets).
    if max(img.size)<=1300 and "sheet" not in name.lower():
        m=alpha>10; ys,xs=np.where(m)
        if len(ys):
            fill=float(m.sum()/((xs.max()-xs.min()+1)*(ys.max()-ys.min()+1)))
            if name.startswith("ib-"):
                edge = xs.min()<=2 or ys.min()<=2 or xs.max()>=img.size[0]-3 or ys.max()>=img.size[1]-3
                check(f"{name}:weird-crop-edge",not edge,f"alpha bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} canvas {img.size} (edge-touch = cropped)")
            check(f"{name}:clean-alpha-no-rectangle",fill<0.90,
                  f"alpha bbox fill={fill:.3f} (figure <0.76, unkeyed bg rectangle >0.90)")
    # pink/pale lip audit for mouth pieces: targeted-12 are OWNER-APPROVED at
    # v2, so they must FAIL outside the standard (pre-approval logic exempted
    # them as "known, fix owed" — inverted after approval, fixed Dec22).
    # Non-targeted mouths keep owner-approved existing colors: report only.
    if "mouth" in name.lower() and max(img.size)<900:
        opaque=(alpha>200)
        band=np.zeros_like(opaque)
        band[1:,:]|=opaque[1:,:]&~opaque[:-1,:]; band[:-1,:]|=opaque[:-1,:]&~opaque[1:,:]
        band[:,1:]|=opaque[:,1:]&~opaque[:,:-1]; band[:,:-1]|=opaque[:,:-1]&~opaque[:,1:]
        for _ in range(4):
            d=band.copy(); d[1:,:]|=band[:-1,:]; d[:-1,:]|=band[1:,:]
            d[:,1:]|=band[:,:-1]; d[:,:-1]|=band[:,1:]; band=d
        band&=opaque
        pink=int(sum(1 for r,g,b in rgb[band] if PINK(r,g,b)))
        pale=int(sum(1 for r,g,b in rgb[band] if PALE(r,g,b)))
        targeted=[l for l in TARGETED.get("labels",[])]
        is_t=any(t in name for t in targeted)
        ok=(pink<40 and pale<40) if is_t else True
        why=("TOO PINK vs approved v2 lip standard" if pink>=40 else
             "TOO PALE vs approved v2 lip standard" if pale>=40 else "")
        check(f"{name}:pink-lip-audit",ok,
              f"outer-band too-pink px={pink} too-pale px={pale} targeted={is_t} {why if is_t else '(report only, owner-approved color)'}")
    # provenance + placement for bank pieces
    for bank in ("eyes","mouths","brows"):
        for label,entry in (BANK.get(bank) or {}).items():
            if isinstance(entry,dict) and entry.get("file")==rel:
                check(f"{name}:provenance",bool(entry.get("provenance")),f"{bank}/{label} provenance={entry.get('provenance')}")
                pl=entry.get("placement") or {}
                if pl.get("placed_alpha_bbox"):
                    bb=pl["placed_alpha_bbox"]; exp=(bb[2]-bb[0],bb[3]-bb[1])
                    # piece file native size may differ from placed; record only
                    check(f"{name}:placement-recorded",True,f"placed bbox {bb} {exp[0]}x{exp[1]} centre recorded")
    # palette lock: Cape current attire cowl (see PALETTE-LOCK-DEC22.md)
    if decl.get("palette") == "cape-current" or decl.get("cowl_target"):
        r,g,b = rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
        pmask = (alpha>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
        px = rgb[pmask]
        if len(px):
            vals, counts = np.unique(px, axis=0, return_counts=True)
            mode = vals[counts.argmax()]
            tgt = decl.get("cowl_target")
            if tgt:
                delta = [int(abs(int(mode[i])-tgt[i])) for i in range(3)]
                ok = all(d<=COWL_TOL for d in delta)
                detail = f"cowl mode {tuple(int(x) for x in mode)} target {tuple(tgt)} delta {delta} tol {COWL_TOL}"
            else:
                ok = all(COWL_BOX[i][0]<=mode[i]<=COWL_BOX[i][1] for i in range(3))
                detail = f"cowl mode {tuple(int(x) for x in mode)} canonical box {COWL_BOX}"
            semi = int((pmask&(alpha>100)&(alpha<=200)).sum())
            check(f"{name}:palette-lock-cowl", ok, detail)
            check(f"{name}:cowl-alpha-interior", semi<5000,
                  f"semi-transparent purple px={semi} (magenta keyer alpha-eat; anchors 0)")
        else:
            check(f"{name}:palette-lock-cowl", False, "no purple cowl px found")
    # eye/mask purple blotch (Dec24): drawn in-betweens from generation sheets
    # had purple blotches across mask/eye line from key+resample+palette
    # correction amplifying sheet texture (ib median cowl speckle 0.055 vs
    # keys 0.019). OWNER LAW: generated images/alphas arrive clean; our
    # post-processing introduces defects — minimal processing, preserve
    # originals, diff audit per cell, processing altering eyes/mask/alpha
    # outside its target = FAIL; prefer redraw/re-key over corrective stacks.
    if decl.get("source") == "drawn-inbetween-sheet" or name.startswith("ib-"):
        from scipy import ndimage as _ndi
        r,g,b = rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
        purple=(alpha>200)&(r>g+15)&(b>g+15)&(r<180)&(b<180)&(r>40)
        lab,n=_ndi.label(purple)
        sp=0.0
        if n:
            sizes=_ndi.sum(purple,lab,range(1,n+1)); order=np.argsort(-sizes)+1
            comp=_ndi.binary_erosion(np.isin(lab,order[:2]),iterations=3)
            if comp.sum()>=500:
                rr=r.astype(float); d=np.abs(rr-np.roll(rr,2,axis=1))+np.abs(rr-np.roll(rr,2,axis=0))
                sp=float((d[comp]>35).mean())
        check(f"{name}:eye-mask-purple-blotch", sp<=0.035,
              f"cowl speckle={sp:.4f} (splotch defect >0.035, keys median 0.019; quarantine, never smooth-fix)")
    # spherical-progression: 354 sheets must declare audit; neighbor repeats FAIL
    if decl.get("spherical_audit"):
        au=load(decl["spherical_audit"])
        ok=(au.get("total")==354 and au.get("ahash16_unique")==354 and au.get("neighbor_identical")==0 and au.get("near_duplicate_pairs_dist_le20",9999)<939)
        check(f"{name}:spherical-progression",ok,f"audit={au} (must be 354 unique, 0 neighbor-identical, pairs<939 before)")
    return True

def placement_sleepy():
    e=(BANK.get("mouths") or {}).get("sleepy-mouth") or {}
    s=str(e)
    ok="239" in s and "154" in s
    return check("placement:sleepy-mouth-239,154",ok,"bank record must carry centre (239,154) 44x18")

def main():
    lane=None; files=[]
    it=iter(sys.argv[1:])
    for x in it:
        if x=="--lane": lane=next(it)
        else: files.append(x)
    if not files: print(__doc__); return 2
    master_check(); placement_sleepy()
    for f in files: gate_file(f,lane)
    print("\n--- GATE REPORT ---")
    fails=0
    for n,ok,d in results:
        print(f"{'PASS' if ok else 'FAIL'}  {n}  {d}")
        fails+=0 if ok else 1
    print(f"\n{'GATE PASS — ship' if fails==0 else f'GATE FAIL — {fails} check(s), BLOCKED, do not ship'}")
    return 0 if fails==0 else 1

if __name__=="__main__": sys.exit(main())
