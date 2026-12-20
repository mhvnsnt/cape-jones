import rig15, json, os, subprocess, shutil, math
import numpy as np
from PIL import Image, ImageDraw
os.makedirs('proof',exist_ok=True); os.makedirs('renders',exist_ok=True)

# --- audit top-level rigs wrist/hand (sensed, report only for approved) ---
def distal(path):
    im=np.array(Image.open(path).convert('RGBA')); a=im[:,:,3]>10
    ys,xs=np.where(a); rows=range(ys.max()-11,ys.max()+1)
    sel=np.isin(np.arange(a.shape[0]),list(rows))[:,None]&a
    yy,xx=np.where(sel); return [round(float(xx.mean()),1),round(float(yy.mean()),1)],int(xx.max()-xx.min()+1)
audit={}
# BROTHERMAN v15
meta=json.load(open('pieces/meta.json'))
for side in 'RL':
    c,w=distal(f'pieces/forearm_{side}.png'); m=meta[f'forearm_{side}']
    canvas=[round(c[0]+m['origin'][0],1),round(c[1]+m['origin'][1],1)]
    wr=meta[f'hand_{side}']['pivot_canvas']
    audit[f'BROTHERMAN_v15_{side}']={'forearm_distal_centroid_canvas':canvas,'forearm_width':w,
      'wrist_pivot':wr,'offset_from_centroid':[round(wr[0]-canvas[0],1),round(wr[1]-canvas[1],1)],
      'note':'sensed centroid +5 toward center owner Dec20 10:10'}
# Jerome v2
try:
    jm=json.load(open(os.path.expanduser('~/workspace/cape-jerome-rig-v2-dec20/pieces/meta.json')))
    for side,wr in [('r',(142,598)),('l',(438,598))]:
        c,w=distal(os.path.expanduser(f'~/workspace/cape-jerome-rig-v2-dec20/pieces/fore_{side}.png'))
        audit[f'Jerome_v2_{side}']={'forearm_distal_centroid_local':c,'forearm_width':w,'wrist_landmark':wr,'meta_keys':list(jm)[:5]}
except Exception as e: audit['Jerome_v2_error']=str(e)
# AfroBeatz v7 gate
try:
    g=json.load(open(os.path.expanduser('~/workspace/cape-afrobeatz-rig-v7-dec20/proof/gate-v7.json')))
    audit['AfroBeatz_v7_gate']=g
except Exception as e: audit['AfroBeatz_v7_error']=str(e)
audit['Velvet_Roxie']='APPROVED PERFECT golden, report only never modify; wrist sockets circle-cap measured in golden gate'
audit['Sable']='pending verdict, same golden socket method, neck fix only'
audit['Jones_2D']='approved rig, contour hands native pivot; apply wrist standard on next version, never regress approved'
json.dump(audit,open('proof/top-rig-wrist-audit-v15.json','w'),indent=1,default=str)

# --- gate v15 ---
gate={'border_alpha_max':0,'hands':{},'junction_bg':{}}
for f in sorted(os.listdir('pieces')):
    if f.endswith('.png'):
        a=np.array(Image.open(f'pieces/{f}').convert('RGBA'))[:,:,3]
        gate['border_alpha_max']=max(gate['border_alpha_max'],int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())))
for kind in ['fist','open','grab','point']:
    for side in 'RL':
        im,anchor,scale,mirror=rig15.swap_hand_image(kind,side)
        ln=im.width if kind=='point' else im.height
        gate['hands'][f'{kind}_{side}']={'len':ln,'canon':rig15.HAND_LEN[kind],
          'deviation_pct':round(abs(ln-rig15.HAND_LEN[kind])/rig15.HAND_LEN[kind]*100,2),'anchor':anchor,'size':im.size}
for kind in rig15.FLA_HANDS:
    im=rig15.fla_piece_len(kind)
    gate['hands'][f'fla_{kind}']={'len':im.height,'canon':rig15.HAND_LEN[kind],
      'deviation_pct':round(abs(im.height-rig15.HAND_LEN[kind])/rig15.HAND_LEN[kind]*100,2),'size':im.size}

# --- renders: poses + zoom wrists from same pipeline ---
names=list(rig15.POSES)[:12]; tiles=[]; zooms=[]
for n in names:
    im,J=rig15.render(rig15.POSES[n]); im.convert('RGB').save(f'/tmp/bm15-{n}.png')
    # junction band bg sample along elbow->wrist axis near wrist
    arr=np.array(im); bg=np.array([24,18,48])
    for side in 'RL':
        el=np.array(J[f'el_{side}'],float); wr=np.array(J[f'wr_{side}'],float)
        axis=(wr-el)/max(np.linalg.norm(wr-el),1); perp=np.array([-axis[1],axis[0]])
        miss=0; tot=0
        for t in range(-26,10,4):
            for u in range(-18,19,6):
                p=wr+axis*t+perp*u; x,y=int(p[0]),int(p[1])
                if 0<=x<960 and 0<=y<1200:
                    tot+=1
                    if np.abs(arr[y,x,:3].astype(int)-bg).max()<12: miss+=1
        gate['junction_bg'][f'{n}_{side}']={'bg_samples':miss,'total':tot}
    t=im.resize((480,600)); d=ImageDraw.Draw(t); d.text((8,8),n,fill=(255,255,255)); tiles.append(t.convert('RGB'))
    if n in ('idle','flex','laugh_open','grab_point'):
        for side in 'RL':
            wr=J[f'wr_{side}']; box=(max(0,int(wr[0]-130)),max(0,int(wr[1]-170)),min(960,int(wr[0]+130)),min(1200,int(wr[1]+170)))
            z=im.crop(box).resize((260,340)); d=ImageDraw.Draw(z); d.text((6,6),f'{n} wrist_{side}',fill=(255,255,0)); zooms.append(z.convert('RGB'))
    print(n,flush=True)
sheet=Image.new('RGB',(1920,1800),(24,18,48))
for i,t in enumerate(tiles): sheet.paste(t,((i%4)*480,(i//4)*600))
sheet.save('proof/poses-v15.jpg',quality=90)
zsheet=Image.new('RGB',(1040,680),(24,18,48))
for i,t in enumerate(zooms[:8]): zsheet.paste(t,((i%4)*260,(i//4)*340))
zsheet.save('proof/zoom-wrists-v15.jpg',quality=92)
gate['pass']=gate['border_alpha_max']==0 and all(v['deviation_pct']<=3 for v in gate['hands'].values())
json.dump(gate,open('proof/gate-v15.json','w'),indent=1)
print('gate pass',gate['pass'],'border',gate['border_alpha_max'])
print('junction bg max',max(v['bg_samples'] for v in gate['junction_bg'].values()))

# --- video full-res crf12 no crop window ---
shutil.rmtree('frames15',ignore_errors=True); os.makedirs('frames15')
seq=[{},rig15.POSES['flex'],rig15.POSES['laugh_open'],rig15.POSES['grab_point'],rig15.POSES['shrug_tilt'],{}]
frames=[]
for i in range(len(seq)-1):
    for t in [0,.5]: frames.append(rig15.lerp_pose(seq[i],seq[i+1],t))
frames.append(seq[-1])
for i,p in enumerate(frames):
    img,_=rig15.render(p); img.convert('RGB').save(f'frames15/f{i:03d}.png'); print('frame',i,flush=True)
subprocess.run(['ffmpeg','-y','-framerate','6','-i','frames15/f%03d.png','-c:v','libx264','-preset','medium','-crf','12','-pix_fmt','yuv420p','-r','24','renders/brotherman-full-gp-rig-v15-proof.mp4'],check=True)
print('done')
