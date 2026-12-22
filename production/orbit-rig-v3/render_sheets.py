#!/usr/bin/env python3
"""Cape Jones orbit-face sheet renderer — Python port of index.html orbit math.
Clean alpha, no square crop (transparent margins, shaped silhouette)."""
import math, os
from PIL import Image, ImageDraw
D=math.pi/180
A={'eyeL':(-23,13),'eyeR':(23,13),'browL':(-23,28),'browR':(23,28),'nose':(0,-3),'mouth':(0,-25),'earL':(-80,3),'earR':(80,3)}
def orbit(lon,lat,yaw,pitch):
    lo,la=(lon+yaw)*D,lat*D
    px,py,pz=math.sin(lo)*math.cos(la),math.sin(la),math.cos(lo)*math.cos(la)
    p=pitch*D; y2=py*math.cos(p)-pz*math.sin(p); z2=py*math.sin(p)+pz*math.cos(p)
    return px,y2,z2,max(.12,math.sqrt(max(0,1-px*px))),-px*.45
def bucket(y):
    y=abs(((y+180)%360)-180); return 'front' if y<25 else '3Q' if y<65 else 'profile' if y<115 else 'back3Q' if y<155 else 'back'
def head(size,yaw,pitch,eyes='open',mouth='smile'):
    im=Image.new('RGBA',(size,size),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx,cy,r=size/2,size*.46,size*.36
    d.polygon([(cx-r*.95,cy+r*1.25),(cx+r*.95,cy+r*1.25),(cx+r*.8,cy+r*1.45),(cx-r*.8,cy+r*1.45)],fill=(232,232,238,255))
    for s in(-1,1):
        ex,ey,ez,fore,_=orbit(s*80,3,yaw,pitch)
        if ez>-.25: d.ellipse([cx+ex*r-r*.13*fore,cy-ey*r-r*.2,cx+ex*r+r*.13*fore,cy-ey*r+r*.2],fill=(221,221,230,255))
    d.ellipse([cx-r*.88,cy-r*1.08,cx+r*.88,cy+r*1.12],fill=(240,240,246,255),outline=(154,154,173,255),width=max(2,size//180))
    fv=max(.16,math.cos(yaw*D)) if abs(((yaw+180)%360)-180)<115 else 0
    if fv>.03:
        fx,fy=math.sin(yaw*D)*r*.34,math.sin(pitch*D)*r*.3
        fw,fh=r*.58*max(.18,fv),r*.68
        d.ellipse([cx+fx-fw,cy+fy-fh,cx+fx+fw,cy+fy+fh],fill=(6,6,10,255),outline=(185,185,201,255),width=max(2,size//200))
        ov=Image.new('RGBA',(size,size),(0,0,0,0)); d0=d; d=ImageDraw.Draw(ov)
        feats=sorted(((k,orbit(lo,la,yaw,pitch)) for k,(lo,la) in A.items() if not k.startswith('ear')),key=lambda t:t[1][2])
        for k,(ox,oy,oz,fore,skew) in feats:
            if oz<=.02: continue
            px,py=cx+ox*r*.82+fx*.25,cy-oy*r*.92+fy*.55; s=r/250
            if k.startswith('eye'):
                if eyes=='blink': d.line([px-26*s*fore,py,px+26*s*fore,py],fill='white',width=max(2,int(7*s)))
                else: d.ellipse([px-27*s*fore,py-29*s,px+27*s*fore,py+29*s],fill='white')
            elif k.startswith('brow'): d.line([px-28*s*fore,py+skew*28*s,px+28*s*fore,py-skew*28*s],fill='white',width=max(2,int(8*s)))
            elif k=='nose': d.line([px,py-18*s,px+10*s*fore,py+14*s,px-6*s,py+18*s],fill='white',width=max(2,int(6*s)))
            elif k=='mouth':
                if mouth=='O': d.ellipse([px-20*s*fore,py-28*s,px+20*s*fore,py+28*s],fill='white')
                elif mouth=='wide': d.ellipse([px-52*s*fore,py-26*s,px+52*s*fore,py+26*s],fill='white')
                else: d.arc([px-42*s*fore,py-30*s,px+42*s*fore,py+30*s],15,165,fill='white',width=max(2,int(8*s)))
        mask=Image.new('L',(size,size),0); ImageDraw.Draw(mask).ellipse([cx+fx-fw,cy+fy-fh,cx+fx+fw,cy+fy+fh],fill=255); ov.putalpha(mask); im.alpha_composite(ov); d=d0
    else:
        d.line([cx,cy-r,cx+r*.08,cy,cx,cy+r*.95],fill=(196,196,210,255),width=max(2,size//140))
    return im
os.makedirs(os.path.dirname(__file__)+'/proof',exist_ok=True)
# Level row: 8 yaw @ pitch 0
row=Image.new('RGBA',(8*360,420),(20,22,28,255))
for k,y in enumerate([0,45,90,135,180,-135,-90,-45]): row.alpha_composite(head(360,y,0),(k*360,30))
row.save(os.path.dirname(__file__)+'/proof/level-row-8yaw.png')
# 40-cell contact sheet
sheet=Image.new('RGBA',(8*300,5*340),(20,22,28,255))
for i,p in enumerate([60,30,0,-30,-60]):
    for k,y in enumerate([0,45,90,135,180,-135,-90,-45]): sheet.alpha_composite(head(300,y,p),(k*300,i*340+20))
sheet.save(os.path.dirname(__file__)+'/proof/contact-sheet-40.png')
# Expression swaps strip
strip=Image.new('RGBA',(6*300,340),(20,22,28,255))
for i,(e,m) in enumerate([('open','smile'),('blink','closed'),('happy','wide'),('angry','frown'),('wide','O'),('half','smile')]):
    strip.alpha_composite(head(300,20,0,e,m),(i*300,20))
strip.save(os.path.dirname(__file__)+'/proof/expression-swaps.png')
print('rendered level-row, 40-sheet, expressions')
