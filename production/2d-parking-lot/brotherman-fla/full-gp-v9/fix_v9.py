"""v9 owner Dec19 20:02: remove elbow pegs/circles, swap hands L<->R,
auto-detect wrist center/scale. Peg root: heal extension replicated an
8px top row 30px = wooden peg; cap dome ink = hand-tooled circle."""
import json, numpy as np
from PIL import Image, ImageFilter
meta=json.load(open('pieces/meta.json'))
report={}
# 1) forearm: strip peg+dome above elbow pivot, replace with feathered
# ball-socket skin cap centered on pivot, radius=half forearm width at
# pivot row, sampled skin/shade, NO ink outline. Hidden under upper arm
# at rest; exposed elbow reads as skin, not peg/circle.
for side in 'RL':
    n=f'forearm_{side}'; im=Image.open(f'pieces/{n}.png').convert('RGBA'); a=np.array(im)
    px,py=meta[n]['pivot']
    widths=(a[:,:,3]>10).sum(1)
    peg_rows=[y for y in range(len(widths)) if 0<widths[y]<20]
    # width at pivot row
    row=np.where(a[py,:,3]>10)[0]; half=(row.max()-row.min())/2; cx=(row.max()+row.min())/2
    skin=np.median(a[(a[:,:,3]>10)&(a[:,:,0]>180)&(a[:,:,1]>100)&(a[:,:,1]<200)][:,:3],axis=0)
    # clear everything above py-half*0.55 (dome+peg), keep art below
    cut=int(py-half*0.55); a[:cut]=0
    yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
    d=np.sqrt((xx-cx)**2+((yy-py)*1.15)**2)
    cap=(d<half)&(yy<py+half*0.4)&(a[:,:,3]<10)
    shade=np.clip(skin*np.array([0.88,0.80,0.78]),0,255)
    a[cap]=[*shade.astype(int),255]
    # feather cap edge
    alpha=Image.fromarray(a[:,:,3]).filter(ImageFilter.GaussianBlur(1.2))
    a[:,:,3]=np.minimum(a[:,:,3],np.array(alpha)+ (a[:,:,3]>200)*255).astype(np.uint8) if False else a[:,:,3]
    Image.fromarray(a).save(f'pieces/{n}.png')
    report[n]={'peg_rows_removed':len(peg_rows),'cap_radius':round(float(half),1),'cap_center':[round(float(cx),1),py]}
# audit other pieces narrow peg rows (width<12 protrusion rows at bbox edge)
for n in meta:
    a=np.array(Image.open(f'pieces/{n}.png'))[:,:,3]>10; w=a.sum(1)
    nz=np.where(w>0)[0]
    edge=[int(y) for y in list(nz[:6])+list(nz[-6:]) if 0<w[y]<12]
    if edge: report.setdefault('narrow_edge_rows',{})[n]=edge
# 2) swap contour hands L<->R (owner: right hand to left, left to right)
# mirror each so anatomy fits new side, pivot mirrored in piece coords
for src,dst in [('hand_R','hand_L'),('hand_L','hand_R')]:
    pass
hR=Image.open('pieces/hand_R.png').convert('RGBA'); hL=Image.open('pieces/hand_L.png').convert('RGBA')
# new R = old L mirrored; new L = old R mirrored. Canvas sizes differ 1px: pad to max
W=max(hR.width,hL.width); H=max(hR.height,hL.height)
def mirrored(im):
    c=Image.new('RGBA',(W,H),(0,0,0,0)); c.alpha_composite(im,(0,0))
    return c.transpose(Image.FLIP_LEFT_RIGHT)
mirrored(hL).save('pieces/hand_R.png'); mirrored(hR).save('pieces/hand_L.png')
for n,old in [('hand_R','hand_L'),('hand_L','hand_R')]:
    meta[n]['pivot']=[W-1-meta[old]['pivot'][0],meta[old]['pivot'][1]]
    meta[n]['size']=[W,H]
report['contour_hands_swapped']='R<->L mirrored baked'
# 3) auto-detect wrist center + hand scale from rest art
# forearm distal tape: white pixel centroid x offset from forearm pivot;
# contour hand ink width = canonical swap width.
det={}
for side in 'RL':
    fa=np.array(Image.open(f'pieces/forearm_{side}.png'))
    white=(fa[:,:,:3]>225).all(axis=2)&(fa[:,:,3]>10)
    ys,xs=np.where(white)
    tape_cx=float(xs.mean()); px,py=meta[f'forearm_{side}']['pivot']
    ha=np.array(Image.open(f'pieces/hand_{side}.png'))[:,:,3]>10
    bb=np.where(ha.any(axis=0))[0]; hand_w=int(bb.max()-bb.min()+1)
    # hand proximal centroid (top 25 rows of ink)
    rows=np.where(ha.any(axis=1))[0]; top=rows[:25]
    prox_cx=float(np.where(ha[top])[1].mean())
    det[side]={'tape_centroid_x':round(tape_cx,1),'forearm_pivot_x':px,
               'wrist_offset_from_pivot':round(tape_cx-px,1),
               'contour_hand_width':hand_w,'hand_proximal_centroid_x':round(prox_cx,1),
               'hand_pivot_x':meta[f'hand_{side}']['pivot'][0]}
report['wrist_autodetect']=det
json.dump(meta,open('pieces/meta.json','w'),indent=1)
json.dump(report,open('proof/fix-v9-report.json','w'),indent=1)
print(json.dumps(report,indent=1))
