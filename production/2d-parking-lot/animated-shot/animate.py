#!/usr/bin/env python3
"""Cape Jones Ep1 S02/S03 hero shot - real 2D animation on twos.
72 unique drawings, 12 drawings/sec, output 24fps. Every drawing redrawn:
cape wave, arm raise, head/eye/mouth acting, parallax bg/fg, lamp, colour shift.
No held boards, no credits."""
import math, os
from PIL import Image, ImageDraw

W,H=1280,720; SS=2
OUT=os.path.expanduser("~/workspace/cape-jones-ep1-anim/frames")
os.makedirs(OUT,exist_ok=True)
N=72  # drawings

def lerp(a,b,t): return a+(b-a)*t
def mix(c1,c2,t): return tuple(int(lerp(c1[i],c2[i],t)) for i in range(3))
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(t): t=clamp(t); return t*t*(3-2*t)
def S(p): return (p[0]*SS,p[1]*SS)
def poly(d,pts,fill,outline=None,width=3):
    d.polygon([S(p) for p in pts],fill=fill)
    if outline: d.line([S(p) for p in pts]+[S(pts[0])],fill=outline,width=width*SS,joint="curve")
def line(d,pts,fill,width=3):
    d.line([S(p) for p in pts],fill=fill,width=width*SS,joint="curve")
def ell(d,box,fill,outline=None,width=3):
    d.ellipse([box[0]*SS,box[1]*SS,box[2]*SS,box[3]*SS],fill=fill,outline=outline,width=width*SS)
def limb(d,a,b,w,fill=(255,255,255)):
    # tapered drawn limb, no puppet joint circles
    import math as _m
    dx,dy=b[0]-a[0],b[1]-a[1]; L=max(1,_m.hypot(dx,dy)); nx,ny=-dy/L,dx/L
    w1,w2=w*0.62,w*0.42
    pts=[(a[0]+nx*w1,a[1]+ny*w1),(b[0]+nx*w2,b[1]+ny*w2),(b[0]-nx*w2,b[1]-ny*w2),(a[0]-nx*w1,a[1]-ny*w1)]
    poly(d,pts,fill,(10,10,14),3)

