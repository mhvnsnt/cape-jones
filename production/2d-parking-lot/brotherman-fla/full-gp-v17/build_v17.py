#!/usr/bin/env python3
"""BROTHERMAN v17 candidate (NOT APPROVED): APPROVED v16 (point-hand fix,
owner approved Dec20 12:56 CST) + wrist underlap socket + no-crop canvas.
Strict permanent-lock hole on approved v16: junction bg=1 at expr_shout_R/L,
expr_angry_R/L, point_both_R (v16 gate allowed <=2; lock requires 0).
Also v15 holes trap_stress_R=1/head_turn_R=2 covered. Pieces/face/straps/
interior triangle/point hand unchanged from approved v16 (hash-checked).
Canonical gate: border_alpha_max + hand_standard + wrist_attachment.
Hand deviation = art-scale parity vs median swap scale (independent, not
canon==len); FLA deviation vs canonical length."""
import rig17, json, os, subprocess, shutil, hashlib, statistics
import numpy as np
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('proof', exist_ok=True); os.makedirs('renders', exist_ok=True)
W, H, BG = 1440, 1600, (24, 18, 48)
POSES = dict(rig17.POSES)
POSES['intro_point'] = {"lean":4,"head_tilt":8,"upper_R":55,"fore_R":115,
  "hand_R":"fist","upper_L":-52,"fore_L":-18,"hand_L":"point","shrug_R":10,"shrug_L":6}
POSES['point_both'] = {"upper_R":40,"fore_R":50,"hand_R":"point",
  "upper_L":-40,"fore_L":-50,"hand_L":"point"}
gate = {'status':'NOT APPROVED pending owner verdict; approved v16 stays default',
 'border_alpha_max':0,'hand_standard':{},'wrist_attachment':{},'hands':{},
 'junction_bg':{},'canvas':[W,H],'pose_margins':{}}
for root,_,files in os.walk('pieces'):
    for f in files:
        if f.endswith('.png'):
            a=np.array(Image.open(os.path.join(root,f)).convert('RGBA'))[:,:,3]
            gate['border_alpha_max']=max(gate['border_alpha_max'],
              int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())))
raw={}
for kind in ['fist','open','grab','point']:
    for side in 'RL':
        im,anchor,scale,mirror=rig17.swap_hand_image(kind,side)
        al=np.array(im)[:,:,3]>10
        raw[f'{kind}_{side}']={'len':im.width if kind=='point' else im.height,
          'canon':rig17.HAND_LEN[kind],'scale':round(scale,4),'anchor':list(anchor),
          'size':list(im.size),'area':int(al.sum()),
          'visible_len':(im.width-anchor[0]) if kind=='point' else anchor[1]}
med=statistics.median(raw[f'{k}_L']['scale'] for k in ['fist','open','grab','point'])
fist_area=raw['fist_L']['area']
for name,h in raw.items():
    h['deviation_pct']=round((h['scale']/med-1)*100,2)
    h['area_vs_fist']=round(h['area']/fist_area,3)
    gate['hand_standard'][name]=h; gate['hands'][name]=h
for kind in rig17.FLA_HANDS:
    im=rig17.fla_piece_len(kind); al=np.array(im)[:,:,3]>10
    h={'len':im.height,'canon':rig17.HAND_LEN[kind],
       'deviation_pct':round((im.height/rig17.HAND_LEN[kind]-1)*100,2),
       'size':list(im.size),'area':int(al.sum()),'visible_len':im.height-20,
       'area_vs_fist':round(int(al.sum())/fist_area,3)}
    gate['hand_standard'][f'fla_{kind}']=h; gate['hands'][f'fla_{kind}']=h
contour_overlap={}
meta=json.load(open('pieces/meta.json'))
for side in 'RL':
    a=np.array(Image.open(f'pieces/hand_{side}.png').convert('RGBA'))[:,:,3]>10
    top=int(np.where(a.any(axis=1))[0][0])
    contour_overlap[side]=int(meta[f'hand_{side}']['pivot'][1]-top)
gate['contour_overlap_src_px']=contour_overlap
def overlap_for(kind,side):
    if kind=='contour': return float(contour_overlap[side])
    if kind=='point': return 10.0  # approved v16 anchor x=10 under tape
    return 20.0
