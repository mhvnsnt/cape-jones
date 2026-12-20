#!/usr/bin/env python3
"""AfroBeatz broadcast rig v1. Pieces extracted whole-component from approved
FLA sheet, shaped clean alpha, padded border 0. Canonical swap scale/pivots,
single-axis Euler, baked L/R, hand under forearm, chain continuity toggle."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=os.path.dirname(os.path.abspath(__file__))
SRC='/home/hatch/workspace/cape-afrobeatz-dec19/sheets/afrobeatz-fla-exploded.webp'
# component boxes (y0,x0,y1,x1) measured from sheet
BOX={
'head':(148,16,460,262),'torso':(190,304,461,539),'skirt':(509,288,955,543),
'pelvis':(513,39,687,239),'sleeve_r':(531,573,765,765),'sleeve_l':(532,840,766,1033),
'thigh_r':(815,637,1036,773),'thigh_l':(813,834,1037,974),
'fore_r':(1005,180,1192,308),'fore_l':(1003,362,1205,493),
'shin_r':(1079,668,1268,751),'shin_l':(1089,881,1288,969),
'chain':(1164,587,1437,752),'hand_open_palm':(1227,28,1358,151),
'hand_open_back':(1239,180,1366,315),'hand_grab':(1241,362,1344,508),
'shoe_r':(1352,794,1420,934),'shoe_l':(1371,898,1455,1021),
'fist_r':(1407,37,1489,123),'fist_l':(1411,184,1499,277),
'hand_point':(1421,342,1505,531),'headband_tails':(1456,558,1545,805),
'mouth_rest':(1597,68,1681,213),'mouth_grin':(1603,318,1692,474),
'mouth_shout':(1581,589,1709,725),'mouth_o':(1602,874,1685,943),
'eyes_wide':(1758,47,1826,230),'eyes_half':(1765,311,1826,484),
'eyes_angry':(1757,571,1831,742),'eyes_closed':(1766,820,1828,995)}
def extract():
    im=Image.open(SRC).convert('RGB'); a=np.asarray(im).astype(int)
    os.makedirs(f'{ROOT}/pieces',exist_ok=True); meta={}
    for name,(y0,x0,y1,x1) in BOX.items():
        crop=a[y0:y1,x0:x1]
        mask=(crop.max(2)-crop.min(2)>18)|(crop.mean(2)<235)
        mask=ndimage.binary_closing(mask,np.ones((3,3)))
        mask=ndimage.binary_fill_holes(mask)
        # keep largest component + near parts (cloud tail etc)
        lab,n=ndimage.label(mask); sizes=[(lab==i).sum() for i in range(1,n+1)]
        keep=np.zeros_like(mask)
        for i,s in enumerate(sizes,1):
            if s>0.02*max(sizes): keep|=lab==i
        alpha=(keep*255).astype(np.uint8)
        alpha=np.asarray(Image.fromarray(alpha).filter(__import__('PIL.ImageFilter',fromlist=['GaussianBlur']).GaussianBlur(0.6)))
        out=np.dstack([crop,alpha]).astype(np.uint8)
        img=Image.fromarray(out,'RGBA')
        pad=14; canvas=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0))
        canvas.alpha_composite(img,(pad,pad)); canvas.save(f'{ROOT}/pieces/{name}.png')
        meta[name]={'size':canvas.size,'border_alpha':int(max(np.asarray(canvas)[:2,:,3].max(),np.asarray(canvas)[-2:,:,3].max(),np.asarray(canvas)[:,:2,3].max(),np.asarray(canvas)[:,-2:,3].max()))}
    json.dump(meta,open(f'{ROOT}/pieces/meta.json','w'),indent=1); return meta
PIECES={}
def piece(name,scale=1.0,mirror=False):
    if name not in PIECES: PIECES[name]=Image.open(f'{ROOT}/pieces/{name}.png').convert('RGBA')
    im=PIECES[name]
    if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if scale!=1.0: im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.LANCZOS)
    return im
def paste(canvas,im,cx,cy,angle=0):
    if angle: im=im.rotate(angle,resample=Image.BICUBIC,expand=True)
    canvas.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2)))
def paste_pivot(canvas,im,px,py,pivot,angle=0):
    """place im so its pivot fraction sits at px,py, rotated angle deg CCW around pivot"""
    if angle:
        big=Image.new('RGBA',(im.width*3,im.height*3),(0,0,0,0))
        big.alpha_composite(im,(im.width,im.height))
        rot=big.rotate(angle,resample=Image.BICUBIC,expand=False)
        # pivot in big coords rotated about big center
        cx,cy=big.width/2,big.height/2
        vx,vy=(im.width+pivot[0]*im.width)-cx,(im.height+pivot[1]*im.height)-cy
        th=math.radians(angle); rx=vx*math.cos(th)+vy*math.sin(th); ry=-vx*math.sin(th)+vy*math.cos(th)
        rot=rot.crop((int(cx-260),int(cy-260),int(cx+260),int(cy+260))); canvas.alpha_composite(rot,(round(px-(260+rx)),round(py-(260+ry))))
    else:
        canvas.alpha_composite(im,(round(px-pivot[0]*im.width),round(py-pivot[1]*im.height)))
# canonical scales (locked; swaps share exact width)
S={'head':1.18,'torso':1.30,'skirt':1.18,'pelvis':1.30,'sleeve':0.85,'fore':0.80,
   'thigh':1.0,'shin':1.0,'shoe':1.05,'chain':1.02,'tails':0.85}
HAND_W=118; MOUTH_W=118; EYES_W=150  # canonical swap widths px
def scaled_to(name,width,mirror=False):
    im=piece(name,1.0,mirror); return im.resize((width,round(im.height*width/im.width)),Image.LANCZOS)
def feather(im):
    from PIL import ImageFilter
    m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
    d.ellipse([4,4,im.width-4,im.height-4],fill=255); m=m.filter(ImageFilter.GaussianBlur(6))
    a=np.asarray(im).copy(); a[:,:,3]=(a[:,:,3].astype(float)*np.asarray(m)/255).astype(np.uint8)
    return Image.fromarray(a,'RGBA')
def render(pose=None,W=900,H=1400,bg=(24,18,38,255)):
    p=dict(lean=0,head_tilt=0,arm_r=8,arm_l=-8,fore_r=6,fore_l=-6,hand_r='fist',hand_l='fist',
           mouth='rest',eyes='wide',chain=True,shrug=0,bob=0,leg_r=0,leg_l=0,scale=1.0)
    if pose: p.update(pose)
    c=Image.new('RGBA',(W,H),bg)
    # ground shadow
    d=ImageDraw.Draw(c); d.ellipse([W/2-240,H-120,W/2+240,H-55],fill=(0,0,0,110))
    cx=W/2+p['lean']*4; bob=p['bob']
    # legs/shoes (feet opposite at idle)
    for side,sgn in [('r',-1),('l',1)]:
        paste(c,piece(f'thigh_{side}',0.88),cx+sgn*70,1095+bob,p[f'leg_{side}'])
        paste(c,piece(f'shin_{side}',0.55),cx+sgn*76,1210+bob,p[f'leg_{side}'])
        paste(c,piece(f'shoe_{side}',S['shoe'],mirror=(side=='r')),cx+sgn*88,1272+bob,sgn*4)
    # skirt + pelvis/belt
    paste(c,piece('skirt',S['skirt']),cx,880+bob)
    # arms: hand UNDER forearm, forearm under sleeve cuff
    for side,sgn in [('r',-1),('l',1)]:
        shx,shy=cx+sgn*122,505+bob-p['shrug']
        ang=p[f'arm_{side}']  # deg, + = raise outward for right? handled by sgn
        # elbow position from shoulder along arm dir (down, rotated outward)
        th=math.radians(ang); ex=shx+sgn*math.sin(th)*165; ey=shy+math.cos(th)*165
        fang=p[f'fore_{side}']
        # wrist = elbow + native forearm vector rotated (auto-detected axis)
        vx,vy=(-19 if side=='r' else 19),148
        th2=math.radians(-sgn*(ang+fang))
        wx=ex+vx*math.cos(th2)+vy*math.sin(th2); wy=ey-vx*math.sin(th2)+vy*math.cos(th2)
        # hand first (under forearm)
        hk=p[f'hand_{side}']
        hname={'fist':f'fist_{side}','open':'hand_open_palm' if side=='r' else 'hand_open_back',
               'grab':'hand_grab','point':'hand_point'}[hk]
        him=scaled_to(hname,HAND_W,mirror=(side=='l' and hk in('grab','point')))
        paste_pivot(c,him,wx,wy,(0.5,0.12),angle=-sgn*(ang+fang))
        # forearm pivot at elbow top
        paste_pivot(c,piece(f'fore_{side}',S['fore']),ex,ey,(0.5,0.06),angle=-sgn*(ang+fang))
        # sleeve pivot shoulder
        paste_pivot(c,piece(f'sleeve_{side}',S['sleeve']),shx,shy,(0.5,0.18),angle=-sgn*ang)
    # torso over sleeve tops
    paste(c,piece('torso',S['torso']),cx,528+bob-p['shrug']//2)
    paste(c,piece('pelvis',0.95),cx,700+bob)
    # chain continuity toggle: exactly one state per scene
    if p['chain']:
        paste(c,piece('chain',S['chain']),cx-18,568+bob,6)
    # headband tails behind head
    paste(c,piece('headband_tails',S['tails']),cx+105,355+bob,-18+p['head_tilt'])
    # head canonical
    him=piece('head',S['head'])
    paste_pivot(c,him,cx,430+bob,(0.5,0.94),angle=p['head_tilt'])
    # face swaps canonical anchors (relative head center approx)
    exx=cx+math.sin(math.radians(p['head_tilt']))*-40
    if p['eyes']!='wide': paste(c,feather(scaled_to(f"eyes_{p['eyes']}",EYES_W)),cx,318+bob,p['head_tilt'])
    if p['mouth']!='rest': paste(c,feather(scaled_to(f"mouth_{p['mouth']}",MOUTH_W)),cx,382+bob,p['head_tilt'])
    if p['scale']!=1.0:
        nw,nh=round(W*p['scale']),round(H*p['scale'])
        c=c.resize((nw,nh),Image.LANCZOS).crop(((nw-W)//2,(nh-H)//2,(nw-W)//2+W,(nh-H)//2+H))
    return c
POSES={
 'idle':{},
 'idle_nochain':{'chain':False},
 'rap_point':{'arm_r':28,'fore_r':18,'hand_r':'point','arm_l':22,'fore_l':28,'hand_l':'open','mouth':'shout','eyes':'angry','head_tilt':-4,'bob':-6},
 'rap_open':{'arm_r':30,'fore_r':16,'hand_r':'open','arm_l':30,'fore_l':16,'hand_l':'open','mouth':'grin','eyes':'half','bob':-10,'shrug':8},
 'grab_mic':{'arm_r':35,'fore_r':55,'hand_r':'grab','arm_l':20,'fore_l':20,'hand_l':'fist','mouth':'o','eyes':'wide','head_tilt':3},
 'laugh':{'arm_r':28,'fore_r':22,'hand_r':'open','arm_l':28,'fore_l':22,'hand_l':'open','mouth':'grin','eyes':'closed','bob':-14,'head_tilt':-6},
 'walk_r':{'arm_r':-18,'arm_l':18,'fore_r':10,'fore_l':-10,'leg_r':7,'leg_l':-7,'mouth':'rest','bob':-4},
 'walk_l':{'arm_r':18,'arm_l':-18,'fore_r':-10,'fore_l':10,'leg_r':-7,'leg_l':7,'mouth':'rest','bob':-4},
}
if __name__=='__main__':
    print(extract())
    os.makedirs(f'{ROOT}/proof',exist_ok=True)
    sheet=Image.new('RGBA',(900*4,700*2),(24,18,38,255))
    for i,(name,pose) in enumerate(POSES.items()):
        img=render(pose).resize((450,700))
        sheet.alpha_composite(img,((i%4)*450,(i//4)*700))
    sheet.convert('RGB').save(f'{ROOT}/proof/poses-v1.jpg',quality=88)
    render({}).convert('RGB').save(f'{ROOT}/proof/idle-v1.jpg',quality=90)
    print('done')
