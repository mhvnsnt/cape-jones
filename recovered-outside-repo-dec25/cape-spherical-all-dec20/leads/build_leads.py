import os, json, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
_orig_save=Image.Image.save
def _fast_save(self,fp,**k):
    if str(fp).endswith(".png"): k.setdefault("compress_level",0)
    return _orig_save(self,fp,**k)
Image.Image.save=_fast_save
ROOT=os.path.expanduser("~/workspace/cape-spherical-all-dec20/leads")
YAW=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
PITCH=[(60,"p60-topdown"),(30,"p30-high"),(0,"p0-level"),(-30,"m30-low"),(-60,"m60-bottomup")]
SHEETS={"brotherman":"sheets/media-generation-identity-locked-2d-cartoon-ani-0-a144cf9c-b5c2-4679-bd91-d2b6f011f8cd.webp",
"cape-jones":"sheets/media-generation-identity-locked-2d-cartoon-ani-0-a3ddf5ae-ceba-498c-bc86-3b9f9c69e81f.webp"}
LIB={"brotherman":"sheets/media-generation-identity-locked-2d-cartoon-ani-0-8c477c4a-1004-4bc6-9742-020fac532fa0.webp",
"cape-jones":"sheets/media-generation-identity-locked-2d-cartoon-ani-0-95e36b08-9908-47a2-a441-c0cf188224e7.webp"}
LEVEL={"brotherman":[f"~/workspace/cape-measure-rig-dec20/corrected/brotherman/0{i+1}-{n}.png" for i,n in enumerate(["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"])],
"cape-jones":[os.path.expanduser(f"~/workspace/cape-measure-rig-dec20/corrected/cape-jones/cape-jones-{n}.png") for n in YAW]}
LEVEL["brotherman"]=[os.path.expanduser(p) for p in LEVEL["brotherman"]]
def font(s,b=True):
    try:return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf",s)
    except:return ImageFont.load_default()
def cutout(im):
    a=np.asarray(im.convert("RGB")).astype(np.int16)
    near=(a.min(2)>232)&((a.max(2)-a.min(2))<28)
    lab,n=ndimage.label(near)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    alpha=np.where(np.isin(lab,list(border)),0,255).astype(np.uint8)
    return Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
