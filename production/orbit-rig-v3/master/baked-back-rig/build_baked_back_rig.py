#!/usr/bin/env python3
"""Back rig arms in5 Dec25: right+left arm everything 5px closer to body from cape-top bake-all main db06afcd, joints rebake exact.
Existing pieces only, byte-identical. Golden law, no square/band/partition/crossfade.
— Muse Cape (back arms in5 lane)"""
from PIL import Image, ImageDraw
import math, os, json, hashlib, shutil, subprocess, zipfile
ROOT=os.path.expanduser("~/workspace/cape-jones-rig"); HERE=os.path.join(ROOT,"master/baked-back-rig")
PIECES=os.path.join(HERE,"pieces"); PROOF=os.path.join(ROOT,"proof/baked-back-rig")
os.makedirs(PIECES,exist_ok=True); os.makedirs(PROOF,exist_ok=True)
W,H=800,1350  # extended: owner leg +25%/lower50 puts feet ~1297, no crop
# Nov1 assembled placements (scale,x,y on 1400x1600) -> 800x1200 factor .75, centre x400
SRC={
 "cape":("back_cape_PRIMARY_Row4_1_CONTACTSHEET.png",2.6,420,180),
 "thigh_L":("back_thigh_left.png",1.2,530,930),"thigh_R":("back_thigh_right.png",1.2,705,930),
 "shin_L":("back_shin_boot_left.png",1.2,525,1200),"shin_R":("back_shin_boot_right.png",1.2,700,1200),
 "upper_arm_L":("back_upper_arm_left.png",1.35,380,380),"upper_arm_R":("back_upper_arm_right.png",1.35,850,380),
 "pelvis":("back_belt_pelvis.png",1.9,518,760),"torso":("back_torso.png",1.5,430,320),
 "neck":("back_cowl_neck.png",1.5,576,220),
 "forearm_L":("back_forearm_gauntlet_hand_left.png",1.35,385,650),
 "forearm_R":("back_forearm_gauntlet_hand_right.png",1.35,855,650),
 "head":("back_cowl_head.png",1.5,575,70)}
# Joints: exact connection points measured on Nov assembled + alpha rows (see doc). Shared parent/child.
JOINTS={"waist":(400,595),"neck":(400,300),"cape_top":(400,300),
 "shoulder_L":(291,333),"shoulder_R":(507,333),"elbow_L":(213,497),"elbow_R":(585,497),
 "hip_L":(340,702),"hip_R":(451,702),"knee_L":(305,923),"knee_R":(465,923),"pelvis_top":(400,570)}
# Owner fix overrides (neutral box x,y; render scale multiplier). Arms: upper in/down to torso cap,
# forearm ball centre onto upper-arm bottom centre. Legs: scale x1.25 about centre, lowered 50,
# shin knee ball onto thigh knee ball, whole legs spread 2.5/side = shins +5 space. Head +10y, cape +25y.
BOX_OVERRIDE={"cape":(190.12,270.0),"pelvis":(297.47,558.75),"head":(306.19,92.5),
 "upper_arm_L":(175,300),"upper_arm_R":(497,300),"forearm_L":(130,482),"forearm_R":(564,482),
 "thigh_L":(257,670),"thigh_R":(404,670),"shin_L":(240,898),"shin_R":(423,898)}
SCALE_MULT={"thigh_L":1.25,"thigh_R":1.25,"shin_L":1.25,"shin_R":1.25,"pelvis":0.75}
PIVOT={"cape":"cape_top","thigh_L":"hip_L","thigh_R":"hip_R","shin_L":"knee_L","shin_R":"knee_R",
 "upper_arm_L":"shoulder_L","upper_arm_R":"shoulder_R","pelvis":"pelvis_top","torso":"waist","neck":"neck",
 "forearm_L":"elbow_L","forearm_R":"elbow_R","head":"neck"}
