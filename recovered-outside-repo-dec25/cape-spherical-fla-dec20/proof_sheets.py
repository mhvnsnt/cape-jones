import os, json, sys
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/cape-spherical-fla-dec20")
CELLS=os.path.expanduser("~/workspace/cape-spherical-all-dec20/cast2")
WANT=[(17,"level-front"),(19,"level-side-right"),(1,"top-down-front")]
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
for char in sys.argv[1:]:
    reg=json.load(open(f"{ROOT}/{char}/fla-registry.json"))
    by={c["nn"]:c for c in reg["cells"]}
    cols=[]
    for nn,label in WANT:
        c=by.get(nn)
        if not c or c.get("status")!="OK": cols.append((label,None)); continue
        src=Image.open(f"{CELLS}/{char}/cells/{c['source']}").convert("RGBA")
        # exploded canvas: pieces pushed from cell center
        cx,cy=src.width/2,src.height/2; F=0.55
        M=260; exp=Image.new("RGBA",(src.width+2*M,src.height+2*M),(0,0,0,0)); d=ImageDraw.Draw(exp)
        for p in sorted(c["pieces"],key=lambda p:p.get("z",0)):
            if "file" not in p: continue
            im=Image.open(f"{ROOT}/{char}/pieces/{p['file']}").convert("RGBA")
            ox,oy=p["offset"]; px,py=p["pivot_cell"]
            dx,dy=(px-cx)*F,(py-cy)*F
            exp.alpha_composite(im,(int(ox+dx+M),int(oy+dy+M)))
            d.ellipse([px+dx+M-4,py+dy+M-4,px+dx+M+4,py+dy+M+4],fill=(255,60,60,255))
            d.text((px+dx+M+6,py+dy+M-8),p["part"],fill=(255,255,120,255),font=font(20))
        cols.append((f"{label} cell{nn:02d} diff={c['reassembly_diff_px']}",(src,exp)))
    CW,CH=560,1500
    sheet=Image.new("RGB",(CW*3,CH+70),(24,24,32)); d=ImageDraw.Draw(sheet)
    d.text((16,14),f"{char} FLA pieces exploded (red dot=pivot)  registered {len(by)}/40",fill=(255,255,255),font=font(30))
    for i,(label,pair) in enumerate(cols):
        x=i*CW; d.text((x+14,52),label,fill=(160,220,255),font=font(24))
        if pair is None:
            d.text((x+14,120),"OWED - not extracted yet",fill=(255,120,120),font=font(26)); continue
        src,exp=pair
        for j,im in enumerate(pair):
            t=im.copy(); t.thumbnail((CW-20,(CH-40)//2))
            bg=Image.new("RGBA",t.size,(40,40,52,255)); bg.alpha_composite(t)
            sheet.paste(bg.convert("RGB"),(x+10,90+j*((CH-40)//2)))
    os.makedirs(f"{ROOT}/{char}/proof",exist_ok=True)
    out=f"{ROOT}/{char}/proof/exploded-proof.jpg"; sheet.save(out,quality=88); print(out,sheet.size)
