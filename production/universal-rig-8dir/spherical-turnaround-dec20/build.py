import json,os
from PIL import Image,ImageDraw,ImageFont
import numpy as np
os.chdir(os.path.expanduser("~/workspace/cape-spherical-rig-dec20"))
sheets={"brotherman":"sheets/media-generation-using-the-character-in-the-ref-0-fb407963-b135-43aa-ba6f-c36ddb4cbf49.webp",
"cape-jones":"sheets/media-generation-using-the-character-in-the-ref-0-1a2aa59c-d016-4079-b80c-b3210d23768b.webp"}
for name,path in sheets.items():
    im=Image.open(path).convert("RGB"); a=np.asarray(im).astype(int)
    lum=a.mean(2); sat=a.max(2)-a.min(2)
    out=(a*0.45+140).astype(np.uint8)  # faded base
    ink=(lum<70)
    shadow=(lum>=70)&(lum<150)&(sat<90)
    hi=(lum>200)&(sat>40)
    out[shadow]=(60,90,255); out[hi]=(255,140,0); out[ink]=(0,220,255)
    Image.fromarray(out).save(f"proof/{name}-spherical-gp-color.jpg",quality=88)
    im.save(f"proof/{name}-spherical-pitch-sheet.jpg",quality=90)
# spherical chart: yaw x pitch grid diagram (chart, not character art)
yaw=["front","3Q-front-R","side-R","3Q-back-R","back","3Q-back-L","side-L","3Q-front-L"]
pitch=[("+60 top-down",60),("+30 high",30),("0 level",0),("-30 low",-30),("-60 bottom-up",-60)]
W,H=1600,1000; im=Image.new("RGB",(W,H),(18,18,28)); d=ImageDraw.Draw(im)
try: f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26); fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",19)
except: f=fs=ImageFont.load_default()
d.text((40,25),"FULL SPHERICAL TURNAROUND  =  8 YAW  x  5 PITCH  =  40 CELLS / CHARACTER",fill=(255,255,120),font=f)
d.text((40,65),"Master dial (yaw,pitch) swaps WHOLE body+head+shoulders+cape together. Never head-only on static front body.",fill=(220,220,255),font=fs)
x0,y0,cw,ch=210,130,165,150
for j,(pl,_) in enumerate(pitch):
    d.text((30,y0+j*ch+55),pl,fill=(140,255,180),font=fs)
    for i,yl in enumerate(yaw):
        x,y=x0+i*cw,y0+j*ch
        col=(40,90,60) if j==2 else (70,60,110) if j in(1,3) else (110,60,60)
        d.rounded_rectangle([x+4,y+4,x+cw-4,y+ch-4],12,fill=col,outline=(200,200,220),width=2)
        d.text((x+12,y+18),yl,fill=(255,255,255),font=fs)
        d.text((x+12,y+55),f"yaw {i*45}deg",fill=(200,230,255),font=fs)
        d.text((x+12,y+85),f"pitch {pitch[j][1]}deg",fill=(255,220,180),font=fs)
        if j==2: d.text((x+12,y+112),"LEVEL: held",fill=(160,255,160),font=fs)
d.text((40,H-55),"Green=level row held (8-dir measured). Purple=high/low rows. Red=extreme top/bottom. Head chart + expression/hand/outfit swaps ride every cell.",fill=(220,220,255),font=fs)
im.save("proof/spherical-chart-40cell.jpg",quality=90)
reg={"standard":"full-spherical-turnaround-v1","owner_order":"2026-12-20 20:35 CST",
"grid":{"yaw_deg":[i*45 for i in range(8)],"yaw_names":yaw,"pitch_deg":[60,30,0,-30,-60],"cells_per_character":40,
"master_dial":"(yaw,pitch) drawing substitution swaps whole body+head+shoulders+cape together; head-only on static front body FAILS gate",
"interpolation":"deformer/peg blend between adjacent cells only; never runtime negative scale; opposite yaw = baked vertical-axis mirror with anatomy re-eye-check + text restored"},
"per_cell":["whole-figure generated/existing reference eye-checked standalone","DWPose 133pt landmarks computed","GP color overlay skeleton+full+combined (cyan outline,magenta inner,blue shadow,orange highlight,green medial,red bones,yellow joints,lime face)","similarity-only normalization height1400 baseline1460","clean shaped alpha border0 no square crop/window","arms-front layer law; cape top layer back-facing; back-of-fist dorsal surface"],
"swap_libraries":{"head_chart":"8 yaw x 5 pitch head units on neck pivot, look up/down/level","expressions":"brows/eyes/mouth A-G/X per yaw-pitch family","hands":"back/palm/side per hand, thumb top/inside","outfits":"same pivot/scale/z, Chowder texture dancers","cape_jones_eyes":"90% white default, pupils expression swap only"},
"characters":{
 "cape-jones":{"level_row":"measured 8dir held, pupils version perfect owner 20:23, no-pupils lane","pitch_rows":"generated sheet dec20 proof, NOT APPROVED"},
 "brotherman":{"level_row":"front v16 + side-right v8 APPROVED perfect, measured 8dir held","pitch_rows":"generated sheet dec20 proof, NOT APPROVED, defect: pink bandana missing in pitch sheet, regenerate identity-locked before cutting"},
 "velvet":{"level_row":"golden front APPROVED PERFECT, cast 8dir lane in progress","pitch_rows":"owed"},
 "roxie":{"level_row":"golden front APPROVED PERFECT, cast 8dir lane in progress","pitch_rows":"owed"},
 "sable":{"level_row":"only rig APPROVED PERFECT, cast 8dir lane in progress","pitch_rows":"owed"},
 "afrobeatz":{"level_row":"v7 front APPROVED, cast 8dir lane in progress","pitch_rows":"owed"},
 "jerome":{"level_row":"v3 front NOT APPROVED, cast 8dir lane in progress","pitch_rows":"owed after front verdict"},
 "pantera":{"level_row":"3D show default; 2D fun rig attires cast lane in progress","pitch_rows":"owed 2D only, 3D stays 3D"}},
"gate":["border alpha 0 every cell","landmarks inside silhouette visibility>=0.3 or rejected","limb segment normalized length deviation target <=5% (forearm rebuild owed ~20%)","white alpha holes arm/shirt palm/fingers = FAIL clean full alpha","skeleton inside body, shifted skeleton FAILS","no procedural/pill/painted pieces, generated FLA only"],
"status":"NOT APPROVED pending owner verdict"}
json.dump(reg,open("spherical-rig-registry.json","w"),indent=1)
print("built",os.listdir("proof"))
