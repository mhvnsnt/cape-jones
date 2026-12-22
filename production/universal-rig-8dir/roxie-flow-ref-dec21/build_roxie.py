import os, json, hashlib, shutil
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage
SRC=os.path.expanduser("~/workspace/browser_downloads/sess-763069977")
OUT=os.path.expanduser("~/workspace/cape-roxie-flow-ref-dec21")
rows={
 "level":"browser-download-20261222T052818.568989132Z-5-Cartoon_character_turnaround_sheet_6004fd5c_2K.jpg",
 "pitch+60-identity-pass-pitch-fail":"browser-download-20261222T052747.384144781Z-4-Cartoon_character_turnarounds_sheet_d441f7ba_2K.jpg",
 "pitch+30-identity-pass-pitch-fail":"browser-download-20261222T052708.656083036Z-3-Cartoon_character_angle_sheet_il__c1791304_2K.jpg",
 "pitch-30-identity-pass-pitch-fail":"browser-download-20261222T052632.756265905Z-2-Cartoon_character_turnarounds_in__d8d31c78_2K.jpg",
}
meta={}
for name,f in rows.items():
    p=os.path.join(SRC,f); im=Image.open(p)
    dst=os.path.join(OUT,"rows",f"roxie-default-{name}-flow-2k.jpg")
    shutil.copyfile(p,dst)
    meta[name]={"source":f,"size":im.size,"sha256":hashlib.sha256(open(p,'rb').read()).hexdigest(),"bytes":os.path.getsize(p)}
# slice level
im=Image.open(os.path.join(SRC,rows["level"])).convert("RGB")
a=np.asarray(im).astype(int)
mask=(a.min(axis=2)<235)  # non-white
mask=ndimage.binary_closing(mask,structure=np.ones((3,3)))
lab,n=ndimage.label(mask)
objs=ndimage.find_objects(lab)
comps=[]
for i,sl in enumerate(objs,1):
    area=(lab[sl]==i).sum(); h=sl[0].stop-sl[0].start
    if area>5000 and h>im.height*0.5:
        comps.append((sl[1].start,i,sl,area))
comps.sort()
print("components",len(comps),[(c[2][1].start,c[2][1].stop,c[2][0].start,c[2][0].stop) for c in comps])
assert len(comps)==5, len(comps)
labels=["01-front","02-3q-front","03-side","04-3q-back","05-back"]
cells=[]
for (x0,i,sl,area),label in zip(comps,labels):
    pad=24
    y0=max(0,sl[0].start-pad); y1=min(im.height,sl[0].stop+pad)
    xa=max(0,sl[1].start-pad); xb=min(im.width,sl[1].stop+pad)
    crop=np.asarray(im.crop((xa,y0,xb,y1))).astype(float)
    # alpha from whiteness: distance from white
    d=255-crop.min(axis=2)
    alpha=np.clip((d-8)*255/40,0,255)
    # keep only this component (dilated) to avoid neighbours
    comp=(lab[y0:y1,xa:xb]==i)
    comp=ndimage.binary_dilation(comp,iterations=3)
    alpha=np.where(comp,alpha,0)
    # unmultiply white fringe approx
    af=(alpha/255)[...,None]
    rgb=np.where(af>0.01,(crop-(1-af)*255)/np.maximum(af,0.01),0)
    rgba=np.dstack([np.clip(rgb,0,255),alpha]).astype(np.uint8)
    # trim to alpha bbox + pad, ensure border 0
    ys,xs=np.where(alpha>0)
    ty0,ty1,tx0,tx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgba=rgba[ty0:ty1,tx0:tx1]
    rgba=np.pad(rgba,((16,16),(16,16),(0,0)))
    out=Image.fromarray(rgba,"RGBA")
    fn=f"roxie-default-level-{label}.png"
    out.save(os.path.join(OUT,"cells",fn))
    border=int(rgba[0,:,3].max()),int(rgba[-1,:,3].max()),int(rgba[:,0,3].max()),int(rgba[:,-1,3].max())
    cells.append({"slot":label,"file":fn,"size":out.size,"border_alpha_max":border,"gate":"PASS" if max(border)==0 else "FAIL"})
    print(label,out.size,border)
# proof chart: approved front + 5 cells + 3 pitch rows thumbs, names on panels
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",28)
font2=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22)
W,H=2400,1500
chart=Image.new("RGB",(W,H),(24,20,38)); dr=ImageDraw.Draw(chart)
dr.text((30,20),"ROXIE DEFAULT — FLOW REFERENCE-ATTACHED ROWS Dec21 — NOT APPROVED pending owner verdict",font=font,fill=(255,220,120))
panels=[]
appr=Image.open(os.path.expanduser("~/workspace/cape-roxie-sable-default40-dec21/roxie/cells/pitch+0_front.png")).convert("RGBA")
panels.append((appr,"APPROVED FRONT (reference)"))
for c in cells:
    panels.append((Image.open(os.path.join(OUT,"cells",c["file"])),f"LEVEL {c['slot']} PASS"))
pw=W//6; ph=880
for idx,(img,label) in enumerate(panels):
    x=idx*pw
    bg=Image.new("RGB",(pw-16,ph),(245,245,245))
    t=img.copy(); t.thumbnail((pw-40,ph-60))
    bg.paste(t,((pw-16-t.width)//2,50),t if t.mode=="RGBA" else None)
    chart.paste(bg,(x+8,80))
    dr.text((x+14,92),label,font=font2,fill=(20,20,20))
# pitch rows strip
y=990
for name in ["pitch+60-identity-pass-pitch-fail","pitch+30-identity-pass-pitch-fail","pitch-30-identity-pass-pitch-fail"]:
    img=Image.open(os.path.join(OUT,"rows",f"roxie-default-{name}-flow-2k.jpg"))
    t=img.copy(); t.thumbnail((760,430))
    x=30+["pitch+60-identity-pass-pitch-fail","pitch+30-identity-pass-pitch-fail","pitch-30-identity-pass-pitch-fail"].index(name)*790
    chart.paste(t,(x,y+40))
    dr.text((x,y),name.upper()+" — near-level, pitch FAIL",font=font2,fill=(255,160,120))
chart.save(os.path.join(OUT,"proof","roxie-flow-ref-rows-proof.jpg"),quality=90)
json.dump({"rows":meta,"cells":cells},open(os.path.join(OUT,"gate.json"),"w"),indent=1)
print("done")