def bbox(im):
    a=np.asarray(im.getchannel("A"))>12
    ys,xs=np.where(a)
    if len(xs)==0: return None
    return (int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
def normalize(fig,W=800,H=1200,target_h=1120,baseline=1168,max_w=736):
    bb=bbox(fig); fig=fig.crop(bb)
    s=min(target_h/fig.height,max_w/fig.width)
    nw,nh=max(1,round(fig.width*s)),max(1,round(fig.height*s))
    fig=fig.resize((nw,nh),Image.BILINEAR)
    canvas=Image.new("RGBA",(W,H),(0,0,0,0))
    x=(W-nw)//2; y=baseline-nh
    canvas.alpha_composite(fig,(x,y))
    return canvas,{"src_bbox":list(bb),"scale":round(s,4),"placed":[x,y,nw,nh],"height_px":nh}
def grid_cells(path,cols,rows):
    im=Image.open(os.path.join(ROOT,path)).convert("RGB")
    fig=cutout(im); a=np.asarray(fig.getchannel("A"))>12
    lab,n=ndimage.label(a); counts=np.bincount(lab.ravel())
    comps=[]
    objs=ndimage.find_objects(lab)
    for i,sl in enumerate(objs,1):
        if sl is None or counts[i]<0.002*a.size: continue
        comps.append(((sl[0].start+sl[0].stop)/2,(sl[1].start+sl[1].stop)/2,i,sl[1].start,sl[0].start,sl[1].stop,sl[0].stop))
    print(path,"components",len(comps),"expected",cols*rows,flush=True)
    comps.sort(key=lambda c:(int(c[0]//(im.height/rows)),c[1]))
    cells=[]
    arr=np.asarray(fig)
    for r in range(rows):
        row=[]
        for c in range(cols):
            idx=r*cols+c
            if idx<len(comps):
                _,_,i,x0,y0,x1,y1=comps[idx]
                crop=arr[y0:y1,x0:x1].copy(); crop[:,:,3]=np.where(lab[y0:y1,x0:x1]==i,crop[:,:,3],0)
                row.append(Image.fromarray(crop,"RGBA"))
            else:
                row.append(Image.new("RGBA",(10,10),(0,0,0,0)))
        cells.append(row)
    return cells
registry={"standard":"full-spherical-8yaw-x-5pitch=40/character","status":"NOT APPROVED pending owner verdict",
"canvas":[800,1200],"baseline_y":1168,"target_height_px":1120,
"master_dial":"scroll (yaw,pitch): swap whole registered cell, same canvas/pivot/scale, no rescale; swaps ride z-layers below",
"z_layers":{"cape_back":0,"leg_far":10,"arm_far":20,"torso":30,"pelvis":35,"leg_near":40,"head":50,"arm_near_front_law":60,"hand":70,"expression_brows_eyes":80,"expression_mouth":81},
"characters":{}}
gate={"status":"NOT APPROVED pending owner verdict","characters":{}}
allcells={}
for char in ["brotherman","cape-jones"]:
    os.makedirs(f"{ROOT}/cells/{char}",exist_ok=True)
    pitch_rows=grid_cells(SHEETS[char],5,4)  # rows p60,p30,m30,m60 ; cols front..back (right side)
    rowmap={60:pitch_rows[0],30:pitch_rows[1],-30:pitch_rows[2],-60:pitch_rows[3]}
    cells={}
    for deg,pname in PITCH:
        for yi,yaw in enumerate(YAW):
            if deg==0:
                fig=Image.open(LEVEL[char][yi]).convert("RGBA"); src="existing measured 8dir level row"; mirror=False
            elif yi<=4:
                fig=rowmap[deg][yi]; src="generated pitch sheet 2026-12-20 (eye-checked)"; mirror=False
            else:
                src_yi={5:3,6:2,7:1}[yi]
                fig=rowmap[deg][src_yi].transpose(Image.FLIP_LEFT_RIGHT); src=f"baked vertical-axis mirror of {YAW[src_yi]}"; mirror=True
            norm,meta=normalize(fig)
            fn=f"cells/{char}/{pname}__yaw{yi*45:03d}-{yaw}.png"
            norm.save(os.path.join(ROOT,fn))
            a=np.asarray(norm.getchannel("A"))
            border=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
            # interior transparent holes fully enclosed by alpha
            lab,n=ndimage.label(a[::4,::4]<=12)
            border_ids=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
            counts=np.bincount(lab.ravel()); holes=[int(counts[i]) for i in range(1,n+1) if i not in border_ids and counts[i]>50]
            cells[f"{pname}/{yaw}"]={"file":fn,"yaw_deg":yi*45,"pitch_deg":deg,"source":src,"baked_mirror":mirror,
              "pivot":[400,1168],"scale":1.0,"z":30,**meta,"border_alpha_max":border,
              "interior_transparent_holes_px":sorted(holes,reverse=True)[:6]}
    allcells[char]=cells
    hs=[c["height_px"] for c in cells.values()]
    gate["characters"][char]={"cell_count":len(cells),"expected":40,
      "per_pitch":{p:sum(1 for k in cells if k.startswith(p)) for _,p in PITCH},
      "per_yaw":{y:sum(1 for k in cells if k.endswith("/"+y)) for y in YAW},
      "border_alpha_max_overall":max(c["border_alpha_max"] for c in cells.values()),
      "height_px_min":min(hs),"height_px_max":max(hs),
      "height_deviation_pct_vs_1120":round(100*max(abs(h-1120) for h in hs)/1120,2),
      "width_limited_cells":[k for k,c in cells.items() if c["height_px"]<1080]}
    registry["characters"][char]={"cells":cells}
    print(char,"cells",len(cells),gate["characters"][char])
# ---- FLA registered pieces: level+high+low rows, all 8 yaw, 500x750 registered canvases
ZONES={"head":(0,0,1,.24,50),"torso":(0,.20,1,.50,30),"arm_left":(0,.20,.30,.66,60),"arm_right":(.70,.20,1,.66,60),
"pelvis":(.18,.46,.82,.64,35),"leg_left":(0,.58,.52,1,40),"leg_right":(.48,.58,1,1,40)}
for char in allcells:
    pieces={}
    for pname in ["p30-high","p0-level","m30-low"]:
        for yaw in YAW:
            cell=Image.open(os.path.join(ROOT,allcells[char][f"{pname}/{yaw}"]["file"])).resize((400,600),Image.BILINEAR)
            bb=bbox(cell); x0,y0,x1,y1=bb; w,h=x1-x0,y1-y0
            for zname,(zx0,zy0,zx1,zy1,z) in ZONES.items():
                mask=Image.new("L",(400,600),0); d=ImageDraw.Draw(mask)
                d.rectangle([x0+zx0*w,y0+zy0*h,x0+zx1*w,y0+zy1*h],fill=255)
                piece=cell.copy(); piece.putalpha(Image.composite(cell.getchannel("A"),Image.new("L",(400,600),0),mask))
                if not bbox(piece): continue
                fn=f"pieces/{char}/{pname}__{yaw}__{zname}.png"; os.makedirs(os.path.dirname(os.path.join(ROOT,fn)),exist_ok=True)
                piece.save(os.path.join(ROOT,fn))
                pieces[f"{pname}/{yaw}/{zname}"]={"file":fn,"canvas":[400,600],"pivot":[200,584],"scale":0.5,"z":z,"registered_to_cell":True}
            # identity piece: cape (dark) / bandana (pink in head zone), color-segmented from generated art
            arr=np.asarray(cell).astype(int); alpha=arr[:,:,3]>12
            if char=="cape-jones": sel=alpha&(arr[:,:,:3].max(2)<70); pname2="cape_top_layer"
            else:
                sel=alpha&(arr[:,:,0]>180)&(arr[:,:,1]<130)&(arr[:,:,2]>110)
                yy=np.arange(600)[:,None]; sel&=yy<(y0+0.24*h); pname2="pink_bandana"
            piece=cell.copy(); piece.putalpha(Image.fromarray(np.where(sel,arr[:,:,3],0).astype(np.uint8)))
            if bbox(piece):
                fn=f"pieces/{char}/{pname}__{yaw}__{pname2}.png"; piece.save(os.path.join(ROOT,fn))
                pieces[f"{pname}/{yaw}/{pname2}"]={"file":fn,"canvas":[400,600],"pivot":[200,584],"scale":0.5,"z":0 if char=="cape-jones" else 55,"registered_to_cell":True}
    registry["characters"][char]["fla_pieces_registered"]=pieces
    gate["characters"][char]["fla_piece_count"]=len(pieces)
    print(char,"pieces",len(pieces))
# ---- libraries
EXPR=["neutral","grin","angry","surprised","shout","determined"]
HANDS=["back-fist-dorsal","palm-open","side","point","thumbs-up","claw-open"]
POSES=["idle","walk","fight-stance","point","flex","run"]
LOOK=["look-up","look-down","look-left","look-right","head-3q-right","head-side-right"]
for char in allcells:
    rows=grid_cells(LIB[char],6,4); lib={}
    cats=[("expressions",EXPR,rows[0],600,600),("hands_right",HANDS,rows[1],600,600),("poses",POSES,rows[2],800,1200),("look_directions",LOOK,rows[3],600,600)]
    for cat,names,figs,W,H in cats:
        for name,fig in zip(names,figs):
            norm,meta=normalize(fig,W,H,target_h=int(H*.92),baseline=int(H*.97),max_w=int(W*.92))
            fn=f"library/{char}/{cat}/{name}.png"; os.makedirs(os.path.dirname(os.path.join(ROOT,fn)),exist_ok=True)
            norm.save(os.path.join(ROOT,fn))
            lib[f"{cat}/{name}"]={"file":fn,"canvas":[W,H],"pivot":[W//2,int(H*.97)],"scale":1.0,"z":70 if cat.startswith("hands") else 50,**meta}
            if cat=="hands_right":  # other hand = baked mirror, same pivot/scale
                m=norm.transpose(Image.FLIP_LEFT_RIGHT); fn2=f"library/{char}/hands_left/{name}.png"
                os.makedirs(os.path.dirname(os.path.join(ROOT,fn2)),exist_ok=True); m.save(os.path.join(ROOT,fn2))
                lib[f"hands_left/{name}"]={"file":fn2,"canvas":[W,H],"pivot":[W//2,int(H*.97)],"scale":1.0,"z":70,"baked_mirror_of":fn}
            if cat=="expressions":  # brows/eyes + mouth sub-swaps, registered bands of the same head
                bb=bbox(norm); x0,y0,x1,y1=bb; hh=y1-y0
                for sub,(a,b,z) in {"brows-eyes":(.30,.52,80),"mouth":(.58,.82,81)}.items():
                    mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).rectangle([x0,y0+a*hh,x1,y0+b*hh],fill=255)
                    piece=norm.copy(); piece.putalpha(Image.composite(norm.getchannel("A"),Image.new("L",(W,H),0),mask))
                    fn3=f"library/{char}/expression_parts/{name}__{sub}.png"; os.makedirs(os.path.dirname(os.path.join(ROOT,fn3)),exist_ok=True)
                    piece.save(os.path.join(ROOT,fn3))
                    lib[f"expression_parts/{name}__{sub}"]={"file":fn3,"canvas":[W,H],"pivot":[W//2,int(H*.97)],"scale":1.0,"z":z,"registered_to_expression_head":True}
    registry["characters"][char]["swap_library"]=lib
    gate["characters"][char]["library_count"]=len(lib)
    print(char,"library",len(lib))
# head chart individual heads from all 40 cells (registered crop info)
for char in allcells:
    heads={}
    for key,c in allcells[char].items():
        cell=Image.open(os.path.join(ROOT,c["file"])); bb=bbox(cell)
        head=cell.crop((bb[0],bb[1],bb[2],bb[1]+int(.24*(bb[3]-bb[1]))))
        fn=f"library/{char}/head_chart/{key.replace('/','__')}.png"; os.makedirs(os.path.dirname(os.path.join(ROOT,fn)),exist_ok=True)
        head.save(os.path.join(ROOT,fn))
        heads[key]={"file":fn,"neck_pivot_in_cell":[400,bb[1]+int(.24*(bb[3]-bb[1]))],"scale":1.0,"z":50}
    registry["characters"][char]["head_chart_40"]=heads
# ---- contact sheets 8x5 + GP color computed overlay + library contacts
def contact(char):
    cw,chh=300,470; im=Image.new("RGB",(cw*8,chh*5+70),(24,24,34)); d=ImageDraw.Draw(im)
    d.text((20,15),f"{char.upper()} SPHERICAL 8 YAW x 5 PITCH = 40 CELLS  NOT APPROVED",fill=(255,255,140),font=font(30))
    for ri,(deg,pname) in enumerate(PITCH):
        for yi,yaw in enumerate(YAW):
            cell=Image.open(os.path.join(ROOT,allcells[char][f"{pname}/{yaw}"]["file"]))
            thumb=cell.copy(); thumb.thumbnail((cw-16,chh-46))
            x,y=yi*cw+(cw-thumb.width)//2,70+ri*chh+30
            bg=Image.new("RGBA",thumb.size,(245,245,245,255)); bg.alpha_composite(thumb); im.paste(bg.convert("RGB"),(x,y))
            d.text((yi*cw+8,70+ri*chh+6),f"{yaw} {deg:+d}",fill=(180,255,200),font=font(17))
    im.save(f"{ROOT}/proof/{char}-spherical-40cell-contact.jpg",quality=90); return im
def gp(im,path):
    a=np.asarray(im).astype(int); lum=a.mean(2); sat=a.max(2)-a.min(2)
    out=(a*0.42+145).astype(np.uint8)
    out[(lum>=70)&(lum<155)&(sat<95)]=(60,90,255)   # blue shadow
    out[(lum>205)&(sat>35)]=(255,140,0)             # orange highlight
    out[lum<70]=(0,220,255)                          # cyan ink/outline
    edge=np.zeros(lum.shape,bool); edge[1:,:]|=np.abs(np.diff(lum,axis=0))>60; edge[:,1:]|=np.abs(np.diff(lum,axis=1))>60
    out[edge&(lum>=70)]=(255,0,200)                  # magenta inner lines
    Image.fromarray(out).save(path,quality=90)
for char in allcells:
    im=contact(char); gp(im,f"{ROOT}/proof/{char}-spherical-40cell-gp-color.jpg")
    # library contact
    lib=registry["characters"][char]["swap_library"]; keys=list(lib)
    cols=6; cw,chh=300,330; rowsn=(len(keys)+cols-1)//cols
    im2=Image.new("RGB",(cw*cols,chh*rowsn+60),(24,24,34)); d=ImageDraw.Draw(im2)
    d.text((20,12),f"{char.upper()} SWAP LIBRARY {len(keys)}  NOT APPROVED",fill=(255,255,140),font=font(28))
    for i,k in enumerate(keys):
        t=Image.open(os.path.join(ROOT,lib[k]["file"])); t.thumbnail((cw-16,chh-44))
        x,y=(i%cols)*cw+(cw-t.width)//2,60+(i//cols)*chh+32
        bg=Image.new("RGBA",t.size,(245,245,245,255)); bg.alpha_composite(t); im2.paste(bg.convert("RGB"),(x,y))
        d.text(((i%cols)*cw+6,60+(i//cols)*chh+6),k[:38],fill=(180,255,200),font=font(15))
    im2.save(f"{ROOT}/proof/{char}-swap-library-contact.jpg",quality=90)
    gp(im2,f"{ROOT}/proof/{char}-swap-library-gp-color.jpg")
json.dump(registry,open(f"{ROOT}/registry/master-dial-registry.json","w"),indent=1)
json.dump(gate,open(f"{ROOT}/gate.json","w"),indent=1)
print(json.dumps(gate,indent=1))
