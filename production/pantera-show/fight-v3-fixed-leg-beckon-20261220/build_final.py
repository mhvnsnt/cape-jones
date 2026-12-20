import subprocess, os, math, glob
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
SRC="/home/hatch/workspace/cape32-clips-in-chat-20261220/01-cape-jones-vs-pantera-fight-v2-tekken2d.mp4"
ALL6="/home/hatch/workspace/cape32-clips-in-chat-20261220/02-pantera-all6-motion.mp4"
OUT="/var/tmp/fightfix2"
for d in ["frames","all6f","scene"]: os.makedirs(f"{OUT}/{d}",exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",SRC,OUT+"/frames/f%04d.jpg"],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",ALL6,OUT+"/all6f/f%04d.jpg"],check=True)
hand=Image.open("/home/hatch/workspace/cape-jones-rig/sliced/Hand_3_Open.png").convert("RGBA")
leglow=Image.open("/home/hatch/workspace/cape-jones-rig/cut-limbs-v7c/Leg_Back_Lower.png").convert("RGBA")
fs=sorted(glob.glob(OUT+"/frames/*.jpg"))
for idx,path in enumerate(fs):
    im=Image.open(path).convert("RGB")
    if 14<=idx<=68:
        arr=np.asarray(im).astype(int); reg=arr[150:320,430:640]
        mask=(reg[:,:,0]>200)&(reg[:,:,1]>200)&(reg[:,:,2]>200); ys,xs=np.nonzero(mask)
        if len(xs)>50:
            xmax=xs.max(); sel=xs>xmax-45; cx=int(430+xs[sel].mean()); cy=int(150+ys[sel].mean())
            ImageDraw.Draw(im).ellipse([cx-26,cy-26,cx+26,cy+26],fill=(38,28,78))
            ang=-18+22*math.sin((idx-14)*0.55)
            h=hand.resize((54,74),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC)
            im.paste(h,(cx-h.width//2,cy-h.height//2),h)
    if idx<=68:
        poly=[(355,535),(460,460),(500,485),(430,595),(350,595)]
        mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).polygon(poly,fill=255)
        grad=Image.new('RGB',im.size); gd=ImageDraw.Draw(grad)
        for yy in range(im.height):
            t=max(0,min(1,(yy-500)/95)); gd.line([(0,yy),(im.width,yy)],fill=(int(16+36*t),int(14+24*t),int(40+52*t)))
        im.paste(grad,(0,0),mask)
        leg=leglow.resize((58,106),Image.LANCZOS)
        im.paste(leg,(402,484),leg); im.paste(leg,(448,484),leg)
    im.save(path,quality=92)
subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-i",OUT+"/frames/f%04d.jpg","-i",SRC,"-map","0:v","-map","1:a?","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT+"/cape-jones-vs-pantera-fight-v3-fixed-leg-beckon-20261220.mp4"],check=True)
plate=Image.open(fs[200]).convert("RGB").resize((1280,720)); d=ImageDraw.Draw(plate)
for y in range(215,720):
    t=(y-215)/505; d.line([(0,y),(1280,y)],fill=(int(40+50*t),int(26+30*t),int(86+60*t)))
afs=sorted(glob.glob(OUT+"/all6f/*.jpg"))
for idx,path in enumerate(afs):
    src=Image.open(path).convert("RGB"); canvas=plate.copy()
    for c in range(6):
        col=c%3; row=c//3
        cell=src.crop((col*360,row*510+55,(col+1)*360,(row+1)*510-18))
        a=np.asarray(cell).astype(int); dist=np.sqrt(((a-np.array([34,40,54]))**2).sum(axis=2))
        lab,n=ndimage.label(dist<20)
        border=set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]])))-{0}
        isbg=np.isin(lab,list(border)) if border else dist<20
        alpha=np.where(ndimage.binary_fill_holes(~isbg),255,0).astype('uint8')
        fig=Image.fromarray(np.dstack([a.astype('uint8'),alpha]),'RGBA')
        bbox=fig.getchannel('A').getbbox()
        if not bbox: continue
        fig=fig.crop(bbox); scale=330/fig.height
        fig=fig.resize((max(1,int(fig.width*scale)),330),Image.LANCZOS)
        canvas.paste(fig,(18+c*202,720-330-24),fig)
    canvas.save(f"{OUT}/scene/f{idx:04d}.jpg",quality=92)
subprocess.run(["ffmpeg","-y","-v","error","-framerate","12","-i",OUT+"/scene/f%04d.jpg","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",OUT+"/pantera-all6-in-scene-no-square-crop-20261220.mp4"],check=True)
print("done",len(fs),len(afs))
