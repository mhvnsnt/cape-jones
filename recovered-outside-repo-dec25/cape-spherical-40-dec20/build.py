import os,json,shutil,glob,subprocess
from PIL import Image,ImageDraw,ImageFont
WS=os.path.expanduser("~/workspace"); OUT=f"{WS}/cape-spherical-40-dec20"
YAW=["front","front-right corner","right side","back-right corner","back","back-left corner","left side","front-left corner"]
YAWFILE=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
ROWS=[("top-down",60),("high",30),("level",0),("low",-30),("bottom-up",-60)]
CHARS=["cape-jones","brotherman","velvet","roxie","sable","jerome","afrobeatz","pantera-2d"]
NAMES={"cape-jones":"Cape Jones","brotherman":"BROTHERMAN","velvet":"Velvet","roxie":"Roxie","sable":"Sable","jerome":"Jerome","afrobeatz":"AfroBeatz","pantera-2d":"Pantera-2D"}
def src(char,pitch,yi):
    y=YAWFILE[yi]
    # staging (this lane's slicing) first
    if char in("cape-jones","brotherman"):
        pname={60:"p60-topdown",30:"p30-high",0:"p0-level",-30:"m30-low",-60:"m60-bottomup"}[pitch]
        lane=f"{WS}/cape-spherical-all-dec20/leads/cells/{char}/{pname}__yaw{yi*45:03d}-{y}.png"
        if os.path.exists(lane): return lane
        p=f"{OUT}/staging/{char}/{pname}__yaw{yi*45:03d}-{y}.png"
        if os.path.exists(p): return p
    if char in("jerome","pantera-2d"):
        lane=f"{WS}/cape-spherical-all-dec20/cast2/{char}/cells/yaw{yi}-0{yi+1}-{y}_pitch{pitch:+d}.png"
        if os.path.exists(lane): return lane
        p=f"{OUT}/staging/{char}/yaw{yi}-0{yi+1}-{y}_pitch{pitch:+d}.png"
        if os.path.exists(p): return p
    if char=="velvet":
        p=f"{OUT}/staging/velvet/pitch{pitch:+d}_{y}.png"
        lane=f"{WS}/cape-spherical-all-dec20/dancers/velvet/cells/pitch{pitch:+d}_{y}.png"
        if os.path.exists(lane): return lane
        if os.path.exists(p): return p
    if char in("cape-jones","brotherman"):
        pname={60:"p60-topdown",30:"p30-high",0:"p0-level",-30:"m30-low",-60:"m60-bottomup"}[pitch]
        return f"{WS}/cape-spherical-all-dec20/leads/cells/{char}/{pname}__yaw{yi*45:03d}-{y}.png"
    if char=="velvet":
        return f"{WS}/cape-spherical-all-dec20/dancers/velvet/cells/pitch{pitch:+d}_{y}.png"
    if char in("afrobeatz","jerome","pantera-2d"):
        return f"{WS}/cape-spherical-all-dec20/cast2/{char}/cells/yaw{yi}-0{yi+1}-{y}_pitch{pitch:+d}.png"
    if char=="roxie" and pitch==0 and yi==0:
        return f"{WS}/cape-cast-8dir-dec20/velvet-roxie/roxie/directions/roxie-front.png"
    if char=="sable" and pitch==0 and yi==0:
        return f"{WS}/cape-cast-8dir-dec20/sable-jerome/sable/directions/01-front.png"
    return None
def font(s):
    try:return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
    except:return ImageFont.load_default()