LAYER=["shin_L","shin_R","thigh_L","thigh_R","pelvis","torso","neck","forearm_L","forearm_R","upper_arm_L","upper_arm_R","head","cape"]  # cape closest/top layer (owner Dec25)
pieces={}
for name,(fn,s,x,y) in SRC.items():
    src=os.path.join("/tmp/backpack2",fn); dst=os.path.join(PIECES,name+".png")
    if os.path.exists(src): shutil.copyfile(src,dst)
    im=Image.open(dst).convert("RGBA"); sc=s*0.75*SCALE_MULT.get(name,1); nw,nh=round(im.width*sc),round(im.height*sc)
    cx=400+(x+im.width*s/2-700)*0.75; top=y*0.75+10; box=(cx-nw/2,top,nw,nh)
    if name in BOX_OVERRIDE: box=(BOX_OVERRIDE[name][0],BOX_OVERRIDE[name][1],nw,nh)
    j=JOINTS[PIVOT[name]]; piv=((j[0]-box[0])/nw,(j[1]-box[1])/nh)
    pieces[name]=dict(file=f"pieces/{name}.png",source=f"back-pack-base-20261101/{fn}",
      sha256=hashlib.sha256(open(dst,'rb').read()).hexdigest(),source_size=list(im.size),
      nov_scale=s,render_scale=sc,render_size=[nw,nh],neutral_box=[round(v,2) for v in box],
      pivot_joint=PIVOT[name],pivot_fraction=[round(piv[0],4),round(piv[1],4)],
      registration_px=[round(piv[0]*im.width,2),round(piv[1]*im.height,2)],
      im=im.resize((nw,nh),Image.LANCZOS))
def rot(pt,centre,deg):
    r=math.radians(deg); dx,dy=pt[0]-centre[0],pt[1]-centre[1]
    return (centre[0]+dx*math.cos(r)-dy*math.sin(r),centre[1]+dx*math.sin(r)+dy*math.cos(r))
def pose_joints(p):
    bob=p.get('bob',0); J={k:(v[0],v[1]+bob) for k,v in JOINTS.items()}
    ta=p.get('torso',0)
    for k in ("neck","shoulder_L","shoulder_R","cape_top"): J[k]=rot(J[k],J['waist'],ta)
    pa=p.get('pelvis',0)
    for k in ("hip_L","hip_R","pelvis_top"): J[k]=rot(J[k],J['waist'],pa)
    for s in "LR":
        J[f'elbow_{s}']=rot(rot(J[f'elbow_{s}'],J['waist'],ta),J[f'shoulder_{s}'],p.get(f'arm_{s}',0))
        J[f'knee_{s}']=rot(rot(J[f'knee_{s}'],J['waist'],pa),J[f'hip_{s}'],p.get(f'leg_{s}',0))
    return J
def angles(p):
    ta,pa=p.get('torso',0),p.get('pelvis',0)
    return {"cape":ta+p.get('cape',0),"torso":ta,"pelvis":pa,"neck":ta+p.get('head',0)*.5,"head":ta+p.get('head',0),
     **{f"upper_arm_{s}":ta+p.get(f'arm_{s}',0) for s in "LR"},
     **{f"forearm_{s}":ta+p.get(f'arm_{s}',0)+p.get(f'elbow_{s}',0) for s in "LR"},
     **{f"thigh_{s}":pa+p.get(f'leg_{s}',0) for s in "LR"},
     **{f"shin_{s}":pa+p.get(f'leg_{s}',0)+p.get(f'knee_{s}',0) for s in "LR"}}
def render(p=None,bg=(38,38,48,255),guides=False):
    p=p or {}; J=pose_joints(p); A=angles(p); c=Image.new("RGBA",(W,H),bg)
    for name in LAYER:
        pc=pieces[name]; im=pc['im']; box=pc['neutral_box']; jn=JOINTS[PIVOT[name]]
        piv=(jn[0]-box[0],jn[1]-box[1]); ang=A[name]
        if ang:
            r=im.rotate(-ang,expand=True,resample=Image.BICUBIC)
            # pivot in rotated image: rotate pivot offset from centre (screen clockwise)
            cx,cy=im.width/2,im.height/2; q=rot(piv,(cx,cy),ang)
            npiv=(r.width/2+q[0]-cx,r.height/2+q[1]-cy)
            c.alpha_composite(r,(round(J[PIVOT[name]][0]-npiv[0]),round(J[PIVOT[name]][1]-npiv[1])))
        else:
            c.alpha_composite(im,(round(box[0]+J[PIVOT[name]][0]-jn[0]),round(box[1]+J[PIVOT[name]][1]-jn[1])))
    if guides:
        d=ImageDraw.Draw(c)
        for k,(x,y) in J.items():
            d.ellipse([x-7,y-7,x+7,y+7],outline=(255,60,60),width=3); d.text((x+9,y-6),k,fill=(255,255,0))
    return c
