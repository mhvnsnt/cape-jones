#!/usr/bin/env python3
"""AfroBeatz rig v5 FK render + gate + fluid proof.
Hierarchy: shoulder -> elbow -> wrist (cumulative single-axis Euler),
head tilt/bob, torso sway, chain pendulum, tails lag. Expression swaps
feature-only; nose ROI gated pixel-identical. Chain scene continuity."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=os.path.dirname(os.path.abspath(__file__))
LMd=json.load(open(f'{ROOT}/grease-pencil/landmarks.json'))
L={k:tuple(v) for k,v in LMd['landmarks'].items()}; META=LMd['pieces']
S=1.5; CW,CH=1240,1660; OX,OY=380,10  # src x0 -> canvas; y515 -> 10
def P(x,y): return ((x)*S+OX,(y-515)*S+OY)
PI={}
def piece(n):
    if n not in PI: PI[n]=Image.open(f'{ROOT}/pieces/{n}.png').convert('RGBA')
    return PI[n]
def place(canvas,img,pivot_px,target,ang,scale=S):
    """img piece px coords; pivot_px in piece px; target canvas; ang PIL CCW deg."""
    im=img.resize((max(1,int(img.width*scale)),max(1,int(img.height*scale))),Image.LANCZOS)
    px,py=pivot_px[0]*scale,pivot_px[1]*scale
    if ang:
        rot=im.rotate(ang,expand=True,resample=Image.BICUBIC)
        # pivot in rotated image: rotate offset from center
        cx,cy=im.width/2,im.height/2; th=math.radians(ang)
        vx,vy=px-cx,py-cy
        rx=rot.width/2+vx*math.cos(th)+vy*math.sin(th)
        ry=rot.height/2-vx*math.sin(th)+vy*math.cos(th)
        canvas.alpha_composite(rot,(int(target[0]-rx),int(target[1]-ry)))
    else:
        canvas.alpha_composite(im,(int(target[0]-px),int(target[1]-py)))
def src_piece(canvas,name,pivot_src,target_src,ang,scale=S):
    bb=META[name.replace('_clean','')]['bbox_src']
    place(canvas,piece(name),(pivot_src[0]-bb[0],pivot_src[1]-bb[1]),P(*target_src),ang,scale)
def swap(canvas,name,ink_w,anchor_src,ang=0,mirror=False):
    img=piece(name); bb=img.getchannel('A').getbbox(); ink=bb[2]-bb[0]
    sc=ink_w/ink
    if mirror: img=img.transpose(Image.FLIP_LEFT_RIGHT); bb=(img.width-bb[2],bb[1],img.width-bb[0],bb[3])
    place(canvas,img,((bb[0]+bb[2])/2,(bb[1]+bb[3])/2),P(*anchor_src),ang,scale=sc*S)
def rot_pt(p,piv,ang):
    """Rotate src point by PIL CCW ang (screen coords)."""
    th=math.radians(ang); vx,vy=p[0]-piv[0],p[1]-piv[1]
    return (piv[0]+vx*math.cos(th)+vy*math.sin(th),piv[1]-vx*math.sin(th)+vy*math.cos(th))
CANON={'eyes':86,'mouth':50,'hand':62}
def render(chain=True,eyes=None,mouth=None,sh_r=0,sh_l=0,el_r=0,el_l=0,wr_r=0,wr_l=0,
           hand_r=None,hand_l=None,bob=0,head_tilt=0,sway=0,chain_swing=0,tail_sway=0):
    c=Image.new('RGBA',(CW,CH),(22,18,42,255)); d=ImageDraw.Draw(c)
    ex,ey=P(145,1542); d.ellipse([ex-100*S,ey-10*S,ex+100*S,ey+12*S],fill=(12,10,26,255))
    # tails behind body
    swap(c,'headband_tails',118,(238,752+bob),ang=-8+tail_sway)
    src_piece(c,'body_core',(145,1020),(145,1020+bob),sway)
    # arms FK after torso, sleeve shaped inner edge over robe seam
    arms={}
    for side,sh_a,el_a,wr_a,hand in (('r',sh_r,el_r,wr_r,hand_r),('l',sh_l,el_l,wr_l,hand_l)):
        sh=L[f'shoulder_{side}']; el=L[f'elbow_{side}']; wr=L[f'wrist_{side}']
        sh_t=(sh[0],sh[1]+bob); el_t=rot_pt(el,sh,sh_a); el_t=(el_t[0],el_t[1]+bob)
        wr_t=rot_pt(rot_pt(wr,el,el_a),sh,sh_a); wr_t=(wr_t[0],wr_t[1]+bob)
        arms[side]=(sh_t,el_t,wr_t)
        # hand first (under forearm), then forearm (under sleeve cuff), then sleeve
        if hand:
            # proximal anchor (wrist end of hand ink) computed per piece,
            # placed at wrist + overlap along forearm axis, under forearm
            frac=LMd['hand_proximal_frac'][hand]; img=piece(hand)
            bb=img.getchannel('A').getbbox(); ink=bb[2]-bb[0]; sc=CANON['hand']/ink
            fx=frac[0]  # mirror applied once via off flip below
            prox=(bb[0]+fx*ink,bb[1]+frac[1]*(bb[3]-bb[1]))
            # hand center offset from proximal, rotated by arm angle
            cen=((bb[0]+bb[2])/2,(bb[1]+bb[3])/2)
            off=((cen[0]-prox[0])*sc,(cen[1]-prox[1])*sc)
            if side=='l': off=(-off[0],off[1])
            ang=sh_a+el_a+wr_a; th=math.radians(ang)
            roff=(off[0]*math.cos(th)+off[1]*math.sin(th),-off[0]*math.sin(th)+off[1]*math.cos(th))
            swap(c,hand,CANON['hand'],(wr_t[0]+roff[0],wr_t[1]+10+roff[1]),ang=ang,mirror=(side=='l'))
        else:
            src_piece(c,f'hand_native_{side}',wr,wr_t,sh_a+el_a+wr_a)
        src_piece(c,f'fore_{side}',el,el_t,sh_a+el_a)
        src_piece(c,f'sleeve_{side}',sh,sh_t,sh_a)
    if chain: swap(c,'chain',122,(140,892+bob),ang=3+chain_swing)
    # head + expressions (feature-only, nose untouched)
    head_piv=(145,790); ht=(145,790+bob)
    src_piece(c,'head_clean' if (eyes or mouth) else 'head',head_piv,ht,head_tilt)
    def face_pt(x,y):
        q=rot_pt((x,y),head_piv,head_tilt); return (q[0],q[1]+bob)
    if eyes: swap(c,eyes,CANON['eyes'],face_pt(146,687),ang=head_tilt)
    if mouth:
        mw,my={'mouth_shout':(56,754),'mouth_o':(44,752),'mouth_grin':(58,746),'mouth_rest':(56,746)}.get(mouth,(CANON['mouth'],746))
        swap(c,mouth,mw,face_pt(146,my),ang=head_tilt)
    return c
POSES={
 'idle':dict(),
 'idle_nochain':dict(chain=False),
 'rap_point':dict(sh_r=-52,el_r=-28,wr_r=-8,hand_r='hand_point',sh_l=10,el_l=14,
   eyes='eyes_angry',mouth='mouth_shout',head_tilt=3,bob=-5,sway=1.2),
 'rap_open':dict(sh_r=-34,el_r=-22,hand_r='hand_open_palm',sh_l=34,el_l=22,hand_l='hand_open_back',
   eyes='eyes_wide',mouth='mouth_o',bob=-7),
 'grab_mic':dict(sh_r=-38,el_r=-68,wr_r=10,hand_r='hand_grab',sh_l=6,el_l=10,
   eyes='eyes_half',mouth='mouth_grin',head_tilt=-3,bob=-4,sway=-1),
 'laugh':dict(sh_r=-16,el_r=-26,sh_l=16,el_l=26,eyes='eyes_closed',mouth='mouth_grin',bob=-8,head_tilt=2),
 'shout':dict(sh_r=-44,el_r=-36,hand_r='fist_r',sh_l=44,el_l=36,hand_l='fist_l',
   eyes='eyes_angry',mouth='mouth_shout',bob=-6),
 'walk':dict(sh_r=-10,el_r=-8,sh_l=10,el_l=8,bob=-6,sway=1.6,head_tilt=-1.5),
}
if __name__=='__main__':
    os.makedirs(f'{ROOT}/proof',exist_ok=True); imgs={}
    for name,kw in POSES.items():
        im=render(**kw); imgs[name]=im; im.convert('RGB').save(f'{ROOT}/proof/pose-{name}.jpg',quality=92)
    sheet=Image.new('RGB',(CW*4,CH*2),(22,18,42))
    for i,(n,im) in enumerate(imgs.items()): sheet.paste(im.convert('RGB'),((i%4)*CW,(i//4)*CH))
    sheet.resize((sheet.width//2,sheet.height//2)).save(f'{ROOT}/proof/poses-v5.jpg',quality=92)
    # zoom arms + face
    z=imgs['rap_open'].crop((0,300,CW,1150)); z.convert('RGB').save(f'{ROOT}/proof/zoom-arms-v5.jpg',quality=94)
    f=imgs['shout'].crop((int(P(80,640)[0]),int(P(80,640)[1]),int(P(215,800)[0]),int(P(215,800)[1])))
    f=f.resize((f.width*3,f.height*3),Image.NEAREST); f.convert('RGB').save(f'{ROOT}/proof/zoom-face-v5.jpg',quality=94)
    combos=[(None,None),('eyes_angry','mouth_shout'),('eyes_wide','mouth_o'),('eyes_half','mouth_grin'),('eyes_closed','mouth_rest')]
    sheet=Image.new('RGB',(5*420,520),(20,20,20)); dd=ImageDraw.Draw(sheet)
    for i,(e,mo) in enumerate(combos):
        im=render(eyes=e,mouth=mo); x0,y0=P(88,645); x1,y1=P(204,795)
        cc=im.crop((int(x0),int(y0),int(x1),int(y1))).resize((420,520),Image.NEAREST)
        sheet.paste(cc.convert('RGB'),(i*420,0)); dd.text((i*420+5,5),f'{e}/{mo}',fill=(255,255,0))
    sheet.save(f'{ROOT}/proof/zoom-face-combos-v5.jpg',quality=94)
    w=imgs['rap_open'].crop((0,650,CW,1250)); w.convert('RGB').save(f'{ROOT}/proof/zoom-wrists-v5.jpg',quality=94)
    # pieces on magenta
    files=sorted(os.listdir(f'{ROOT}/pieces')); sh=Image.new('RGB',(1500,1100),(255,0,255))
    for i,fn in enumerate(files):
        im=piece(fn[:-4]).copy(); im.thumbnail((240,260)); sh.paste(im,((i%6)*250,(i//6)*275),im)
    sh.save(f'{ROOT}/proof/pieces-magenta-v5.jpg',quality=92)
    # ---- gate ----
    from scipy import ndimage
    border=0; fringe={}
    DARK=['sleeve_r','sleeve_l','fore_r','fore_l','hand_native_r','hand_native_l','chain',
     'headband_tails','eyes_wide','eyes_half','eyes_angry','eyes_closed','mouth_rest',
     'mouth_grin','mouth_shout','mouth_o','hand_open_palm','hand_open_back','hand_grab','hand_point','fist_r','fist_l']
    for fn in files:
        a=np.asarray(piece(fn[:-4])).astype(int); al=a[:,:,3]
        border=max(border,int(al[:2].max()),int(al[-2:].max()),int(al[:,:2].max()),int(al[:,-2:].max()))
        if fn[:-4] in DARK:
            near=ndimage.binary_dilation(al<10,iterations=2)&(al>200)
            fringe[fn[:-4]]=int(((a[:,:,:3]>235).all(2)&near).sum())
    # nose ROI identical across every expression swap
    x0,y0=P(138,706); x1,y1=P(155,724)
    base=np.asarray(render()) [int(y0):int(y1),int(x0):int(x1)].astype(int)
    nose_max=0
    for e in ['eyes_wide','eyes_half','eyes_angry','eyes_closed']:
        for mo in ['mouth_rest','mouth_grin','mouth_shout','mouth_o']:
            im=np.asarray(render(eyes=e,mouth=mo))[int(y0):int(y1),int(x0):int(x1)].astype(int)
            nose_max=max(nose_max,int(np.abs(im-base).max()))
    # arm segment gap sweep: sample shoulder->elbow->wrist centers
    gap=0; tot=0
    for ang in range(-70,81,10):
        for el_a in (-50,-25,0,25):
            im=np.asarray(render(sh_r=ang,el_r=el_a,sh_l=-ang,el_l=-el_a))
            for side,sa,ea in (('r',ang,el_a),('l',-ang,-el_a)):
                sh=L[f'shoulder_{side}']; el=rot_pt(L[f'elbow_{side}'],sh,sa)
                wr=rot_pt(rot_pt(L[f'wrist_{side}'],L[f'elbow_{side}'],ea),sh,sa)
                for a,b in ((sh,el),(el,wr)):
                    for t in np.linspace(0.08,0.92,12):
                        px,py=P(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); tot+=1
                        if tuple(im[int(py),int(px),:3])==(22,18,42): gap+=1
    def gold(im):
        x0,y0=P(55,790); x1,y1=P(235,985)
        sub=np.asarray(im)[int(y0):int(y1),int(x0):int(x1)].astype(int)
        r,g,b=sub[:,:,0],sub[:,:,1],sub[:,:,2]
        return int(((r>165)&(g>125)&(b<80)&(r>b+95)).sum())
    gate={'border_alpha_max':border,'pieces':len(files),
     'white_fringe_dark_pieces':fringe,'white_fringe_total':sum(fringe.values()),
     'nose_roi_max_diff_all_swaps':nose_max,'arm_gap_samples':gap,'arm_samples':tot,
     'gold_px_chain_on':gold(render(chain=True)),'gold_px_chain_off':gold(render(chain=False)),
     'canonical_ink_w_src_px':CANON,'fk':'shoulder->elbow->wrist cumulative Euler',
     'poses':list(POSES)}
    # native-feature peek: native eye-white/mouth-corner pixels must be covered
    nat=np.asarray(render()).astype(int)
    def region_diff(e,mo,x0,y0,x1,y1):
        im=np.asarray(render(eyes=e,mouth=mo)).astype(int)
        a,b=P(x0,y0); c2,d2=P(x1,y1)
        sub_n=nat[int(b):int(d2),int(a):int(c2)]; sub_i=im[int(b):int(d2),int(a):int(c2)]
        yy2,xx2=np.mgrid[0:sub_n.shape[0],0:sub_n.shape[1]]
        cx2,cy2=sub_n.shape[1]/2,sub_n.shape[0]/2
        ell=((xx2-cx2)/(sub_n.shape[1]/2))**2+((yy2-cy2)/(sub_n.shape[0]/2))**2<0.72
        feat=ell&((sub_n[:,:,:3].mean(2)<55)|(sub_n[:,:,:3].mean(2)>165))
        covered=(np.abs(sub_i[:,:,:3].astype(int)-sub_n[:,:,:3]).max(2)>25)
        return float((feat&covered).sum()/max(feat.sum(),1))
    def identical_feat_frac(e,mo,x0,y0,x1,y1):
        im=np.asarray(render(eyes=e,mouth=mo)).astype(int)
        a,b=P(x0,y0); c2,d2=P(x1,y1)
        sn=nat[int(b):int(d2),int(a):int(c2)]; si=im[int(b):int(d2),int(a):int(c2)]
        feat=(sn[:,:,:3].mean(2)>165)  # native eye-whites/teeth: the peek defect
        ident=(np.abs(si[:,:,:3]-sn[:,:,:3]).max(2)<=10)
        return float((feat&ident).sum()/max(feat.sum(),1))
    peek_eye=1-max(identical_feat_frac(e,None,112,664,180,708) for e in ['eyes_wide','eyes_half','eyes_angry','eyes_closed'])
    peek_mouth=1-max(identical_feat_frac(None,mo,124,738,168,756) for mo in ['mouth_rest','mouth_grin','mouth_shout','mouth_o'])
    # white corner tips: bright px in corner boxes under mouth swaps
    def corner_bright(mo):
        im=np.asarray(render(eyes='eyes_closed',mouth=mo)).astype(int); tot=0
        for bx0,bx1 in ((108,124),(168,184)):
            a,b=P(bx0,748); c2,d2=P(bx1,772)
            sub=im[int(b):int(d2),int(a):int(c2)]
            tot+=int((sub[:,:,:3].mean(2)>180).sum())
        return tot
    gate['mouth_white_corner_bright_px']={mo:corner_bright(mo) for mo in ['mouth_rest','mouth_grin','mouth_shout','mouth_o']}
    gate['native_eye_feature_covered_frac']=round(peek_eye,4)
    gate['native_mouth_feature_covered_frac']=round(peek_mouth,4)
    # light speckle near alpha edge on arm/body pieces
    from scipy import ndimage as _nd
    speck=0
    for n in ['sleeve_r','sleeve_l','fore_r','fore_l']:
        a=np.asarray(piece(n)).astype(int); al=a[:,:,3]>10
        edge=al&~_nd.binary_erosion(al,iterations=3)
        speck+=int((edge&(a[:,:,:3].mean(2)>170)).sum())
    gate['arm_body_light_edge_speckle_px']=speck
    gate['pass']=bool(border==0 and gate['white_fringe_total']==0 and nose_max<=5 and gap==0
        and peek_eye>0.85 and peek_mouth>0.80 and speck==0 and max(gate['mouth_white_corner_bright_px'].values())<400
        and gate['gold_px_chain_on']>3000 and gate['gold_px_chain_off']<400)
    json.dump(gate,open(f'{ROOT}/proof/gate-v5.json','w'),indent=1); print(json.dumps(gate,indent=1))
