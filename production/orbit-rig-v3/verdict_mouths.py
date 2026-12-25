"""Mouth verdict packet: individual mouths on head + lip-color grouping.
Lip-color detect: pink/red pixels (vs tan face ~233,171,130 / stern dark line)
within 3px of alpha boundary = outer lip ring, not tongue/interior.
Threshold >=40 such px. No flat fills: stern blanked by vertical interpolation
of exact sampled face pixels."""
from PIL import Image, ImageDraw, ImageFont
import json, os, glob
B="/home/hatch/workspace/cape-jones-rig"; OUT=f"{B}/verdict/mouths"
os.makedirs(OUT,exist_ok=True)
head=Image.open(f"{B}/assets/banks/base-head-clean-nopupils.png").convert("RGBA")
bank=json.load(open(f"{B}/assets/banks/bank.json")); labels=list(bank["mouths"])
def blank():
    im=head.copy(); x0,y0,x1,y1=208,144,270,164
    for x in range(x0,x1+1):
        top=head.getpixel((x,y0-2)); bot=head.getpixel((x,y1+2))
        for y in range(y0,y1+1):
            t=(y-y0)/(y1-y0); im.putpixel((x,y),tuple(round(top[i]*(1-t)+bot[i]*t) for i in range(3))+(255,))
    return im
BASE=blank()
def is_pink(r,g,b): return r>140 and 40<g<175 and 40<b<185 and r-g>45 and r-b>25 and abs(g-b)<70
def lip_edge_px(piece):
    px=piece.load(); bb=piece.getbbox(); n=0; cols=[]
    for y in range(bb[1],bb[3]):
        for x in range(bb[0],bb[2]):
            r,g,b,a=px[x,y]
            if a<=128 or not is_pink(r,g,b): continue
            if any(px[x+dx,y+dy][3]<=128 for dy in range(-3,4) for dx in range(-3,4)):
                n+=1; cols.append((r,g,b))
    avg=tuple(round(sum(c[i] for c in cols)/len(cols)) for i in range(3)) if cols else None
    return n,avg
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22)
except: font=ImageFont.load_default()
rows=[]
for i,lab in enumerate(labels,1):
    piece=Image.open(f"{B}/assets/banks/mouths-{lab}.png").convert("RGBA")
    n,avg=lip_edge_px(piece); lip=n>=40
    im=BASE.copy(); im.alpha_composite(piece)
    crop=im.crop((150,40,330,222)).resize((360,364),Image.NEAREST)
    card=Image.new("RGBA",(360,404),(18,18,24,255)); card.alpha_composite(crop,(0,40))
    d=ImageDraw.Draw(card); d.text((8,8),f"{i:03d} {lab}",font=font,fill=(255,80,80) if lip else (255,255,0))
    if lip: d.text((8,374),f"LIP COLOR px={n}",font=font,fill=(255,80,80))
    fn=f"{i:03d}-{lab}.png"; card.save(f"{OUT}/{fn}")
    rows.append({"index":i,"label":lab,"file":fn,"lip_color":lip,"lip_edge_px":n,"lip_avg_rgb":avg})
def sheet(group,name,cols=6):
    cw,ch=364,408; r=(len(group)+cols-1)//cols
    s=Image.new("RGBA",(cw*cols,ch*r),(10,10,14,255))
    for j,row in enumerate(group):
        s.alpha_composite(Image.open(f"{OUT}/{row['file']}"),((j%cols)*cw+2,(j//cols)*ch+2))
    p=f"{B}/verdict/{name}"; s.save(p); print(p,s.size,len(group)); return p
A=[r for r in rows if r["lip_color"]]; Bp=[r for r in rows if not r["lip_color"]]
# split A into 3 readable sheets, B into 2
for k in range(3): sheet(A[k*26:(k+1)*26],f"mouths-A-lipcolor-{k+1}.png")
for k in range(2): sheet(Bp[k*33:(k+1)*33],f"mouths-B-rest-{k+1}.png")
json.dump(rows,open(f"{OUT}/manifest.json","w"),indent=1)
with open(f"{B}/verdict/MOUTHS-VERDICT.md","w") as f:
    f.write(f"# Mouth verdict packet\n\n144 mouths individual in verdict/mouths/ (numbered). Lip-color group A: {len(A)}; rest B: {len(Bp)}.\n")
    f.write("Detect: pink/red px within 3px of alpha boundary (outer lip ring) >=40; tan face ~(233,171,130), stern lip = dark line only.\n\n## A lip-color\n")
    for r in A: f.write(f"- {r['index']:03d} {r['label']} edge_px={r['lip_edge_px']} avg={r['lip_avg_rgb']}\n")
    f.write("\n## B rest\n")
    for r in Bp: f.write(f"- {r['index']:03d} {r['label']} edge_px={r['lip_edge_px']}\n")
print("A",len(A),"B",len(Bp)); print("A labels:",", ".join(f"{r['index']:03d}:{r['label']}" for r in A))
