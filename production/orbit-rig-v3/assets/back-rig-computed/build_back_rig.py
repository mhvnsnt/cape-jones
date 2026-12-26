from PIL import Image, ImageDraw
import math, os, json, hashlib, shutil
ROOT=os.path.expanduser("~/workspace/cape-jones-rig")
W,H=800,1200; CX=400
# computed skeleton (documented in manifest)
SK=dict(neck=(CX,272),shoulder_L=(CX-96,328),shoulder_R=(CX+96,328),waist=(CX,558),hip_L=(CX-58,620),hip_R=(CX+58,620),cape_top=(CX,300),torso_top=(CX,294),head_top=(CX,62))
# piece spec: name, source, target_h, pivot_frac, end_frac
SPECS={
 "head_cowl":("assets/drawn-pieces-8dir/back/head_cowl.png",215,(.5,.92),None),
 "neck":("master/baked-rig/pieces/Neck.png",75,(.5,.1),None),
 "torso_back":("assets/drawn-pieces-8dir/back/torso.png",260,(.5,.06),(.5,.97)),
 "pelvis_back":("assets/drawn-pieces-8dir/back/pelvis.png",180,(.5,.12),None),
 "cape":("master/baked-rig/pieces/Cape_Back_Main.png",708,(.5,.03),None),
 "cape_collar":("assets/drawn-pieces-8dir/back/cape_collar.png",102,(.5,.25),None),
 "upper_arm_L":("master/baked-rig/pieces/Arm_Back_Upper.png",235,(76/158,30/320),(99/158,222/320)),
 "lower_arm_L":("master/baked-rig/pieces/Arm_Back_Lower.png",235,(99/158,0),None),
 "cap_arm_L":("master/baked-rig/pieces/Arm_Back_Cap.png",53,(.5,.5),None),
 "upper_arm_R":("master/baked-rig/pieces/Arm_Front_Upper.png",235,(76/153,30/320),(60/153,222/320)),
 "lower_arm_R":("master/baked-rig/pieces/Arm_Front_Lower.png",235,(60/153,0),None),
 "cap_arm_R":("master/baked-rig/pieces/Arm_Front_Cap.png",53,(.5,.5),None),
 "upper_leg_L":("master/baked-rig/pieces/Leg_Front_Upper.png",290,(84/168,40/360),(100/168,314/360)),
 "lower_leg_L":("master/baked-rig/pieces/Leg_Front_Lower.png",285,(95/155,0),None),
 "cap_leg_L":("master/baked-rig/pieces/Leg_Front_Cap.png",46,(.5,.5),None),
 "upper_leg_R":("master/baked-rig/pieces/Leg_Back_Upper.png",290,(77/155,40/360),(95/155,314/360)),
 "lower_leg_R":("master/baked-rig/pieces/Leg_Back_Lower.png",285,(100/228,0),None),
 "cap_leg_R":("master/baked-rig/pieces/Leg_Back_Cap.png",46,(.5,.5),None),
}
pieces={}
for name,(src,th,piv,end) in SPECS.items():
    dst=f"{ROOT}/assets/back-rig-computed/pieces/{name}.png"
    shutil.copyfile(f"{ROOT}/{src}",dst)  # byte-identical reuse
    im=Image.open(dst).convert("RGBA")
    scale=th/im.height; nw=round(im.width*scale)
    pieces[name]=dict(src=src,im=im.resize((nw,th),Image.LANCZOS),pivot=piv,end=end,target_h=th,size=im.size,sha=hashlib.sha256(open(dst,'rb').read()).hexdigest())
def place(canvas,name,joint,angle=0):
    p=pieces[name]; im=p['im']; piv=(p['pivot'][0]*im.width,p['pivot'][1]*im.height)
    if angle:
        # rotate about pivot: expand then offset
        rad=math.radians(angle)
        # PIL rotate counter-clockwise positive; we define angle clockwise positive for screen
        rot=im.rotate(-angle,expand=True,resample=Image.BICUBIC)
        # pivot in rotated coords
        cx,cy=im.width/2,im.height/2
        dx,dy=piv[0]-cx,piv[1]-cy
        rx=dx*math.cos(rad)-dy*math.sin(rad); ry=dx*math.sin(rad)+dy*math.cos(rad)
        # PIL expand centre approx
        npiv=(rot.width/2+rx,rot.height/2+ry)
        canvas.alpha_composite(rot,(round(joint[0]-npiv[0]),round(joint[1]-npiv[1])))
    else:
        canvas.alpha_composite(im,(round(joint[0]-piv[0]),round(joint[1]-piv[1])))
    # end joint
    if p['end']:
        ex,ey=p['end'][0]*im.width-piv[0],p['end'][1]*im.height-piv[1]
        rad=math.radians(angle)
        return (joint[0]+ex*math.cos(rad)-ey*math.sin(rad), joint[1]+ex*math.sin(rad)+ey*math.cos(rad))
    return joint