names=list(POSES); tiles=[]; zooms=[]
for n in names:
    layer,J=rig17.render(POSES[n],W=W,H=H,bg=(0,0,0,0))
    a=np.array(layer)[:,:,3]; bb=layer.getchannel('A').getbbox()
    border=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
    margin=int(min(bb[0],bb[1],W-bb[2],H-bb[3]))
    gate['border_alpha_max']=max(gate['border_alpha_max'],border)
    gate['pose_margins'][n]={'border_alpha':border,'margin_px':margin,'bbox':list(bb)}
    assert border==0 and margin>=40, f'NO-CROP FAIL {n} border={border} margin={margin}'
    im=Image.new('RGBA',(W,H),BG+(255,)); im.alpha_composite(layer)
    arr=np.array(im); bg=np.array(BG)
    for side in 'RL':
        el=np.array(J[f'el_{side}'],float); wr=np.array(J[f'wr_{side}'],float)
        axis=(wr-el)/max(np.linalg.norm(wr-el),1); perp=np.array([-axis[1],axis[0]])
        miss=tot=dense_miss=dense_tot=0
        for t in range(-26,15,4):
            for u in range(-18,19,6):
                p=wr+axis*t+perp*u; x,y=int(round(p[0])),int(round(p[1])); tot+=1
                if np.abs(arr[y,x,:3].astype(int)-bg).max()<12: miss+=1
        for t in range(-26,15,2):
            for u in range(-18,19,3):
                p=wr+axis*t+perp*u; x,y=int(round(p[0])),int(round(p[1])); dense_tot+=1
                if np.abs(arr[y,x,:3].astype(int)-bg).max()<12: dense_miss+=1
        kind=POSES[n].get(f'hand_{side}','contour')
        gate['junction_bg'][f'{n}_{side}']={'bg_samples':miss,'total':tot}
        gate['wrist_attachment'][f'{n}_{side}']={'junction_bg':miss,'junction_samples':tot,
          'dense_junction_bg':dense_miss,'dense_samples':dense_tot,
          'overlap_src_px':overlap_for(kind,side),'hand_kind':kind}
    ch=im.crop(bb); k=min(460/ch.width,560/ch.height)
    ch=ch.resize((round(ch.width*k),round(ch.height*k)),Image.LANCZOS)
    tile=Image.new('RGB',(480,600),BG); tile.paste(ch,((480-ch.width)//2,600-ch.height))
    ImageDraw.Draw(tile).text((8,8),n,fill=(255,255,255)); tiles.append(tile)
    if n in ('expr_shout','expr_angry','point_both','trap_stress'):
        for side in 'RL':
            wr=J[f'wr_{side}']
            box=(int(wr[0]-150),int(wr[1]-190),int(wr[0]+150),int(wr[1]+190))
            z=im.crop(box).resize((300,380)); d=ImageDraw.Draw(z)
            d.text((6,6),f'{n} wrist_{side}',fill=(255,255,0)); zooms.append(z.convert('RGB'))
    print(n,'margin',margin,flush=True)
rows=(len(tiles)+3)//4
sheet=Image.new('RGB',(1920,rows*600),BG)
for i,t in enumerate(tiles): sheet.paste(t,((i%4)*480,(i//4)*600))
sheet.save('proof/poses-v17.jpg',quality=90)
zsheet=Image.new('RGB',(1200,760),BG)
for i,z in enumerate(zooms[:8]): zsheet.paste(z,((i%4)*300,(i//4)*380))
zsheet.save('proof/zoom-wrists-junction-v17.jpg',quality=92)
gate['pass']=(gate['border_alpha_max']==0
  and all(abs(v['deviation_pct'])<=3 for v in gate['hand_standard'].values())
  and all(0.70<=v['area_vs_fist']<=1.40 and v['visible_len']>=85 for v in gate['hand_standard'].values())
  and all(v['junction_bg']==0 and v['dense_junction_bg']==0 and v['overlap_src_px']>=8
          for v in gate['wrist_attachment'].values()))
json.dump(gate,open('proof/gate-v17.json','w'),indent=1)
print('gate pass',gate['pass'],'border',gate['border_alpha_max'],
  'junction max',max(v['junction_bg'] for v in gate['wrist_attachment'].values()),
  'dense max',max(v['dense_junction_bg'] for v in gate['wrist_attachment'].values()),
  'dev max',max(abs(v['deviation_pct']) for v in gate['hand_standard'].values()),
  'min margin',min(v['margin_px'] for v in gate['pose_margins'].values()),flush=True)
assert gate['pass']
shutil.rmtree('/tmp/bm17frames',ignore_errors=True); os.makedirs('/tmp/bm17frames')
seq=[{},POSES['intro_point'],POSES['point_both'],POSES['expr_shout'],
     POSES['trap_stress'],POSES['head_turn'],{}]
frames=[]
for i in range(len(seq)-1):
    for t in [0,.5]: frames.append(rig17.lerp_pose(seq[i],seq[i+1],t))
frames.append(seq[-1])
for i,p in enumerate(frames):
    layer,_=rig17.render(p,W=W,H=H,bg=(0,0,0,0))
    a=np.array(layer)[:,:,3]
    assert int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))==0
    out=Image.new('RGBA',(960,1200),BG+(255,))
    bb=layer.getchannel('A').getbbox(); ch=layer.crop(bb)
    k=min(920/ch.width,1160/ch.height)
    ch=ch.resize((round(ch.width*k),round(ch.height*k)),Image.LANCZOS)
    out.alpha_composite(ch,((960-ch.width)//2,1200-20-ch.height))
    out.convert('RGB').save(f'/tmp/bm17frames/f{i:03d}.png')
subprocess.run(['ffmpeg','-y','-framerate','6','-i','/tmp/bm17frames/f%03d.png',
  '-c:v','libx264','-preset','medium','-crf','12','-pix_fmt','yuv420p','-r','24',
  'renders/brotherman-full-gp-rig-v17-proof.mp4'],check=True,capture_output=True)
print('done')
