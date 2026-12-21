#!/usr/bin/env python3
"""Cape Jones 3D attires -> 2D FLA 40 cells. Attire1 Tripo built; Attire2 staged blanks 0/40."""
import json, os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT=os.path.expanduser("~/workspace/cape-jones-attires-2d-dec20")
LABELS=json.load(open(os.path.expanduser("~/workspace/cape-spherical-labels-dec20/spherical-40-cell-labels.json")))["cells"]
YAWS=["front","front-right-corner","right-side","back-right-corner","back","back-left-corner","left-side","front-left-corner"]
# row order in labels: top-down, high, level, low, bottom-up (8 each)
def flood_alpha(im, thresh=242):
    import cv2
    rgb=np.array(im.convert("RGB"))
    gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    _,bw=cv2.threshold(gray,thresh,255,cv2.THRESH_BINARY)
    mask=np.zeros((bw.shape[0]+2,bw.shape[1]+2),np.uint8)
    ff=bw.copy()
    cv2.floodFill(ff,mask,(0,0),128)
    alpha=np.where(ff==128,0,255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb,alpha]),"RGBA")

def components(im_rgba, min_area=800):
    alpha=np.array(im_rgba)[:,:,3]>10
    h,w=alpha.shape; seen=np.zeros_like(alpha); comps=[]
    # column-gap segmentation is safer for row sheets: use connected comps via scipy if avail
    try:
        from scipy import ndimage
        lab,n=ndimage.label(alpha)
        for i in range(1,n+1):
            ys,xs=np.where(lab==i)
            if len(xs)>=min_area: comps.append((xs.min(),ys.min(),xs.max()+1,ys.max()+1,len(xs)))
    except Exception as e:
        print("scipy fail",e)
    return sorted(comps)

