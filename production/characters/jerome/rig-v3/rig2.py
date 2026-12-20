#!/usr/bin/env python3
"""Jerome rig v2 Cape Jones. NOT APPROVED (concept sheet v3 NOT APPROVED;
rig v1 SUPERSEDED owner Dec 20 00:02 CST: arms clipped, hand-tooled
cropping). Rebuild method: whole-figure flood-fill clean-alpha mask from
locked sheet v3 FRONT (existing art only), partitioned at anatomical
joints. Region boundaries overshoot into background or sit in background
gaps / under overlaps, so every outer contour is the art's own ink
contour, never a polygon crop. Full arms both sides. Dual Grease Pencil
overlays separate+combined, GP landmarks, canonical mouth swap, baked
L/R, single-axis Euler FK shoulder>elbow>wrist, hand under forearm,
no pivot dots on art, idle feet opposite, walk knees+feet same dir."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
ROOT=os.path.dirname(os.path.abspath(__file__))
SHEET='/home/hatch/workspace/cape-waves-dec19/laneC/jerome-locked-sheet-v3.png'
FRONT_BOX=(35,160,630,1225)  # 595x1065 front-panel space
# GP landmarks measured on grid over FRONT (see grease-pencil/)
PIVOT={'head':(285,292),'shoulder_r':(168,338),'shoulder_l':(408,338),
 'elbow_r':(145,518),'elbow_l':(440,518),'wrist_r':(142,598),'wrist_l':(438,598),
 'hip_r':(238,580),'hip_l':(342,580),'knee_r':(238,812),'knee_l':(368,812),
 'ankle_r':(242,958),'ankle_l':(405,958),'mouth':(285,256)}
# Partition regions. Outer edges overshoot the figure into background;
# inner edges sit in bg gaps or under the overlapping piece above.
REGION={
 'head':[(120,0),(455,0),(450,332),(414,318),(374,296),(342,278),(232,278),(205,308),(174,332),(132,348)],
 'torso':[(178,272),(398,272),(402,612),(382,628),(196,628),(176,612)],
 'pelvis':[(182,528),(398,528),(396,600),(390,668),(372,692),(290,662),(205,692),(178,668)],
 'sleeve_r':[(88,292),(194,292),(188,548),(96,548)],
 'sleeve_l':[(390,292),(502,292),(502,548),(396,548)],
 'fore_r':[(96,492),(188,492),(174,562),(162,626),(100,626)],
 'fore_l':[(404,492),(492,492),(492,626),(410,626),(410,562)],
 'hand_r':[(88,576),(178,576),(176,700),(88,700)],
 'hand_l':[(406,576),(492,576),(492,700),(404,700),(394,656),(400,618)],
 'thigh_r':[(178,552),(292,552),(288,842),(196,842),(182,700)],
 'thigh_l':[(286,552),(396,552),(402,700),(420,842),(322,842),(292,700)],
 'shin_r':[(190,782),(286,782),(282,982),(198,982)],
 'shin_l':[(316,782),(428,782),(438,982),(348,982)],
 'shoe_r':[(108,928),(282,928),(282,1032),(108,1032)],
 'shoe_l':[(352,928),(462,928),(462,1032),(352,1032)],
}
MOUTH_W=54  # canonical grill swap width px (front space)
def front_img():
    return Image.open(SHEET).convert('RGB').crop(FRONT_BOX)
def figure_mask(im):
    a=np.asarray(im).astype(int)
    navy=(a[:,:,2]>a[:,:,0]+15)&(a[:,:,0]<75)&(a[:,:,1]<95)
    floor=(a[:,:,2]>65)&(a[:,:,1]<75)&(a[:,:,0]>30)&(a[:,:,0]<145)
    cand=navy|floor
    lab,n=ndimage.label(cand)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    mask=~np.isin(lab,list(border))
    mask[:,545:]=False; mask[:18,:]=False  # neighbour panel / sheet header
    mask=ndimage.binary_fill_holes(mask)
    # keep largest component (the figure)
    lab,n=ndimage.label(mask)
    sizes=ndimage.sum(mask,lab,range(1,n+1)); mask=lab==(1+int(np.argmax(sizes)))
    return mask
def extract():
    im=front_img(); mask=figure_mask(im)
    np.save(f'{ROOT}/grease-pencil/figure-mask.npy',mask)
    os.makedirs(f'{ROOT}/pieces',exist_ok=True); meta={}
    rgb=np.asarray(im)
    for name,poly in REGION.items():
        reg=Image.new('L',im.size,0); ImageDraw.Draw(reg).polygon(poly,fill=255)
        m=mask&(np.asarray(reg)>0)
        m=ndimage.binary_erosion(m,iterations=1)  # kill navy fringe
        alpha=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9)))
        out=np.dstack([rgb,alpha]).astype(np.uint8)
        img=Image.fromarray(out,'RGBA'); bb=img.getchannel('A').getbbox(); img=img.crop(bb)
        pad=16; c=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0))
        c.alpha_composite(img,(pad,pad)); c.save(f'{ROOT}/pieces/{name}.png')
        arr=np.asarray(c)
        meta[name]={'size':c.size,'origin':[bb[0]-pad,bb[1]-pad],
          'border_alpha':int(max(arr[:2,:,3].max(),arr[-2:,:,3].max(),arr[:,:2,3].max(),arr[:,-2:,3].max())),
          'bbox_front':[int(bb[0]),int(bb[1]),int(bb[2]),int(bb[3])]}
    # grill mouth swap: feature ellipse feather from head close-up existing art
    sheet=Image.open(SHEET).convert('RGB')
    src=sheet.crop((852,512,1068,628)).rotate(-15,resample=Image.BICUBIC,expand=True)
    w,h=src.size; yy,xx=np.mgrid[0:h,0:w]
    ell=((xx-w*0.52)/(w*0.46))**2+((yy-h*0.52)/(h*0.44))**2
    alpha=np.clip((1-ell)*3,0,1)**0.7*255
    out=np.dstack([np.asarray(src),alpha]).astype(np.uint8)
    img=Image.fromarray(out,'RGBA'); bb=img.getchannel('A').getbbox(); img=img.crop(bb)
    pad=16; c=Image.new('RGBA',(img.width+2*pad,img.height+2*pad),(0,0,0,0)); c.alpha_composite(img,(pad,pad))
    c.save(f'{ROOT}/pieces/mouth_grill.png')
    meta['mouth_grill']={'size':c.size,'origin':[bb[0]-pad,bb[1]-pad],'border_alpha':0,
                         'source':'head close-up grill, ellipse feather, canonical width %d'%MOUTH_W}
    json.dump({'pieces':meta,'pivots':PIVOT,'canonical':{'mouth_w':MOUTH_W},
      'status':'NOT APPROVED - concept v3 NOT APPROVED, rig v1 SUPERSEDED (clipped arms), rig v2 NOT APPROVED pending owner verdict'},
      open(f'{ROOT}/pieces/meta.json','w'),indent=1)
    return meta,mask
_cache={}; META=None
def piece(name):
    if name not in _cache: _cache[name]=Image.open(f'{ROOT}/pieces/{name}.png').convert('RGBA')
    return _cache[name]
def origin(name):
    global META
    if META is None: META=json.load(open(f'{ROOT}/pieces/meta.json'))['pieces']
    return META[name]['origin']
def place(canvas,name,local_pivot,canvas_pivot,angle,scale,off):
    """single-axis Euler: piece rotated about its joint, joint lands on
    canvas_pivot (front space). Full-canvas alpha, no clip rect."""
    im=piece(name); ox,oy=origin(name)
    if scale!=1.0: im=im.resize((round(im.width*scale),round(im.height*scale)),Image.LANCZOS)
    px,py=(local_pivot[0]-ox)*scale,(local_pivot[1]-oy)*scale
    D=int(math.hypot(im.width,im.height))+8
    big=Image.new('RGBA',(D,D),(0,0,0,0)); big.alpha_composite(im,((D-im.width)//2,(D-im.height)//2))
    rot=big.rotate(angle,resample=Image.BICUBIC,expand=False)
    cx,cy=D/2,D/2; vx,vy=((D-im.width)//2+px)-cx,((D-im.height)//2+py)-cy
    th=math.radians(angle); rx=vx*math.cos(th)+vy*math.sin(th); ry=-vx*math.sin(th)+vy*math.cos(th)
    bb=rot.getchannel('A').getbbox(); rot=rot.crop(bb)
    canvas.alpha_composite(rot,(round(off[0]+canvas_pivot[0]*scale-(cx+rx)+bb[0]),
                                round(off[1]+canvas_pivot[1]*scale-(cy+ry)+bb[1])))
def rot_pt(pt,piv,deg):
    th=math.radians(-deg); vx,vy=pt[0]-piv[0],pt[1]-piv[1]
    return (piv[0]+vx*math.cos(th)-vy*math.sin(th),piv[1]+vx*math.sin(th)+vy*math.cos(th))
def render(pose=None,W=900,H=1400,bg=(24,18,52,255)):
    p=dict(head_tilt=0,arm_r=0,arm_l=0,fore_r=0,fore_l=0,hand_r=0,hand_l=0,
           mouth='rest',bob=0,leg_r=0,leg_l=0,shin_r=0,shin_l=0,lean=0)
    if pose: p.update(pose)
    c=Image.new('RGBA',(W,H),bg); d=ImageDraw.Draw(c)
    d.ellipse([W/2-270,H-115,W/2+270,H-42],fill=(64,32,120,255))
    S=1.24; off=(W/2-288*S+p['lean']*4,26+p['bob'])
    for side in 'rl':  # legs FK hip>knee>ankle
        hip=PIVOT[f'hip_{side}']; leg=p[f'leg_{side}']; shin=p[f'shin_{side}']
        knee=rot_pt(PIVOT[f'knee_{side}'],hip,leg)
        ankle=rot_pt(rot_pt(PIVOT[f'ankle_{side}'],hip,leg),knee,shin)
        place(c,f'shoe_{side}',PIVOT[f'ankle_{side}'],ankle,leg+shin,S,off)
        place(c,f'shin_{side}',PIVOT[f'knee_{side}'],knee,leg+shin,S,off)
        place(c,f'thigh_{side}',hip,hip,leg,S,off)
    place(c,'pelvis',PIVOT['hip_r'],PIVOT['hip_r'],0,S,off)
    for side,sgn in [('r',-1),('l',1)]:  # arms FK, hand under forearm under sleeve
        sh=PIVOT[f'shoulder_{side}']; arm=sgn*p[f'arm_{side}']; fore=sgn*p[f'fore_{side}']; hand=sgn*p[f'hand_{side}']
        elbow=rot_pt(PIVOT[f'elbow_{side}'],sh,arm)
        wrist=rot_pt(rot_pt(PIVOT[f'wrist_{side}'],sh,arm),elbow,fore)
        place(c,f'hand_{side}',PIVOT[f'wrist_{side}'],wrist,arm+fore+hand,S,off)
        place(c,f'fore_{side}',PIVOT[f'elbow_{side}'],elbow,arm+fore,S,off)
        place(c,f'sleeve_{side}',sh,sh,arm,S,off)
    place(c,'torso',(288,450),(288,450),0,S,off)
    place(c,'head',PIVOT['head'],PIVOT['head'],p['head_tilt'],S,off)
    if p['mouth']!='rest':
        im=piece('mouth_grill'); w=round(MOUTH_W*S*(1.18 if p['mouth']=='laugh' else 1.0))
        im=im.resize((w,round(im.height*w/im.width*(1.25 if p['mouth']=='laugh' else 1.0))),Image.LANCZOS)
        im=im.rotate(p['head_tilt'],resample=Image.BICUBIC,expand=True)
        mx,my=rot_pt(PIVOT['mouth'],PIVOT['head'],p['head_tilt'])
        c.alpha_composite(im,(round(off[0]+mx*S-im.width/2),round(off[1]+my*S-im.height/2)))
    return c
POSES={
 'idle':{},
 'talk':{'mouth':'grill','head_tilt':-3,'arm_r':18,'fore_r':26,'hand_r':8,'arm_l':10,'fore_l':14,'bob':-4},
 'laugh':{'mouth':'laugh','head_tilt':-7,'arm_r':30,'fore_r':20,'arm_l':30,'fore_l':20,'bob':-12},
 'raise':{'mouth':'grill','head_tilt':3,'arm_r':50,'fore_r':26,'hand_r':10,'arm_l':14,'fore_l':18,'bob':-5},
 'walk_r':{'leg_r':7,'leg_l':-7,'shin_r':4,'arm_r':-14,'arm_l':14,'fore_r':8,'fore_l':-6,'bob':-5},
 'walk_l':{'leg_r':-7,'leg_l':7,'shin_l':4,'arm_r':14,'arm_l':-14,'fore_r':-6,'fore_l':8,'bob':-5},
}
if __name__=='__main__':
    m,mask=extract(); print(len(m),'pieces border_max',max(v['border_alpha'] for v in m.values()))
    for n in ('sleeve_r','fore_r','hand_r','sleeve_l','fore_l','hand_l'):
        print(n,m[n]['bbox_front'])
    os.makedirs(f'{ROOT}/proof',exist_ok=True)
    sheet=Image.new('RGBA',(1350,1400),(24,18,52,255))
    for i,(n,pose) in enumerate(POSES.items()):
        sheet.alpha_composite(render(pose).resize((450,700)),((i%3)*450,(i//3)*700))
    sheet.convert('RGB').save(f'{ROOT}/proof/poses-v2.jpg',quality=90)
    render({}).convert('RGB').save(f'{ROOT}/proof/idle-v2.jpg',quality=92)
    print('done')