def frame(i):
    t=i/12.0  # seconds, drawing time
    img=Image.new("RGB",(W*SS,H*SS)); d=ImageDraw.Draw(img,"RGBA")
    # colour shift orange -> purple at click 2.5-3.1s
    sh=ease((t-2.5)/0.6)
    sky=mix((24,32,58),(58,16,110),sh); sky2=mix((70,52,66),(96,32,160),sh)
    ground=mix((52,48,62),(74,34,128),sh); line_c=mix((220,170,90),(196,140,255),sh)
    glow=mix((255,170,70),(205,120,255),sh)
    cam=math.sin(t*0.7)*6  # slow parallax drift
    # sky gradient bands
    for y in range(0,470,8):
        d.rectangle([0,y*SS,W*SS,(y+8)*SS],fill=mix(sky,sky2,y/470))
    # stars twinkle (purple phase)
    for k in range(46):
        x=(k*173)%1280 - cam*0.3; y=(k*97)%300+18
        r=2+((k+i)%3)
        a=int(60+180*sh*(0.6+0.4*math.sin(t*3+k)))
        d.polygon([(x*SS,(y-r*2)*SS),((x+r)*SS,y*SS),(x*SS,(y+r*2)*SS),((x-r)*SS,y*SS)],fill=(230,200,255,a))
    # clouds drift slow parallax
    for k,(cx,cy,cw) in enumerate([(180,80,420),(760,60,520),(1120,150,380),(60,210,300)]):
        x=cx+math.sin(t*0.25+k)*18-cam*0.5
        ell(d,(x-cw/2,cy-26,x+cw/2,cy+30),mix((44,52,84),(104,58,170),sh)+(210,))
        ell(d,(x-cw/3,cy-44,x+cw/4,cy+24),mix((44,52,84),(104,58,170),sh)+(210,))
    # distant buildings parallax
    bx=-cam*1.2
    for k in range(9):
        x=bx+k*165-40; h=70+((k*53)%90)
        d.rectangle([x*SS,(470-h)*SS,(x+140)*SS,470*SS],fill=mix((30,34,52),(52,24,92),sh))
        for wy in range(3):
            if (k+wy)%2==0: d.rectangle([(x+22+wy*38)*SS,(478-h)*SS,(x+36+wy*38)*SS,(490-h)*SS],fill=glow+(160,))
    # fence
    fy=452
    line(d,[(0,fy),(W,fy)],(16,14,30),3); line(d,[(0,fy+26),(W,fy+26)],(16,14,30),2)
    for x in range(-40,1320,36):
        xx=x-cam*2; line(d,[(xx,fy),(xx+18,fy+26)],(20,18,36,150),1)
    # ground
    d.rectangle([0,470*SS,W*SS,H*SS],fill=ground)
    # parking lines foreground parallax faster
    for k in range(-2,9):
        x0=k*190-cam*4; line(d,[(x0+260,720),(x0+430,478)],line_c+(200,),5)
    line(d,[(0,612-cam),(W,600-cam)],line_c+(170,),4)
    line(d,[(0,540),(W,532)],line_c+(120,),3)
    # puddle shimmer
    for k in range(5):
        y=640+k*13; w=120+40*math.sin(t*2.2+k*1.7)
        line(d,[(880-w/2,y),(880+w/2,y)],glow+(110,),3)
    # streetlamp right, flicker after shift
    lx=1045-cam*2.5; flick=1.0
    if sh>0.5: flick=0.75+0.25*math.sin(t*23) if (i%9==4) else 1.0
    line(d,[(lx,470),(lx,250)],(12,10,20),9); line(d,[(lx,250),(lx-72,222)],(12,10,20),8)
    # light rays
    for a in range(5):
        ang=math.radians(55+a*16+math.sin(t*1.5)*3)
        ex=lx-72+math.cos(ang)*300; ey=222+math.sin(ang)*300
        d.polygon([S((lx-72,222)),S((ex-26,ey)),S((ex+26,ey))],fill=glow+(int(34*flick),))
    ell(d,(lx-112,204,lx-34,240),glow+(int(235*flick),),(12,10,20),3)
    if sh>0.3: # crack lines on lamp
        line(d,[(lx-100,210),(lx-78,224),(lx-92,236)],(20,10,30),2)
        line(d,[(lx-60,208),(lx-70,222),(lx-52,232)],(20,10,30),2)

    # ---- CAPE JONES ----
    # acting timeline
    raise_t=ease((t-1.0)/1.4)          # arm raise
    lower_t=ease((t-4.6)/1.0)          # arm lowers at end
    arm_up=raise_t*(1-lower_t)
    cape_lead=ease((t-0.75)/1.2)*(1-ease((t-4.4)/1.2)*0.55)  # cape moves FIRST
    bob=math.sin(t*2.4)*4              # breathing / weight
    squash=1+math.sin(t*2.4)*0.008
    cx=600+math.sin(t*0.9)*5; feet=648
    hip_y=feet-238+bob; chest_y=hip_y-138; head_y=chest_y-92
    # cape: enormous, waving hem every drawing
    spread=150+cape_lead*215
    cape_pts=[(cx-58,chest_y+6)]
    for k in range(13):
        u=k/12; ang=math.pi*(0.08+0.84*u)
        wave=math.sin(t*5.2-u*7)*22*(0.35+cape_lead)
        x=cx-math.cos(ang)*spread; y=chest_y+30+math.sin(ang)*(300-cape_lead*70)+wave
        cape_pts.append((x,y))
    cape_pts.append((cx+58,chest_y+6))
    poly(d,cape_pts,(0,0,0),mix((40,30,60),(225,170,255),sh),4)
    # legs stance shifts
    stance=58+arm_up*26
    limb(d,(cx-26,hip_y),(cx-stance,feet-8),44)
    limb(d,(cx+26,hip_y),(cx+stance,feet-8),44)
    ell(d,(cx-stance-34,feet-16,cx-stance+30,feet+4),(255,255,255),(10,10,14),3)
    ell(d,(cx+stance-28,feet-16,cx+stance+36,feet+4),(255,255,255),(10,10,14),3)
    # left arm swings / fist
    lsh=(cx+72,chest_y+22); lel=(cx+112,chest_y+96+math.sin(t*2.4)*7); lha=(cx+96,chest_y+168+math.sin(t*2.4+1)*9)
    limb(d,lsh,lel,40); limb(d,lel,lha,34)
    ell(d,(lha[0]-24,lha[1]-24,lha[0]+24,lha[1]+24),(255,255,255),(10,10,14),3)
    # torso
    poly(d,[(cx-92,chest_y+4),(cx-70,chest_y-14),(cx+70,chest_y-14),(cx+92,chest_y+4),(cx+56,hip_y+8),(cx-56,hip_y+8)],(255,255,255),(10,10,14),4)
    # chest shading lines + logo
    line(d,[(cx-62,chest_y+58),(cx-18,chest_y+78)],(20,20,26),3)
    line(d,[(cx+62,chest_y+58),(cx+18,chest_y+78)],(20,20,26),3)
    poly(d,[(cx,chest_y+26),(cx+17,chest_y+48),(cx,chest_y+76),(cx-17,chest_y+48)],(62,20,115),(10,10,14),3)
    # belt
    d.rectangle([(cx-54)*SS,(hip_y-16)*SS,(cx+54)*SS,(hip_y+12)*SS],fill=(255,255,255),outline=(10,10,14),width=3*SS)
    d.rectangle([(cx-24)*SS,(hip_y-11)*SS,(cx+24)*SS,(hip_y+7)*SS],outline=(10,10,14),width=3*SS)
    # right arm: down -> raised overhead with remote (arc, elbow bends)
    rsh=(cx-72,chest_y+22)
    # hand path along arc
    ang=lerp(math.radians(96),math.radians(-84),arm_up)  # from down-left to up
    reach=196
    rha=(rsh[0]+math.cos(ang)*reach*0.72, rsh[1]+math.sin(ang)*reach)
    rel=((rsh[0]+rha[0])/2-34*math.sin(arm_up*math.pi),(rsh[1]+rha[1])/2+10)
    limb(d,rsh,rel,42); limb(d,rel,rha,36)
    # forearm bands
    for u in (0.35,0.6,0.85):
        px=lerp(rel[0],rha[0],u); py=lerp(rel[1],rha[1],u)
        ell(d,(px-21,py-9,px+21,py+9),None,(10,10,14),3)
    ell(d,(rha[0]-25,rha[1]-25,rha[0]+25,rha[1]+25),(255,255,255),(10,10,14),3)
    # remote in hand, rotates with arm; click flash at 2.5s
    ra=lerp(-0.4,0.15,arm_up)
    rx,ry=rha[0]-6,rha[1]-34
    pts=[]
    for dx,dy in [(-11,-30),(11,-30),(13,26),(-13,26)]:
        pts.append((rx+dx*math.cos(ra)-dy*math.sin(ra),ry+dx*math.sin(ra)+dy*math.cos(ra)))
    poly(d,pts,(24,24,30),(0,0,0),3)
    ell(d,(rx-5,ry-24,rx+5,ry-14),(255,70,70) if t>=2.5 else (120,40,40))
    if 2.5<=t<2.9:
        r=26+(t-2.5)*160
        ell(d,(rx-r,ry-20-r,rx+r,ry-20+r),None,glow+(200,),4)
    # neck + cowl collar behind head
    poly(d,[(cx-46,chest_y+8),(cx+46,chest_y+8),(cx+34,head_y+58),(cx-34,head_y+58)],(62,20,115),(10,10,14),3)
    # head turns toward camera at end, tilt acting
    turn=ease((t-4.6)/0.9); tilt=math.sin(t*1.8)*3+turn*5
    hx=cx+tilt; hy=head_y
    # cowl
    ell(d,(hx-52,hy-66,hx+52,hy+58),(62,20,115),(10,10,14),4)
    poly(d,[(hx-52,hy+6),(hx+52,hy+6),(hx+40,hy+66),(hx-40,hy+66)],(62,20,115))
    line(d,[(hx-52,hy+4),(hx-40,hy+66)],(10,10,14),3); line(d,[(hx+52,hy+4),(hx+40,hy+66)],(10,10,14),3)
    # face
    poly(d,[(hx-38,hy+2),(hx+38,hy+2),(hx+30,hy+54),(hx-30,hy+54)],(229,178,140),(10,10,14),3)
    # nose bridge / jaw
    line(d,[(hx+2,hy+8),(hx-3,hy+26),(hx+5,hy+28)],(120,80,55),3)
    # brows angle changes: stern -> smug
    brow=lerp(9,3,turn)
    line(d,[(hx-36,hy-16+brow),(hx-8,hy-22)],(8,8,12),6)
    line(d,[(hx+36,hy-16+brow),(hx+8,hy-22)],(8,8,12),6)
    # eyes: white slits, blink, pupils appear at end beat
    blink=1 if (i%38 in (0,1)) else 0
    for sgn in (-1,1):
        ex=hx+sgn*21; ey=hy-8
        if blink:
            line(d,[(ex-14,ey),(ex+14,ey)],(8,8,12),5)
        else:
            poly(d,[(ex-15,ey-6),(ex+15,ey-8),(ex+11,ey+7),(ex-11,ey+7)],(255,255,255),(8,8,12),3)
            if turn>0.25:
                px=ex+sgn*2; ell(d,(px-5,ey-5,px+5,ey+6),(8,8,12))
    # mouth: flat -> smirk -> open on final beat
    if t<4.6:
        line(d,[(hx-16,hy+38),(hx+14,hy+38+math.sin(t*2)*1.5)],(90,50,35),4)
    elif t<5.4:
        d.arc([(hx-20)*SS,(hy+24)*SS,(hx+24)*SS,(hy+52)*SS],start=15,end=150,fill=(90,50,35),width=4*SS)
    else:
        ell(d,(hx-13,hy+32,hx+15,hy+50),(110,45,40),(70,30,25),3)
    # rim light on suit/cape edge in scene colour
    line(d,[(cx+76,chest_y+6),(cx+52,hip_y)],glow+(220,),4)
    line(d,[(hx+50,hy-40),(hx+46,hy+30)],glow+(200,),4)
    # foreground crack + grass tufts sway
    for k in range(7):
        x=90+k*175-cam*5; sway=math.sin(t*3.4+k)*6
        line(d,[(x,706),(x+sway,678)],(18,16,34),3)
        line(d,[(x+12,706),(x+20+sway,684)],(18,16,34),3)
    img=img.resize((W,H),Image.LANCZOS)
    img.save(f"{OUT}/draw_{i:03d}.png")
    return img

if __name__=="__main__":
    prev=None; diffs=[]
    for i in range(N):
        im=frame(i)
        if prev is not None:
            import numpy as np
            a=np.asarray(im,dtype=int); b=np.asarray(prev,dtype=int)
            diffs.append(float(abs(a-b).mean()))
        prev=im
    print(f"drawings={N} fps_drawings=12 output_fps=24 duration={N/12:.1f}s")
    print(f"frame-diff mean={sum(diffs)/len(diffs):.2f} min={min(diffs):.2f} max={max(diffs):.2f} zero_frames={sum(1 for x in diffs if x<0.05)}")