def cut_sheet(path, expect=8):
    im=flood_alpha(Image.open(path))
    alpha=np.array(im)[:,:,3]>10
    col=alpha.sum(axis=0)
    # find gaps (col==0 runs) and split into expect clusters at widest interior gaps
    gaps=[]; i=0
    while i<len(col):
        if col[i]==0:
            j=i
            while j<len(col) and col[j]==0: j+=1
            gaps.append((j-i,i,j)); i=j
        else: i+=1
    # cuts at column-projection minima near expected boundaries (figures may touch)
    cuts=[]
    for k in range(1,expect):
        c=int(im.width*k/expect); lo=max(10,c-im.width//(expect*2)); hi=min(im.width-10,c+im.width//(expect*2))
        cuts.append(lo+int(np.argmin(col[lo:hi])))
    bounds=[0]+cuts+[im.width]
    figs=[]
    for k in range(expect):
        seg=im.crop((bounds[k],0,bounds[k+1],im.height))
        bb=seg.getbbox()
        figs.append(seg.crop(bb) if bb else seg)
    print(path, im.size, "cuts", cuts, [f.size for f in figs], flush=True)
    return figs

def normalize(fig, H=1400, baseline=1460, W=1100, canvas_h=1520):
    bbox=fig.getbbox()
    fig=fig.crop(bbox)
    scale=H/fig.height
    nw=max(1,int(round(fig.width*scale)))
    if nw>W-40:
        scale=(W-40)/fig.width; nw=W-40; nh=int(round(fig.height*scale))
    else: nh=H
    fig=fig.resize((nw,nh), Image.LANCZOS)
    canvas=Image.new("RGBA",(W,canvas_h),(0,0,0,0))
    canvas.alpha_composite(fig,((W-nw)//2, baseline-nh))
    return canvas

cells={}  # cell_id -> (image, source, defect)
# LEVEL 17-24 from no-pupils measured directions
lvl_map=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
for i,name in enumerate(lvl_map):
    p=os.path.expanduser(f"~/workspace/cape-jones-nopupils-rig-dec20/directions-nopupils/cape-jones-{name}-nopupils.png")
    cells[17+i]=(normalize(Image.open(p).convert("RGBA")),"measured no-pupils 8-dir (cape-jones-nopupils-rig-dec20)","")
# HIGH 9-16 from generated sheet A (prompted top-down, pitch came out mild-high; honest)
sheetA=f"{ROOT}/sheets/media-generation-identity-locked-2d-cartoon-ani-0-e55d90ce-8830-431e-a5a1-e540c00474ea.webp"
for i,fig in enumerate(cut_sheet(sheetA)):
    cells[9+i]=(normalize(fig),"generated sheet A Dec20 (identity-locked, white eyes)","pitch mild: reads high-angle not top-down; assigned to high row")
# LOW 25-32 generated sheet B
sheetB=f"{ROOT}/sheets/media-generation-identity-locked-2d-cartoon-ani-0-6beab1f2-c18b-435e-9d87-bab614985253.webp"
for i,fig in enumerate(cut_sheet(sheetB)):
    cells[25+i]=(normalize(fig),"generated sheet B Dec20 low row","pitch mild low-angle")
# BOTTOM-UP 33-40 generated sheet C
sheetC=f"{ROOT}/sheets/media-generation-2d-cartoon-animation-model-she-0-c10af1f3-7681-4f24-b267-893898541f12.webp"
for i,fig in enumerate(cut_sheet(sheetC)):
    cells[33+i]=(normalize(fig),"generated sheet C Dec20 bottom-up row","boots oversized by foreshortening; design otherwise locked")
# TOP-DOWN 1-8 from held pitch sheet row1 (5 figs) + baked flips for left yaws
held=Image.open(f"{ROOT}/refs/held-pitch-sheet.jpg")
row1=held.crop((0,0,held.width,int(held.height*0.36)))
row1.save("/tmp/row1.jpg")
figs=cut_sheet("/tmp/row1.jpg",expect=5)
print("held row1 figs",len(figs))
# order: front, 3qFR, sideR, 3qBR, back
order=[0,1,2,3,4]
for idx,fi in enumerate(order):
    cells[1+idx]=(normalize(figs[fi]),"held spherical pitch sheet row1 (cape-spherical-rig-dec20, NOT APPROVED)","pitch reads high/top-down intermediate")
# flips: back-left = flip back-right(3), left side=flip sideR(2), front-left=flip 3qFR(1)
cells[6]=(normalize(figs[3].transpose(Image.FLIP_LEFT_RIGHT)),"baked vertical-axis flip of held 3q-back-right","mirror baked, never runtime negative scale")
cells[7]=(normalize(figs[2].transpose(Image.FLIP_LEFT_RIGHT)),"baked vertical-axis flip of held side-right","mirror baked")
cells[8]=(normalize(figs[1].transpose(Image.FLIP_LEFT_RIGHT)),"baked vertical-axis flip of held 3q-front-right","mirror baked")

manifest={"attire":"attire1-cape-jones-tripo","display_name":"Cape Jones (Tripo)",
 "source_3d":"western-heart roster/cyborg-x/ATTIRE-SLOTS.md slot1 game/assets/models/cape-jones.glb DEFAULT; cape-jones 3d-assets/cape-jones-tripo round8",
 "pivot":{"canvas":[1100,1520],"height":1400,"baseline":1460,"center_x":550,"normalization":"similarity only (uniform scale+translation)"},
 "eyes":"90% white, no pupils default; pupils = expression swap only (pupils-approved version separate)",
 "layer_law":"front/3Q-front/side arms front of torso, cape behind; back/3Q-back cape TOP layer covering back",
 "cells":[]}
gate={"attire1_cells":0,"attire2_cells":0,"checks":[]}
for lab in LABELS:
    n=lab["cell"]; im,src,defect=cells[n]
    fname=f"{lab['id']}.png"
    im.save(f"{ROOT}/attire1-tripo/cells/{fname}",compress_level=1)
    a=np.array(im)[:,:,3]
    border=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
    ys=np.where(a>10)[0]; height=int(ys.max()-ys.min()+1)
    # FLA pieces: overlapping bands head/torso/pelvis/legs + cape-color piece
    bands={"head":(0,430),"torso":(360,900),"pelvis":(830,1080),"legs":(1010,1520)}
    piece_info={}
    os.makedirs(f"{ROOT}/attire1-tripo/pieces/{lab['id']}",exist_ok=True)
    for pname,(y0,y1) in bands.items():
        piece=im.crop((0,y0,1100,y1)); piece.save(f"{ROOT}/attire1-tripo/pieces/{lab["id"]}/{pname}.png",compress_level=1)
        piece_info[pname]={"offset":[0,y0],"size":[1100,y1-y0]}
    # GP color overlay: ink red, shadow blue, silhouette edge green on dimmed figure
    rgb=np.array(im.convert("RGB")).astype(float); alpha=a>10
    lum=rgb.mean(axis=2)
    base=(rgb*0.35+160).astype(np.uint8)
    base[~alpha]=255
    base[alpha & (lum<70)]=[255,0,0]
    base[alpha & (lum>=70) & (lum<150)]=[0,80,255]
    edge=np.zeros_like(alpha); edge[1:,:]|=alpha[1:]&~alpha[:-1]; edge[:-1,:]|=alpha[:-1]&~alpha[1:]
    edge[:,1:]|=alpha[:,1:]&~alpha[:,:-1]; edge[:,:-1]|=alpha[:,:-1]&~alpha[:,1:]
    base[edge]=[0,200,0]
    Image.fromarray(base).resize((550,760)).save(f"{ROOT}/attire1-tripo/gp/{lab['id']}-gp.jpg",quality=88)
    manifest["cells"].append({**lab,"file":f"cells/{fname}","pieces":piece_info,"gp":f"gp/{lab['id']}-gp.jpg",
      "source":src,"defect":defect,"border_alpha_max":border,"figure_height_px":height,"status":"built NOT APPROVED pending owner verdict"})
    gate["checks"].append({"cell":n,"border_alpha_max":border,"height":height,"pass":border==0 and height>=1300})
    gate["attire1_cells"]+=1
json.dump(manifest,open(f"{ROOT}/attire1-tripo/attire-swap-manifest.json","w"),indent=1)

# Attire2 manifest 0/40
a2={"attire":"attire2-female-reskin-staged","display_name":"Attire 2 (female-universe reskin, staged pieces only)",
 "source_3d":"cape-jones 3d-assets/attire2-pieces/README.md: STAGED not built into an attire; 15 unfitted blank pieces, placeholder colors, fit onto Alisa model owed",
 "cells_built":0,"cells_total":40,"status":"0/40 MISSING - no built 3D attire exists to convert; proof image is placeholder blanks, never presented as finished attire",
 "cells":[{**lab,"status":"missing - attire not built in 3D yet"} for lab in LABELS]}
json.dump(a2,open(f"{ROOT}/attire2-female-reskin-staged/attire-swap-manifest.json","w"),indent=1)
gate["attire2_cells"]=0
json.dump(gate,open(f"{ROOT}/proof/gate.json","w"),indent=1)

# Proof sheet 5 rows x 8 labeled
cw,ch=300,430
sheet=Image.new("RGB",(cw*8,ch*5),(245,245,245)); d=ImageDraw.Draw(sheet)
for lab in LABELS:
    n=lab["cell"]; r=(n-1)//8; c=(n-1)%8
    im=cells[n][0].copy(); im.thumbnail((cw-16,ch-46))
    bg=Image.new("RGBA",(cw,ch),(255,255,255,255)); bg.alpha_composite(im,((cw-im.width)//2,34))
    sheet.paste(bg.convert("RGB"),(c*cw,r*ch)); d.rectangle([c*cw,r*ch,(c+1)*cw-1,(r+1)*ch-1],outline=(180,180,180))
    d.text((c*cw+8,r*ch+8),f"{n} {lab['layman']}",fill=(0,0,0))
sheet.save(f"{ROOT}/proof/attire1-tripo-40cell-sheet.jpg",quality=90)
# GP sheet
gs=Image.new("RGB",(275*8,380*5),(255,255,255))
for lab in LABELS:
    n=lab["cell"]; r=(n-1)//8; c=(n-1)%8
    gs.paste(Image.open(f"{ROOT}/attire1-tripo/gp/{lab['id']}-gp.jpg").resize((275,380)),(c*275,r*380))
gs.save(f"{ROOT}/proof/attire1-tripo-gp-sheet.jpg",quality=88)
# turntable: level row then pitch sweep at front yaw, labeled frames
frames=[]
seq=[17,18,19,20,21,22,23,24,1,9,17,25,33,5,13,21,29,37]
for n in seq:
    lab=LABELS[n-1]; im=cells[n][0]
    fr=Image.new("RGB",(550,820),(250,250,250)); t=im.copy(); t.thumbnail((520,740))
    fr.paste(t,( (550-t.width)//2,60),t); ImageDraw.Draw(fr).text((16,16),f"Attire1 Tripo cell {n}: {lab['layman']}",fill=(0,0,0))
    frames.append(fr)
frames[0].save(f"{ROOT}/proof/attire1-tripo-turntable.gif",save_all=True,append_images=frames[1:],duration=450,loop=0)
print("done",gate["attire1_cells"],"/40 attire1;",gate["attire2_cells"],"/40 attire2")
print("gate pass",sum(c["pass"] for c in gate["checks"]),"/40")
