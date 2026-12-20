#!/usr/bin/env python3
"""Jerome rig v1 Cape Jones. NOT APPROVED (concept sheet v3 NOT APPROVED,
owner verdict pending; rig v1 also NOT APPROVED). Pieces shaped-cut from
locked sheet v3 FRONT panel existing art only, clean alpha, padded border
alpha 0, no square crops, no pivot dots on art. Canonical swaps, baked L/R,
single-axis Euler, hand under forearm, idle feet opposite, walk knees+feet
same direction, facing gate (front)."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=os.path.dirname(os.path.abspath(__file__))
SHEET='/home/hatch/workspace/cape-waves-dec19/laneC/jerome-locked-sheet-v3.png'
# front panel crop in sheet coords; all piece coords in front-panel space
FRONT_BOX=(35,160,630,1225)
# polygon cuts (x,y) front-panel space, tapered underlaps, never rectangles
POLY={
'head':[(120,40),(200,25),(300,25),(390,60),(415,160),(400,300),(370,355),(330,320),(320,275),(205,275),(190,330),(150,355),(125,280),(115,150)],
'torso':[(192,285),(340,280),(362,340),(356,595),(176,592),(172,350)],
'pelvis':[(180,528),(355,528),(382,600),(370,665),(275,640),(185,665),(168,600)],
'sleeve_r':[(105,330),(175,300),(205,360),(195,525),(120,530),(100,460)],
'sleeve_l':[(335,295),(415,310),(440,430),(432,528),(360,525),(338,420)],
'fore_r':[(118,505),(178,508),(172,612),(122,615),(112,560)],
'fore_l':[(372,508),(438,512),(432,615),(378,612),(368,560)],
'hand_r':[(108,592),(172,590),(178,660),(160,692),(118,688),(102,645)],
'hand_l':[(362,592),(434,590),(440,655),(420,690),(378,688),(358,640)],
'thigh_r':[(178,600),(272,605),(262,820),(192,825),(172,720)],
'thigh_l':[(268,605),(372,600),(398,820),(318,825),(282,720)],
'shin_r':[(190,795),(264,795),(258,972),(198,975),(182,890)],
'shin_l':[(316,795),(400,795),(422,978),(362,980),(330,890)],
'shoe_r':[(122,985),(180,952),(262,958),(272,1018),(190,1024),(128,1015)],
'shoe_l':[(368,968),(438,962),(462,1010),(448,1042),(382,1040),(364,1005)],
'glasses':[(202,192),(322,190),(326,228),(300,238),(262,232),(225,238),(200,226)],
'cross':[(238,272),(292,272),(300,365),(298,385),(282,385),(282,432),(252,432),(250,385),(234,385),(232,362)],
}
PIVOT={  # front-panel joint coords
'head':(262,285),'shoulder_r':(160,335),'shoulder_l':(382,325),
'elbow_r':(148,518),'elbow_l':(405,520),'wrist_r':(142,602),'wrist_l':(402,602),
'hip_r':(220,615),'hip_l':(325,615),'knee_r':(222,808),'knee_l':(360,808),
'ankle_r':(225,962),'ankle_l':(398,968),'mouth':(263,251)}
HAND_W=74; MOUTH_W=66; GLASSES_W=122  # canonical swap widths px (front space)
def front_img():
    return Image.open(SHEET).convert('RGB').crop(FRONT_BOX)
def cut(im,poly,feather=2.2):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon(poly,fill=255)
    a=np.asarray(im).astype(int)
    # kill navy background + purple floor inside polygon
    navy=(a[:,:,2]>45)&(a[:,:,2]>a[:,:,0]+25)&(a[:,:,1]<a[:,:,2]-8)
    floor=(a[:,:,2]>70)&(a[:,:,0]>40)&(a[:,:,0]<130)&(a[:,:,1]<60)
    mask=np.asarray(m).copy(); mask[navy|floor]=0
    mask=np.asarray(Image.fromarray(mask).filter(ImageFilter.GaussianBlur(feather)))
    out=np.dstack([np.asarray(im),mask]).astype(np.uint8)
    img=Image.fromarray(out,'RGBA')
    bbox=img.getchannel('A').getbbox(); img=img.crop(bbox)
    pad=14; c=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0))
    c.alpha_composite(img,(pad,pad))
    return c,(bbox[0]-pad,bbox[1]-pad)  # origin in front space
def extract():
    im=front_img(); os.makedirs(f'{ROOT}/pieces',exist_ok=True); meta={}
    for name,poly in POLY.items():
        img,origin=cut(im,poly); img.save(f'{ROOT}/pieces/{name}.png')
        meta[name]={'size':img.size,'origin':origin,
          'border_alpha':int(max(np.asarray(img)[:2,:,3].max(),np.asarray(img)[-2:,:,3].max(),
                                 np.asarray(img)[:,:2,3].max(),np.asarray(img)[:,-2:,3].max()))}
    # mouth swaps: rest native lips; grill/laugh/talk from head close-up grill
    sheet=Image.open(SHEET).convert('RGB')
    grill_src=sheet.crop((845,520,1075,632)).rotate(-16,resample=Image.BICUBIC,expand=True)  # diamond grill in head close-up
    for name,box,src in [('mouth_rest',(232,232,296,272),im),
                         ('mouth_grill',(10,8,230,118),grill_src),
                         ('mouth_talk',(45,22,200,112),grill_src),
                         ('mouth_laugh',(5,5,235,122),grill_src)]:
        w,h=box[2]-box[0],box[3]-box[1]
        poly=[(box[0]+6,box[1]+h*0.28),(box[0]+w*0.3,box[1]+4),(box[0]+w*0.72,box[1]+4),
              (box[0]+w-6,box[1]+h*0.3),(box[0]+w*0.78,box[1]+h-5),(box[0]+w*0.25,box[1]+h-5)]
        img,origin=cut(src,poly,feather=3.0); img.save(f'{ROOT}/pieces/{name}.png')
        meta[name]={'size':img.size,'origin':origin,'border_alpha':int(np.asarray(img)[:2,:,3].max())}
    # hand swaps derived from native hands (labelled): fist=knuckle crop, point=rotated native
    for side in 'rl':
        h=Image.open(f'{ROOT}/pieces/hand_{side}.png')
        fist=h.crop((0,0,h.width,round(h.height*0.66)))
        c=Image.new('RGBA',(fist.width+28,fist.height+28),(0,0,0,0)); c.alpha_composite(fist,(14,14))
        c.save(f'{ROOT}/pieces/fist_{side}.png')
        meta[f'fist_{side}']={'size':c.size,'origin':meta[f'hand_{side}']['origin'],'border_alpha':0,'derived':'native hand knuckle crop'}
        pt=h.rotate(-78 if side=='r' else 78,resample=Image.BICUBIC,expand=True)
        c=Image.new('RGBA',(pt.width+28,pt.height+28),(0,0,0,0)); c.alpha_composite(pt,(14,14))
        c.save(f'{ROOT}/pieces/point_{side}.png')
        meta[f'point_{side}']={'size':c.size,'origin':meta[f'hand_{side}']['origin'],'border_alpha':0,'derived':'native hand rotated, fingers lead'}
    json.dump({'pieces':meta,'pivots':PIVOT,'canonical':{'hand_w':HAND_W,'mouth_w':MOUTH_W,'glasses_w':GLASSES_W},
               'status':'NOT APPROVED - concept sheet v3 NOT APPROVED, rig v1 NOT APPROVED, owner verdict pending'},
              open(f'{ROOT}/pieces/meta.json','w'),indent=1)
    return meta
_cache={}
def piece(name):
    if name not in _cache: _cache[name]=Image.open(f'{ROOT}/pieces/{name}.png').convert('RGBA')
    return _cache[name]
META=None
def origin(name):
    global META
    if META is None: META=json.load(open(f'{ROOT}/pieces/meta.json'))['pieces']
    return META[name]['origin']
def place(canvas,name,pivot_xy,angle=0,scale=1.0,off=(0,0)):
    """place piece so its front-space layout is preserved, rotated single-axis
    around pivot_xy (front space), canvas coords = front*scale+off"""
    im=piece(name); ox,oy=origin(name)
    if scale!=1.0: im=im.resize((round(im.width*scale),round(im.height*scale)),Image.LANCZOS)
    px,py=(pivot_xy[0]-ox)*scale,(pivot_xy[1]-oy)*scale
    if angle:
        D=int(math.hypot(im.width,im.height))+4
        big=Image.new('RGBA',(D,D),(0,0,0,0)); big.alpha_composite(im,((D-im.width)//2,(D-im.height)//2))
        rot=big.rotate(angle,resample=Image.BICUBIC,expand=False)
        cx,cy=big.width/2,big.height/2
        vx,vy=((big.width-im.width)//2+px)-cx,((big.height-im.height)//2+py)-cy
        th=math.radians(angle); rx=vx*math.cos(th)+vy*math.sin(th); ry=-vx*math.sin(th)+vy*math.cos(th)
        bb=rot.getchannel('A').getbbox(); rot=rot.crop(bb)
        canvas.alpha_composite(rot,(round(off[0]+pivot_xy[0]*scale-(cx+rx)+bb[0]),round(off[1]+pivot_xy[1]*scale-(cy+ry)+bb[1])))
    else:
        canvas.alpha_composite(im,(round(off[0]+ox*scale),round(off[1]+oy*scale)))
def place_at(canvas,name,local_pivot,canvas_pivot,angle,scale,off):
    im=piece(name); ox,oy=origin(name)
    im=im.resize((round(im.width*scale),round(im.height*scale)),Image.LANCZOS)
    px,py=(local_pivot[0]-ox)*scale,(local_pivot[1]-oy)*scale
    D=int(math.hypot(im.width,im.height))+4
    big=Image.new('RGBA',(D,D),(0,0,0,0)); big.alpha_composite(im,((D-im.width)//2,(D-im.height)//2))
    rot=big.rotate(angle,resample=Image.BICUBIC,expand=False)
    cx,cy=big.width/2,big.height/2; vx,vy=((big.width-im.width)//2+px)-cx,((big.height-im.height)//2+py)-cy
    th=math.radians(angle); rx=vx*math.cos(th)+vy*math.sin(th); ry=-vx*math.sin(th)+vy*math.cos(th)
    bb=rot.getchannel('A').getbbox(); rot=rot.crop(bb)
    canvas.alpha_composite(rot,(round(off[0]+canvas_pivot[0]*scale-(cx+rx)+bb[0]),round(off[1]+canvas_pivot[1]*scale-(cy+ry)+bb[1])))
def place_swap(canvas,name,cx,cy,width,angle=0,scale=1.0,off=(0,0)):
    im=piece(name); w=round(width*scale); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    if angle: im=im.rotate(angle,resample=Image.BICUBIC,expand=True)
    canvas.alpha_composite(im,(round(off[0]+cx*scale-im.width/2),round(off[1]+cy*scale-im.height/2)))
def render(pose=None,W=900,H=1400,bg=(24,18,52,255)):
    p=dict(head_tilt=0,arm_r=0,arm_l=0,fore_r=0,fore_l=0,hand_r='open',hand_l='open',
           mouth='rest',bob=0,leg_r=0,leg_l=0,shin_r=0,shin_l=0,lean=0)
    if pose: p.update(pose)
    c=Image.new('RGBA',(W,H),bg); d=ImageDraw.Draw(c)
    d.ellipse([W/2-260,H-110,W/2+260,H-40],fill=(64,32,120,255))
    S=1.24; off=(W/2-262*S+p['lean']*4,30+p['bob'])
    # legs: thigh+shin+shoe rotate together at hip (knees+feet same dir in walk)
    for side in 'rl':
        ang=p[f'leg_{side}']
        place(c,f'shin_{side}',PIVOT[f'hip_{side}'],ang+p[f'shin_{side}'],S,off)
        place(c,f'shoe_{side}',PIVOT[f'hip_{side}'],ang,S,off)
        place(c,f'thigh_{side}',PIVOT[f'hip_{side}'],ang,S,off)
    place(c,'pelvis',PIVOT['hip_r'],0,S,off)
    # arms: hand UNDER forearm, forearm under sleeve; baked L/R, single-axis
    for side,sgn in [('r',-1),('l',1)]:
        arm=p[f'arm_{side}']; fore=p[f'fore_{side}']
        hk=p[f'hand_{side}']
        hname={'open':f'hand_{side}','fist':f'fist_{side}','point':f'point_{side}'}[hk]
        # wrist travels with arm+fore rotation about shoulder/elbow (approx FK)
        def rot(pt,piv,deg):
            th=math.radians(-deg); vx,vy=pt[0]-piv[0],pt[1]-piv[1]
            return (piv[0]+vx*math.cos(th)-vy*math.sin(th),piv[1]+vx*math.sin(th)+vy*math.cos(th))
        elbow=rot(PIVOT[f'elbow_{side}'],PIVOT[f'shoulder_{side}'],sgn*arm)
        wrist=rot(rot(PIVOT[f'wrist_{side}'],PIVOT[f'shoulder_{side}'],sgn*arm),elbow,sgn*(arm+fore)*0+sgn*fore)
        if hk=='open':
            # native hand placed by FK wrist, canonical width via piece itself
            im=piece(hname); w=round(HAND_W*S); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
            im=im.rotate(sgn*(arm+fore),resample=Image.BICUBIC,expand=True)
            c.alpha_composite(im,(round(off[0]+wrist[0]*S-im.width/2),round(off[1]+(wrist[1]+34)*S-im.height/2)))
        else:
            im=piece(hname); w=round(HAND_W*S); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
            im=im.rotate(sgn*(arm+fore),resample=Image.BICUBIC,expand=True)
            c.alpha_composite(im,(round(off[0]+wrist[0]*S-im.width/2),round(off[1]+(wrist[1]+30)*S-im.height/2)))
        place_at(c,f'fore_{side}',PIVOT[f'elbow_{side}'],elbow,sgn*(arm+fore),S,off)
        place(c,f'sleeve_{side}',PIVOT[f'shoulder_{side}'],sgn*arm,S,off)
    place(c,'torso',(262,430),0,S,off)
    place(c,'cross',(262,350),p['head_tilt']*0.3,S,off)
    place(c,'head',PIVOT['head'],p['head_tilt'],S,off)
    if p['mouth']!='rest':
        place_swap(c,f"mouth_{p['mouth']}",276,247,80,p['head_tilt'],S,off)
    return c
POSES={
 'idle':{},
 'talk':{'mouth':'talk','head_tilt':-3,'arm_r':16,'fore_r':24,'hand_r':'open','arm_l':8,'fore_l':10,'bob':-4},
 'laugh':{'mouth':'laugh','head_tilt':-7,'arm_r':24,'fore_r':18,'hand_r':'open','arm_l':24,'fore_l':18,'hand_l':'open','bob':-12},
 'point':{'mouth':'grill','head_tilt':3,'arm_r':52,'fore_r':30,'hand_r':'point','arm_l':10,'fore_l':14,'hand_l':'fist','bob':-5},
 'walk_r':{'leg_r':7,'leg_l':-7,'shin_r':4,'arm_r':-14,'arm_l':14,'fore_r':8,'fore_l':-6,'bob':-5},
 'walk_l':{'leg_r':-7,'leg_l':7,'shin_l':4,'arm_r':14,'arm_l':-14,'fore_r':-6,'fore_l':8,'bob':-5},
}
if __name__=='__main__':
    m=extract(); print(len(m),'pieces',max(v['border_alpha'] for v in m.values()))
    os.makedirs(f'{ROOT}/proof',exist_ok=True)
    sheet=Image.new('RGBA',(1350,1400),(24,18,52,255))
    for i,(n,pose) in enumerate(POSES.items()):
        sheet.alpha_composite(render(pose).resize((450,700)),((i%3)*450,(i//3)*700))
    sheet.convert('RGB').save(f'{ROOT}/proof/poses-v1.jpg',quality=88)
    render({}).convert('RGB').save(f'{ROOT}/proof/idle-v1.jpg',quality=90)
    print('done')
