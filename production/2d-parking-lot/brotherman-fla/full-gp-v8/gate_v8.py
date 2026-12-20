import rig8, json, os, glob
import numpy as np
from PIL import Image
res={}
# square-crop audit ALL pieces: border alpha must be 0, straight border run 0
bad={}
for p in sorted(glob.glob('pieces/*.png')+glob.glob('pieces/fla/*.png')):
    a=np.array(Image.open(p).convert('RGBA'))[:,:,3]
    border=int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
    if border>10: bad[p]=border
res['border_alpha_bad']=bad
# head canonical height (chin-crown) all kinds, perspective only scale
res['fla_head_heights']={k:rig8.fla_head(k).height for k in rig8.FLA_HEADS}
res['fla_head_widths']={k:rig8.fla_head(k).width for k in rig8.FLA_HEADS}
res['contour_head_h']=191
res['head_scale_rule']='height locked 191 all swaps; scale only uniform perspective factor whole body'
# fist back-view both sides, under forearm layer order in code
src=open('rig8.py').read()
res['fist_back_source_both']='hand_fist_L" if kind=="fist"' in src
res['hand_under_forearm']=src.index('draw_swap_hand(c, kind, side')<src.index('draw(c, f"forearm_{side}"',src.index('def arm_front'))
# girdle wedge sweep bg samples (neck-shoulder-chest + armpit)
bg=np.array([24,18,48]); worst=0
for upper in range(-150,151,30):
 for shrug in (0,20,40):
  for tilt in (-30,0,30):
    pose={"upper_R":upper,"upper_L":-upper,"shrug_R":shrug,"shrug_L":shrug,"head_tilt":tilt}
    img,J=rig8.render(pose); a=np.array(img.convert('RGB')).astype(int)
    neck=np.array(J['neck'])
    for side in 'RL':
        sh=np.array(J[f'sh_{side}']); chest=np.array([480,354])
        for t in np.linspace(0.15,0.85,8):
            for u in np.linspace(0.35,0.75,5):
                p=(neck*(1-t)+sh*t)*(1-u)+chest*u; x,y=int(p[0]),int(p[1])
                if 0<=x<960 and 0<=y<1200 and np.abs(a[y,x]-bg).max()<12: worst+=1
res['girdle_wedge_bg_samples']=worst
res['pose_errors']={n:rig8.validate_pose(p) for n,p in rig8.POSES.items()}
res['PASS']=not bad and worst==0 and all(v==191 for v in res['fla_head_heights'].values()) and res['fist_back_source_both'] and res['hand_under_forearm'] and not any(res['pose_errors'].values())
json.dump(res,open('proof/gate-v8.json','w'),indent=1); print(json.dumps(res,indent=1))