def render(pose=None,bg=(38,38,48,255)):
    pose=pose or {}
    c=Image.new("RGBA",(W,H),bg); bob=pose.get('bob',0)
    def J(pt): return (pt[0],pt[1]+bob)
    # legs
    for side,sgn in [('L',-1),('R',1)]:
        hip=J(SK[f'hip_{side}']); la=pose.get(f'leg_{side}',0); ka=pose.get(f'knee_{side}',0)
        knee=place(c,f'upper_leg_{side}',hip,la)
        place(c,f'lower_leg_{side}',knee,la+ka); place(c,f'cap_leg_{side}',knee,0)
    # torso pelvis (behind cape)
    place(c,'torso_back',J((CX,SK['torso_top'][1]+16)),pose.get('torso',0))
    place(c,'pelvis_back',J((CX,545)),pose.get('torso',0))
    place(c,'neck',J((CX,248)),pose.get('head',0))
    # cape over torso/pelvis (back camera side)
    place(c,'cape',J(SK['cape_top']),pose.get('cape',0))
    place(c,'cape_collar',J((CX,292)),pose.get('cape',0)*.5)
    place(c,'head_cowl',J(SK['neck']),pose.get('head',0))
    # arms over cape sides
    for side in ['L','R']:
        sh=J(SK[f'shoulder_{side}']); aa=pose.get(f'arm_{side}',0); ea=pose.get(f'elbow_{side}',0)
        el=place(c,f'upper_arm_{side}',sh,aa)
        place(c,f'lower_arm_{side}',el,aa+ea); place(c,f'cap_arm_{side}',el,0)
    return c