gate={"status":"NOT APPROVED pending owner verdict","standard":"8 yaw x 5 pitch = 40 cells/character, layman labels","characters":{}}
import sys
for char in (sys.argv[1:] or CHARS):
    cdir=f"{OUT}/{char}"; os.makedirs(f"{cdir}/cells",exist_ok=True); os.makedirs(f"{cdir}/proof",exist_ok=True)
    cells=[]; grid={}
    for ri,(rname,pitch) in enumerate(ROWS):
        for yi in range(8):
            n=ri*8+yi+1; label=f"{NAMES[char]} cell {n:02d}: {rname} {YAW[yi]}"
            fname=f"cell-{n:02d}-{rname}-{YAWFILE[yi]}.png"; s=src(char,pitch,yi)
            present=bool(s and os.path.exists(s))
            border=None
            if present:
                dst=f"{cdir}/cells/{fname}"
                if os.path.exists(dst): os.remove(dst)
                try: os.link(s,dst)
                except OSError: shutil.copy(s,dst)
                im=Image.open(f"{cdir}/cells/{fname}").convert("RGBA"); grid[(ri,yi)]=im
                bb=im.getchannel("A").getbbox(); border=bool(bb and bb[0]>0 and bb[1]>0 and bb[2]<im.width and bb[3]<im.height)
            cells.append({"cell":n,"label":label,"pitch_row":rname,"pitch_deg":pitch,"yaw":YAW[yi],"file":f"cells/{fname}" if present else None,"status":"present" if present else "MISSING","source":s if present else None,"alpha_border_clear":border})
    present=sum(1 for c in cells if c["status"]=="present")
    # labeled 40-cell sheet, missing marked
    W,H=8*300,5*470; sheet=Image.new("RGB",(W,H),(24,20,44)); dr=ImageDraw.Draw(sheet)
    for ri,(rname,pitch) in enumerate(ROWS):
        for yi in range(8):
            n=ri*8+yi+1; x,y=yi*300,ri*470
            dr.text((x+8,y+6),f"{n:02d} {rname} {YAW[yi]}",fill=(255,220,120),font=font(17))
            im=grid.get((ri,yi))
            if im:
                t=im.copy(); t.thumbnail((280,420),reducing_gap=2.0); sheet.paste(t,(x+(300-t.width)//2,y+40+(420-t.height)),t)
            else:
                dr.rectangle([x+20,y+60,x+280,y+440],outline=(255,80,80),width=3)
                dr.text((x+85,y+235),"MISSING",fill=(255,80,80),font=font(30))
    sheet.save(f"{cdir}/proof/{char}-40cell-sheet.jpg",quality=90)
    # video: yaw turntable per pitch row, present cells only, labeled frames
    fdir=f"{cdir}/proof/frames"; os.makedirs(fdir,exist_ok=True)
    for f in glob.glob(f"{fdir}/*.png"): os.remove(f)
    fn=0
    for ri,(rname,pitch) in enumerate(ROWS):
        for yi in range(8):
            im=grid.get((ri,yi))
            if not im: continue
            fr=Image.new("RGB",(720,1080),(24,20,44)); t=im.copy(); t.thumbnail((660,960),reducing_gap=2.0)
            fr.paste(t,((720-t.width)//2,90),t); d=ImageDraw.Draw(fr)
            d.text((20,20),f"{NAMES[char]} cell {ri*8+yi+1:02d}: {rname} {YAW[yi]}",fill=(255,220,120),font=font(26))
            d.text((20,1030),"NOT APPROVED pending owner verdict",fill=(180,180,200),font=font(20))
            fr.save(f"{fdir}/{fn:03d}.png"); fn+=1
    if fn:
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","2.5","-i",f"{fdir}/%03d.png","-c:v","libx264","-pix_fmt","yuv420p","-r","10",f"{cdir}/proof/{char}-spherical-40.mp4"],check=True)
    g={"character":NAMES[char],"cells_present":present,"cells_expected":40,"missing":[c["label"] for c in cells if c["status"]=="MISSING"],
       "per_pitch_row":{r:sum(1 for c in cells if c["pitch_row"]==r and c["status"]=="present") for r,_ in ROWS},
       "video_frames":fn,"sheet":f"proof/{char}-40cell-sheet.jpg","video":f"proof/{char}-spherical-40.mp4" if fn else None}
    gate["characters"][char]=g
    json.dump(gate,open(f"{OUT}/gate.json","w"),indent=1)
    json.dump({"character":NAMES[char],"status":"NOT APPROVED pending owner verdict","cells":cells,"gate":g},open(f"{cdir}/manifest.json","w"),indent=1)
    print(char,present,"/40",g["per_pitch_row"])
json.dump(gate,open(f"{OUT}/gate.json","w"),indent=1)
print("TOTAL",sum(g["cells_present"] for g in gate["characters"].values()),"/320")
