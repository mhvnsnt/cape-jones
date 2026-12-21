import json,os
os.chdir(os.path.expanduser("~/workspace/cape-spherical-labels-dec20"))
pitch=[("top-down","Top-down looking down at him",60),("high","High angle slightly above",30),("level","Level eye-level",0),("low","Low angle slightly below",-30),("bottom-up","Bottom-up looking up at him",-60)]
yaw=[("front","front",0),("front-right-corner","front-right corner",45),("right-side","right side",90),("back-right-corner","back-right corner",135),("back","back",180),("back-left-corner","back-left corner",225),("left-side","left side",270),("front-left-corner","front-left corner",315)]
cells=[];n=0
for pk,pl,pd in pitch:
 for yk,yl,yd in yaw:
  n+=1;cells.append({"cell":n,"id":f"{n:02d}-{pk}-{yk}","layman":f"{pk} {yl}","pitch_row":pl,"pitch_deg":pd,"yaw":yl,"yaw_deg":yd})
chars={
 "cape-jones":{"name":"Cape Jones","level":"measured 8-dir held; pupils version perfect owner Dec20 20:23, no-pupils version separate; 90% white eyes default","pitch":"generated pitch sheet held, NOT APPROVED, cells owed cut/measured","notes":"cape top layer every back-facing cell"},
 "brotherman":{"name":"BROTHERMAN","level":"front v16 + side-right v8 APPROVED perfect; measured 8-dir held","pitch":"generated pitch sheet held NOT APPROVED, defect pink bandana missing, regenerate before cutting","notes":"tank strap/armhole bare shoulder, white wrist tape, back-of-fist dorsal"},
 "sable":{"name":"Sable","level":"only rig APPROVED PERFECT front; cast 8-dir lane in progress","pitch":"owed","notes":"white snow-leopard Chowder moving texture every cell/outfit"},
 "roxie":{"name":"Roxie","level":"golden front APPROVED PERFECT; cast 8-dir lane in progress","pitch":"owed","notes":"orange tiger Chowder texture; bangs over eyes, eyes never shown"},
 "velvet":{"name":"Velvet","level":"golden front APPROVED PERFECT; cast 8-dir lane in progress","pitch":"owed","notes":"yellow cheetah Chowder texture"},
 "jerome":{"name":"Jerome","level":"v3 front NOT APPROVED; cast 8-dir lane in progress","pitch":"owed after front verdict","notes":"wrists flush standard-setter"},
 "afrobeatz":{"name":"AfroBeatz","level":"v7 front APPROVED; cast 8-dir lane in progress","pitch":"owed","notes":"katana chain consistency per scene, face v5 exact"},
 "pantera-2d":{"name":"Pantera (2D fun rig)","level":"3D is show default; 2D attires/rig cast lane in progress","pitch":"owed 2D only; 3D stays 3D","notes":"2D only when owner says turn 2D for fun"},
}
master={"standard":"spherical-40-cell-labels-v1","owner_order":"2026-12-20 20:43-20:45 CST","cells":cells,"characters":{}}
for slug,c in chars.items():
 rig={"character":c["name"],"slug":slug,"master_dial":"(pitch_row,yaw) 1-40 drawing substitution swaps whole body+head+shoulders+cape together; head-only static front FAILS","swap_libraries":["head chart 8x5 look up/down/level","expressions brows/eyes/mouth scroll same pivot/scale","hands back/palm/side thumb top/inside","outfits same pivot/scale/z","poses/walks reuse library"],"level_row_status":c["level"],"pitch_rows_status":c["pitch"],"notes":c["notes"],"cells":[{**cell,"label":f"{c['name']} cell {cell['cell']:02d}: {cell['layman']}","rig_slot":f"{slug}/{cell['id']}","status":("level row: "+c["level"] if cell["pitch_deg"]==0 else "pitch row: "+c["pitch"])} for cell in cells]}
 json.dump(rig,open(f"characters/{slug}-spherical-rig.json","w"),indent=1)
 master["characters"][slug]={"name":c["name"],"manifest":f"characters/{slug}-spherical-rig.json","cells":40,"level":c["level"],"pitch":c["pitch"]}
json.dump(master,open("spherical-40-cell-labels.json","w"),indent=1)
# labeled chart proof (chart, not rig art)
from PIL import Image,ImageDraw,ImageFont
W,H=1600,1050;img=Image.new("RGB",(W,H),(24,20,38));d=ImageDraw.Draw(img)
try:f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",19);s=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",15)
except:f=s=ImageFont.load_default()
d.text((30,18),"SPHERICAL RIG - 40 LABELED CELLS PER CHARACTER (5 pitch x 8 yaw)",fill=(255,220,90),font=f)
for i,cell in enumerate(cells):
 r,co=divmod(i,8);x=30+co*192;y=70+r*185
 d.rounded_rectangle([x,y,x+180,y+168],12,fill=(52,44,84),outline=(150,130,220),width=2)
 d.text((x+12,y+10),f"CELL {cell['cell']:02d}",fill=(255,220,90),font=f)
 words=cell["layman"].split();lines=[];cur=""
 for w in words:
  if len(cur+" "+w)>18:lines.append(cur);cur=w
  else:cur=(cur+" "+w).strip()
 lines.append(cur)
 for j,l in enumerate(lines):d.text((x+12,y+48+j*22),l,fill=(255,255,255),font=s)
 d.text((x+12,y+132),f"pitch {cell['pitch_deg']:+d}  yaw {cell['yaw_deg']}",fill=(170,220,255),font=s)
img.save("proof/spherical-40-labeled-cells-chart.jpg",quality=90)
print("cells",len(cells),"chars",len(chars),"total slots",len(cells)*len(chars))