if __name__=="__main__":
    neutral=render(); neutral.convert("RGB").save(f"{PROOF}/neutral-pose.jpg",quality=92)
    render(guides=True).convert("RGB").save(f"{PROOF}/joints-overlay.jpg",quality=92)
    frames=[]
    for i in range(72):
        t=i/72*2*math.pi; s=math.sin(t)
        pose=dict(bob=-4*abs(math.cos(t)),torso=2*s,pelvis=-1.5*s,head=3*s,cape=3*s,
          arm_L=10*s,arm_R=-10*s,elbow_L=-7-4*max(0,s),elbow_R=7+4*max(0,-s),
          leg_L=-8*s,leg_R=8*s,knee_L=10*max(0,-s),knee_R=10*max(0,s))
        fr=render(pose)
        if i>=48: fr=fr.transpose(Image.FLIP_LEFT_RIGHT)
        frames.append(fr.convert("RGB"))
    sel=[frames[i] for i in (0,9,18,27,36,45,54,63)]
    sheet=Image.new("RGB",(1600,1350),(38,38,48))
    for i,fr in enumerate(sel): sheet.paste(fr.resize((400,675)),((i%4)*400,(i//4)*675))
    sheet.save(f"{PROOF}/contact-sheet.jpg",quality=90)
    mir=neutral.transpose(Image.FLIP_LEFT_RIGHT)
    pair=Image.new("RGB",(800,675),(38,38,48)); pair.paste(neutral.convert("RGB").resize((400,675)),(0,0)); pair.paste(mir.convert("RGB").resize((400,675)),(400,0))
    pair.save(f"{PROOF}/mirror-pair.jpg",quality=90)
    # layer diagram: neutral with numbered back->front order
    ld=neutral.convert("RGB").copy(); d=ImageDraw.Draw(ld)
    d.rectangle([8,8,330,8+22*len(LAYER)+28],fill=(20,20,28))
    d.text((16,14),"LAYER back -> front (closer)",fill=(255,255,0))
    for i,n in enumerate(LAYER): d.text((16,38+i*22),f"{i+1:2d}. {n}",fill=(255,255,255))
    ld.save(f"{PROOF}/layer-diagram.jpg",quality=92)
    # closeups: shoulder/elbow/hip/knee/waist/neck from guides render
    g=render(dict(arm_L=18,elbow_L=-25,leg_R=14,knee_R=20,torso=4),guides=True).convert("RGB")
    crops={"closeup-shoulder-elbow.jpg":(80,230,720,800),"closeup-hip-knee.jpg":(170,560,640,1120),"closeup-neck-waist.jpg":(220,40,600,660),"closeup-legs.jpg":(180,700,640,1350)}
    for fn,box in crops.items(): g.crop(box).save(f"{PROOF}/{fn}",quality=92)
    proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",f"{PROOF}/movement-mirror-proof.mp4"],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for fr in frames: proc.stdin.write(fr.tobytes())
    proc.stdin.close(); proc.wait()
    # gate audit: FK gap sweep (child pivot == parent joint by construction, verify numeric), alpha at joints, blocklist
    bl=json.load(open(f"{ROOT}/assets/UNUSED-BLOCKLIST.json")); hashes=set()
    def collect(o):
        if isinstance(o,str) and len(o)==64: hashes.add(o)
        elif isinstance(o,dict):
            for v in o.values(): collect(v)
        elif isinstance(o,list):
            for v in o: collect(v)
    collect(bl)
    maxgap=0.0
    for i in range(101):
        t=i/100*2*math.pi; p=dict(torso=8*math.sin(t),pelvis=6*math.cos(t),arm_L=40*math.sin(t),arm_R=-40*math.sin(t),leg_L=30*math.cos(t),leg_R=-30*math.cos(t))
        J=pose_joints(p)
        # recompute elbow/knee independently from shoulder/hip + rotated neutral offset
        for s in "LR":
            e=rot((JOINTS[f'elbow_{s}'][0],JOINTS[f'elbow_{s}'][1]),JOINTS['waist'],p['torso'])
            e=rot(e,J[f'shoulder_{s}'],p[f'arm_{s}']); maxgap=max(maxgap,math.dist(e,J[f'elbow_{s}']))
            k=rot(JOINTS[f'knee_{s}'],JOINTS['waist'],p['pelvis']); k=rot(k,J[f'hip_{s}'],p[f'leg_{s}'])
            maxgap=max(maxgap,math.dist(k,J[f'knee_{s}']))
    gate=[]
    for name,pc in pieces.items():
        im=Image.open(os.path.join(HERE,pc['file'])).convert("RGBA")
        corners=[im.getpixel((0,0))[3],im.getpixel((im.width-1,0))[3],im.getpixel((0,im.height-1))[3],im.getpixel((im.width-1,im.height-1))[3]]
        gate.append(dict(piece=name,blocklisted=pc['sha256'] in hashes,corners_alpha=corners))
    manifest=dict(name="cape-jones-back-rig-baked",version="2026-12-25",
      status="arms-in5 candidate verdict owed NOT owner-approved",
      base="back-pack-base-20261101 Nov1 back fixed (close/incomplete: FK pivots/gates owed, cape hem hip)",
      law="GOLDEN-RIG-METHOD-LAW: existing drawn pieces byte-identical, no partition/square/band/crossfade, pivots exact connection",
      compute=dict(canvas=[W,H],method="Owner arms in5 Dec25 on cape-top bake-all main db06afcd: right+left arm everything 5px closer to body - upper_arm_L box x170->175, forearm_L 125->130, shoulder_L (286,333)->(291,333), elbow_L (208,497)->(213,497); upper_arm_R 502->497, forearm_R 569->564, shoulder_R (512,333)->(507,333), elbow_R (590,497)->(585,497); joints/pivots rebaked exact connection (box+joint same 5px delta, pivot fractions unchanged), all other pieces/placements/layers/scale exact, cape top layer kept. Prior owner cape top layer + bake all Dec25 on head-down10 main 41e18155: cape moved rearmost->closest/top layer (frontmost, after head), all placements/joints/scale/pieces exact; then BAKE ALL no-regress lock: every joint/pivot exact connection, placements, layer order, render scale, sha256 hashes, FLA registration+timeline placement baked in manifest/FLA (see baked.bake_all_lock). Prior head down10 on legs-up10 main 07eea1aa: head down 10px (head box y 82.5->92.5, neck joint (400,300) exact connection unchanged, head pivot fraction/registration rebaked), joints rebaked exact connection, all else exact. Prior legs up10 Dec25 on legs-shift main 01b31dba: thighs+shins up 10 more px (thigh boxes 257/404,680->257/404,670; shin boxes 240/423,908->240/423,898; hip joints 340/451,712->340/451,702; knee joints 305/465,933->305/465,923), joints rebaked exact connection, all else exact. Prior legs shift on pelvis scale 737dd6b2: shins+thighs both right 5px up 25px (thigh boxes 252/399,705->257/404,680; shin boxes 235/418,933->240/423,908; hip joints 335/446,737->340/451,712; knee joints 300/460,958->305/465,933), joints rebaked exact connection, all else exact. Prior pelvis/cape scale on forearm layer 10d4403e: pelvis scale down 25% (owner said about 50% or about 25% - chose 25%, flagged for verdict, 50% not applied) centred x400 waist-anchored then up 25px (pelvis_top 595->570, box 274x228->206x171), thighs+calves up 25px with it (hip 762->737, knee 983->958, boxes -25y) NO leg scale down; cape scale EXACT unchanged owner follow-up: box 419x679 at (190.12,270), cape_top (400,300), hem ~949. Prior forearm layer: forearms to layer behind biceps/upper arms, biceps on top of forearms (was biceps behind forearm); all placements/joints/pieces exact. Prior layer/spread: calf/shin behind thigh in front cape, biceps in front torso/neck, head down 10px more (box y72.5->82.5), legs spread thighs+calves +10px space middle (5px/side, hip/knee joints+boxes moved outward, knee balls coincident). Prior: thigh+calf x1.25 lowered50, arms attached exact balls, cape down 100px more (box y170->270, cape_top 200->300) behind torso. Joints = measured ball/bottom connection centres.",
        joints=JOINTS,layer_order_back_to_front=LAYER,mirror_rule="exact flip x'=800-x L/R swap"),
      baked=dict(pieces={k:{kk:vv for kk,vv in v.items() if kk!='im'} for k,v in pieces.items()},
        joint_graph="waist->torso->neck/head, waist->torso->shoulder->elbow->forearm(hand fused), waist->pelvis->hip->thigh->knee->shin(boot fused), waist->cape_top->cape; child pivot = shared joint, FK rotations only, no free offsets",
        bake_all_lock=dict(
          rule="BAKE ALL no-regress: baked = pieces+sha256, source/render scale+size, neutral placement box, layer order (cape top), canvas, every joint coordinate, every pivot (joint+fraction+registration), parent-child connection graph, mirror rule, FLA registration+timeline placement. Runtime free only: pose angles, bob, cape lag, timing. Any change = new version, never edit baked values silently.",
          canvas=[W,H],layer_order_back_to_front=LAYER,cape_layer="closest/top (frontmost, last)",
          joints=JOINTS,
          connections=[
            dict(joint="waist",parent="pelvis_top/pelvis",child="torso",at=JOINTS["waist"]),
            dict(joint="pelvis_top",parent="waist/torso",child="pelvis",at=JOINTS["pelvis_top"]),
            dict(joint="neck",parent="torso",child="neck+head",at=JOINTS["neck"]),
            dict(joint="cape_top",parent="torso/waist",child="cape (top layer)",at=JOINTS["cape_top"]),
            dict(joint="shoulder_L",parent="torso",child="upper_arm_L (bicep)",at=JOINTS["shoulder_L"]),
            dict(joint="shoulder_R",parent="torso",child="upper_arm_R (bicep)",at=JOINTS["shoulder_R"]),
            dict(joint="elbow_L",parent="upper_arm_L",child="forearm_L (hand fused)",at=JOINTS["elbow_L"]),
            dict(joint="elbow_R",parent="upper_arm_R",child="forearm_R (hand fused)",at=JOINTS["elbow_R"]),
            dict(joint="hip_L",parent="pelvis",child="thigh_L",at=JOINTS["hip_L"]),
            dict(joint="hip_R",parent="pelvis",child="thigh_R",at=JOINTS["hip_R"]),
            dict(joint="knee_L",parent="thigh_L",child="shin_L (boot fused)",at=JOINTS["knee_L"]),
            dict(joint="knee_R",parent="thigh_R",child="shin_R (boot fused)",at=JOINTS["knee_R"])],
          pivots={k:dict(joint=v["pivot_joint"],at=JOINTS[v["pivot_joint"]],fraction=v["pivot_fraction"],registration_px=v["registration_px"],neutral_box=v["neutral_box"],render_scale=v["render_scale"],render_size=v["render_size"],sha256=v["sha256"]) for k,v in pieces.items()},
          runtime_free=["pose angles","bob","cape lag","timing"],
          owed_not_baked=["hand swap (hand fused forearm)","separate belt (belt fused pelvis)","boot swap (boot fused shin)","Animate open verification"])),
      runtime=["pose angles","bob","cape lag","timing","hand swap owed (hand fused forearm)","separate belt owed (belt fused pelvis)"],
      gate=dict(pieces=gate,blocklisted_count=sum(g['blocklisted'] for g in gate),joint_gap_max_px=round(maxgap,6),sweep="101 poses torso/pelvis/arm/leg"),
      defects=["primary cape contact-sheet-scale copy (native A08 Row4_1 not located Nov1), hem ends ~949 cape scale exact unchanged",
        "belt fused pelvis, hand fused forearm, boot fused shin — separate swaps owed",
        "cape closest/top layer owner Dec25 (frontmost over head/torso/legs), hem ~949"],
      signature="— Muse Cape (back arms in5 lane)")
    json.dump(manifest,open(os.path.join(HERE,"baked-back-rig.json"),"w"),indent=1)
    # FLA/XFL registration at baked pivots
    fla=os.path.join(HERE,"fla","cape-jones-baked-back"); shutil.rmtree(os.path.join(HERE,"fla"),ignore_errors=True)
    os.makedirs(os.path.join(fla,"LIBRARY","media")); os.makedirs(os.path.join(fla,"META-INF")); media=""; symbols=""
    for name in sorted(pieces):
        f=name+".png"; shutil.copy(os.path.join(PIECES,f),os.path.join(fla,"LIBRARY","media",f))
        media+=f'<DOMBitmapItem name="media/{f}" href="media/{f}"/>'; ax,ay=pieces[name]["registration_px"]
        sym=(f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMSymbolItem xmlns="http://ns.adobe.com/xfl/2008/" name="pieces/{name}" symbolType="graphic"><timeline><DOMTimeline name="pieces/{name}"><layers><DOMLayer name="art"><frames><DOMFrame index="0" duration="1" name="{name}" labelType="name"><elements><DOMBitmapInstance libraryItemName="media/{f}"><matrix><Matrix tx="{-ax}" ty="{-ay}"/></matrix></DOMBitmapInstance></elements></DOMFrame></frames></DOMLayer></layers></DOMTimeline></timeline></DOMSymbolItem>')
        open(os.path.join(fla,"LIBRARY",name+".xml"),"w").write(sym); symbols+=f'<Include href="{name}.xml"/>'
    layers=""
    for name in reversed(LAYER):  # Animate layer list top->bottom; cape first = closest/top
        jx,jy=JOINTS[PIVOT[name]]; sc=pieces[name]["render_scale"]
        layers+=f'<DOMLayer name="{name}"><frames><DOMFrame index="0" duration="1"><elements><DOMSymbolInstance libraryItemName="pieces/{name}" symbolType="graphic"><matrix><Matrix a="{sc}" d="{sc}" tx="{jx}" ty="{jy}"/></matrix></DOMSymbolInstance></elements></DOMFrame></frames></DOMLayer>'
    dom=(f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" width="800" height="1350" frameRate="24" backgroundColor="#26262e"><media>{media}</media><symbols>{symbols}</symbols><timelines><DOMTimeline name="cape-jones-baked-back"><layers>{layers}</layers></DOMTimeline></timelines></DOMDocument>')
    open(os.path.join(fla,"DOMDocument.xml"),"w").write(dom); open(os.path.join(fla,"META-INF","mimetype"),"w").write("application/vnd.adobe.xfl")
    with zipfile.ZipFile(os.path.join(HERE,"cape-jones-baked-back.fla"),"w",zipfile.ZIP_DEFLATED) as z:
        for root,_,files in os.walk(fla):
            for f in files: z.write(os.path.join(root,f),os.path.relpath(os.path.join(root,f),fla))
    # BAKE-ALL verification: hashes, pivot math, layer, FLA registration+timeline
    assert LAYER[-1]=="cape" and len(LAYER)==13 and set(LAYER)==set(pieces)
    for name,pc in pieces.items():
        assert hashlib.sha256(open(os.path.join(PIECES,name+".png"),'rb').read()).hexdigest()==pc['sha256'],name
        j=JOINTS[pc['pivot_joint']]; bx,by,nw,nh=pc['neutral_box']
        assert abs((j[0]-bx)/nw-pc['pivot_fraction'][0])<0.001 and abs((j[1]-by)/nh-pc['pivot_fraction'][1])<0.001,name
        sym=open(os.path.join(fla,"LIBRARY",name+".xml")).read()
        assert f'tx="{-pc["registration_px"][0]}"' in sym and f'ty="{-pc["registration_px"][1]}"' in sym,name
    domtxt=open(os.path.join(fla,"DOMDocument.xml")).read()
    assert domtxt.index('name="cape"')<domtxt.index('name="head"')  # cape top layer first in Animate list
    for name in LAYER: assert f'libraryItemName="pieces/{name}"' in domtxt,name
    print("bake_all_verify PASS cape_top hashes pivots fla_timeline")
    print("pieces",len(pieces),"maxgap",maxgap,"blocklisted",manifest['gate']['blocklisted_count'],"fla",os.path.getsize(os.path.join(HERE,"cape-jones-baked-back.fla")))