if __name__=="__main__":
    n=render(); n.convert("RGB").save(f"{ROOT}/proof/back-rig-computed/neutral-pose.jpg",quality=90)
    # exploded
    names=list(SPECS); cols=5; cw,ch=300,330
    sheet=Image.new("RGB",(cols*cw,((len(names)+cols-1)//cols)*ch),(38,38,48)); d=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        im=pieces[name]['im'].copy(); im.thumbnail((cw-20,ch-45))
        x,y=(i%cols)*cw,(i//cols)*ch; sheet.paste(im,(x+10,y+35),im); d.text((x+10,y+10),name,fill=(255,255,0))
        px,py=x+10+pieces[name]['pivot'][0]*im.width,y+35+pieces[name]['pivot'][1]*im.height
        d.ellipse([px-5,py-5,px+5,py+5],outline=(255,0,0),width=2)
    sheet.save(f"{ROOT}/proof/back-rig-computed/exploded-pivots.jpg",quality=90)
    print("ok", {k:v['im'].size for k,v in pieces.items()})

def full():
    import subprocess, json
    frames=[]
    for i in range(72):
        t=i/72*2*math.pi; s=math.sin(t)
        pose=dict(bob=round(-4*abs(math.cos(t))),arm_L=4*s,arm_R=-4*s,elbow_L=8+3*s,elbow_R=-8+3*s,
                  leg_L=-4*s,leg_R=4*s,knee_L=3+5*max(0,-s),knee_R=-3-5*max(0,s),cape=2.5*s,head=2*s,torso=1.5*s)
        fr=render(pose)
        if i>=48: fr=fr.transpose(Image.FLIP_LEFT_RIGHT)  # mirror segment
        frames.append(fr.convert("RGB"))
    # mirror diff neutral
    n=render(); m=n.transpose(Image.FLIP_LEFT_RIGHT)
    # symmetric rig: diff vs mirror of itself measures asymmetry; report honestly
    import numpy as np
    diff=float(np.abs(np.array(n,dtype=int)-np.array(m,dtype=int)).mean())
    # contact sheet 8 frames
    sel=[frames[i] for i in (0,9,18,27,36,45,54,63)]
    sheet=Image.new("RGB",(4*400,2*600),(38,38,48))
    for i,fr in enumerate(sel):
        th=fr.resize((400,600)); sheet.paste(th,((i%4)*400,(i//4)*600))
    sheet.save(f"{ROOT}/proof/back-rig-computed/contact-sheet.jpg",quality=88)
    # mirror pair sheet
    pair=Image.new("RGB",(800,600),(38,38,48))
    pair.paste(n.convert("RGB").resize((400,600)),(0,0)); pair.paste(m.convert("RGB").resize((400,600)),(400,0))
    pair.save(f"{ROOT}/proof/back-rig-computed/mirror-pair.jpg",quality=88)
    # video via ffmpeg raw
    proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",f"{ROOT}/proof/back-rig-computed/movement-mirror-proof.mp4"],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for fr in frames: proc.stdin.write(fr.tobytes())
    proc.stdin.close(); proc.wait()
    # gate
    bl=json.load(open(f"{ROOT}/assets/UNUSED-BLOCKLIST.json"))
    hashes=set()
    def collect(o):
        if isinstance(o,str) and len(o)==64: hashes.add(o)
        elif isinstance(o,dict):
            for v in o.values(): collect(v)
        elif isinstance(o,list):
            for v in o: collect(v)
    collect(bl)
    gate=[]
    for name,p in pieces.items():
        im=Image.open(f"{ROOT}/assets/back-rig-computed/pieces/{name}.png").convert("RGBA")
        corners=[im.getpixel((0,0))[3],im.getpixel((im.width-1,0))[3],im.getpixel((0,im.height-1))[3],im.getpixel((im.width-1,im.height-1))[3]]
        gate.append(dict(piece=name,blocklisted=p['sha'] in hashes,corners_alpha=corners,fill=round(sum(1 for a in im.getchannel('A').getdata() if a>10)/(im.width*im.height),3)))
    manifest=dict(name="cape-jones-back-rig-computed",version="2026-12-25",status="candidate verdict owed NOT baked NOT approved",
      law="GOLDEN-RIG-METHOD-LAW + BAND-SLICE/SQUARE BAN: drawn/bank clean-alpha pieces only, byte-identical reuse, no partition/square/band, no crossfade, back head no face/pupils",
      compute=dict(canvas=[W,H],centre_x=CX,
        x_from_front="front baked 1100x1500 shoulder +-120 hip +-72.5 scaled x0.8 (1200/1500) -> shoulder +-96 hip +-58",
        y_from_front_side_avg="shoulder (445*.8=356 + side300)/2=328; hip (740*.8=592 + side649)/2=620; neck (360*.8=288+255)/2=272; waist (670*.8=536+579)/2=558; torso_top (400*.8=320+268)/2=294",
        segment_lengths="upper_arm 235 (front256/side215 avg), lower_arm+fist 235, thigh 290 (288/320), shin_boot 285 (258/330, joint overlap), head 215 side, cape 708 front*.85",
        skeleton=SK, mirror_rule="exact horizontal flip x'=800-x, L/R swap; mirror segment in proof"),
      layer_order_back_to_front=["legs upper/lower/cap","torso_back","pelvis_back","neck","cape (over torso/pelvis, back-camera side)","cape_collar","head_cowl","arms upper/lower/cap over cape sides"],
      pieces={k:dict(file=f"pieces/{k}.png",source=v['src'],sha256=v['sha'],source_size=v['size'],target_height=v['target_h'],pivot_fraction=v['pivot'],end_fraction=v['end']) for k,v in pieces.items()},
      gate=dict(pieces=gate,blocklisted_count=sum(g['blocklisted'] for g in gate),mirror_asymmetry_mean_abs_diff=round(diff,3),joint_rule="child pivot at parent end-joint FK, gap 0 by construction"),
      runtime=["pose angles","bob","cape lag","hand swap owed (fist in lower arm piece)","timing"],
      defects=["cape covers torso/pelvis in neutral (correct back layering; exploded shows them)","head cowl plain, no per-angle expression (back, none needed)","feet are front/back lower-leg boots swapped so toes point outward; boot profile from back not drawn separate","whole torso/pelvis drawn back pieces verdict owed","arms are front baked sets swapped L/R for back view"],
      signature="— Muse Cape (back compute lane)")
    json.dump(manifest,open(f"{ROOT}/assets/back-rig-computed/back-rig.json","w"),indent=1)
    print("mirror asym diff",diff,"blocklisted",manifest['gate']['blocklisted_count'])
    print(json.dumps(gate,indent=0))
full()
