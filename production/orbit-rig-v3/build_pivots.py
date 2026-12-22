#!/usr/bin/env python3
"""Measured anatomical pivot/grid standard. Cape front joints from body-pivots.json
(template-matched offsets, anatomically placed, visually checked); other directions
x-scaled by MEASURED figure alpha width; cast from verdict-sheet front-cell bbox +
Cape proportional schema, labelled template-derived (piece packs not local)."""
import json, math, os
from PIL import Image, ImageDraw
R=os.path.expanduser('~/workspace/cape-jones-rig'); A=f'{R}/assets'
front=json.load(open(f'{A}/pieces-front/body-pivots.json'))
J=front['joints_fig']; FW,FH=front['figure_size']
# grid: origin ground-centre, 1000 units = alpha figure height (1400px), x right, y up
H_PX=1400.0; U=1000.0/H_PX; CX=322.0; GROUND=1408.0
def grid(px,py): return [round((px-CX)*U,1), round((GROUND-py)*U,1)]
def seg(a,b):
 dx,dy=b[0]-a[0],b[1]-a[1]
 return {'from':a,'to':b,'length_px':round(math.hypot(dx,dy),1),
  'length_units':round(math.hypot(dx,dy)*U,1),'dx_px':dx,'dy_px':dy,
  'angle_from_vertical_deg':round(math.degrees(math.atan2(dx,dy)),1)}
BONES=[('neck','waist'),('shoulder_L','elbow_L'),('elbow_L','wrist_L'),
 ('shoulder_R','elbow_R'),('elbow_R','wrist_R'),('hip_L','knee_L'),('knee_L','ankle_L'),
 ('hip_R','knee_R'),('knee_R','ankle_R'),('shoulder_L','shoulder_R'),('hip_L','hip_R'),('waist','hip_L'),('waist','hip_R')]
dirs=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
cape={'character':'cape-jones','standard':'PIVOT-GRID-STANDARD-DEC22',
 'grid':{'origin':'ground centre under figure','units':'1000 units = alpha figure height','x':'right','y':'up','px_per_unit':round(1/U,3)},
 'figure_px':[FW,FH],'alpha_height_px':1400,'directions':{}}
for d in dirs:
 im=Image.open(f'{A}/directions/cape-jones-{d}.png'); bb=im.getbbox()
 w=bb[2]-bb[0]; cx=(bb[0]+bb[2])/2; sx=w/628.0  # front alpha width 628
 joints={}
 for k,(x,y) in J.items():
  nx = x if d=='front' else round(cx+(x-CX)*sx)
  joints[k]={'px':[nx,y],'grid_units':[round((nx-cx)*U,1),round((GROUND-y)*U,1)],
   'method':'measured-front (body-pivots.json)' if d=='front' else 'x scaled by measured alpha width ratio %.3f; y anatomical band'%sx}
 # cape attach = neck, offset shoulders
 joints['cape_attach_L']={'px':[joints['shoulder_L']['px'][0]+40,300],'grid_units':[round((joints['shoulder_L']['px'][0]+40-cx)*U,1),round((GROUND-300)*U,1)],'grid_units':[round((joints['shoulder_R']['px'][0]-40-cx)*U,1),round((GROUND-300)*U,1)],'method':'shoulder inset 40px, y300 collar band'}
 joints['cape_attach_R']={'px':[joints['shoulder_R']['px'][0]-40,300],'grid_units':[round((joints['shoulder_L']['px'][0]+40-cx)*U,1),round((GROUND-300)*U,1)],'grid_units':[round((joints['shoulder_R']['px'][0]-40-cx)*U,1),round((GROUND-300)*U,1)],'method':'shoulder inset 40px, y300 collar band'}
 cape['directions'][d]={'figure_px':list(im.size),'alpha_bbox':list(bb),'alpha_width_px':w,
  'width_ratio_vs_front':round(sx,3),'joints':joints,
  'bones':{f'{a}->{b}':seg(joints[a]['px'],joints[b]['px']) for a,b in BONES},
  'pieces':sorted(f for f in os.listdir(f'{A}/pieces-{d}') if f.endswith('.png'))}
# joint overlap caps: distance pivot->piece alpha edge opposite limb (front masked)
caps={}
for piece,joint in [('upper_arm_L','shoulder_L'),('upper_arm_R','shoulder_R'),('forearm_hand_L','elbow_L'),
 ('forearm_hand_R','elbow_R'),('thigh_L','hip_L'),('thigh_R','hip_R'),('shin_boot_L','knee_L'),('shin_boot_R','knee_R')]:
 p=front['pieces'][piece]; off=p['offset_fig']; piv=p['pivot_in_piece']
 im=Image.open(f'{A}/pieces-front-masked/{piece}.png'); bb=im.getbbox()
 caps[joint]={'piece':piece,'pivot_in_piece_px':piv,'piece_offset_px':off,
  'alpha_bbox_in_piece':list(bb),'cap_above_pivot_px':max(0,piv[1]-bb[1]),
  'cap_below_pivot_px':max(0,bb[3]-piv[1]),'cap_left_px':max(0,piv[0]-bb[0]),'cap_right_px':max(0,bb[2]-piv[0]),
  'rule':'rotate about pivot; cap overlap must stay >=20px over parent piece at extremes or redraw extreme required'}
cape['joint_overlap_caps_front']=caps
cape['rotation_limits_deg']={'shoulder':[-170,170],'elbow':[-150,10],'wrist':[-90,90],'hip':[-120,120],'knee':[-10,150],'ankle':[-60,60],'neck':[-45,45],'waist':[-40,40]}
json.dump(cape,open(f'{A}/pivots/cape-jones-pivots.json','w'),indent=1)
# cast template tables from verdict sheets (8 cols x5 rows, front=col0, level=row2)
cast={'brotherman':'brotherman-40sheet.jpg','afrobeatz':'afrobeatz-40sheet.jpg','sable':'sable-catsuit-40sheet.jpg',
 'velvet':'velvet-40sheet.jpg','roxie':'roxie-catsuit-40sheet.jpg','pantera':'pantera-2d-40sheet.jpg','jerome':'jerome-40sheet.jpg'}
prop={k:[(x-CX)/628.0,(GROUND-y)/1400.0] for k,(x,y) in J.items()}  # x/width, y/height from ground
for name,sheet in cast.items():
 im=Image.open(f'{R}/verdict/{sheet}').convert('RGB'); W,H=im.size
 cell=im.crop((0,int(H*2/5),int(W/8),int(H*3/5)))
 # figure bbox vs dark bg: non-dark pixels
 import numpy as np
 a=np.asarray(cell).astype(int); mask=a.sum(2)>90
 ys,xs=np.where(mask)
 bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else [0,0,cell.size[0],cell.size[1]]
 w,h=bb[2]-bb[0],bb[3]-bb[1]; cx=(bb[0]+bb[2])/2
 joints={k:{'cell_px':[round(cx+prop[k][0]*w),round(bb[3]-prop[k][1]*h)],
   'grid_units':[round(prop[k][0]*w/h*1000,1),round(prop[k][1]*1000,1)],
   'method':'TEMPLATE-DERIVED from measured front-cell bbox + Cape proportions; NOT anatomy-measured'} for k in J}
 out={'character':name,'standard':'PIVOT-GRID-STANDARD-DEC22','source_sheet':f'verdict/{sheet}',
  'front_level_cell_px':list(cell.size),'measured_figure_bbox_in_cell':bb,'figure_w_h_px':[w,h],
  'directions':{'front':{'joints':joints,'bones':{f'{a}->{b}':seg(joints[a]['cell_px'],joints[b]['cell_px']) for a,b in BONES}}},
  'gaps':['piece pack not local: pivots template-derived, must re-measure from FLA pieces per direction',
          '7 directions + pitch rows owed','joint caps owed','Sable/Roxie default outfit 39 cells owed' if name in('sable','roxie') else 'caps/cycles owed']}
 json.dump(out,open(f'{A}/pivots/{name}-pivots.json','w'),indent=1)
# FK validation proof: front masked pieces, rotate arms/legs at extremes about pivots
def paste_rot(canvas,piece,joint,angle):
 p=front['pieces'][piece]; off=p['offset_fig']; piv=p['pivot_in_piece']
 im=Image.open(f'{A}/pieces-front-masked/{piece}.png').convert('RGBA')
 rot=im.rotate(angle,center=piv,expand=False,resample=Image.BICUBIC)
 canvas.alpha_composite(rot,(off[0],off[1]))
poses=[('rest',0,0,0,0),('arm_raise_120',120,-120,0,0),('elbow_bend',60,-60,-100,100),('leg_swing',0,0,0,0)]
sheet=Image.new('RGBA',(644*4,1416),(20,20,28,255))
for i,(label,al,ar,el,er) in enumerate(poses):
 c=Image.new('RGBA',(644,1416),(0,0,0,0))
 for piece in ['cape','thigh_L','thigh_R','shin_boot_L','shin_boot_R','pelvis','torso']:
  p=front['pieces'][piece]; c.alpha_composite(Image.open(f'{A}/pieces-front-masked/{piece}.png').convert('RGBA'),tuple(p['offset_fig']))
 paste_rot(c,'upper_arm_L','shoulder_L',al); paste_rot(c,'upper_arm_R','shoulder_R',ar)
 paste_rot(c,'forearm_hand_L','elbow_L',el); paste_rot(c,'forearm_hand_R','elbow_R',er)
 if label=='leg_swing':
  paste_rot(c,'thigh_L','hip_L',35); paste_rot(c,'shin_boot_L','knee_L',-50)
 head=front['pieces']['head']; c.alpha_composite(Image.open(f'{A}/pieces-front/head.png').convert('RGBA'),tuple(head['offset_fig']))
 d=ImageDraw.Draw(c)
 for k,(x,y) in J.items(): d.ellipse([x-7,y-7,x+7,y+7],outline=(255,220,0),width=3); d.text((x+9,y-6),k,fill=(255,220,0))
 d.text((20,20),label,fill=(255,255,255))
 sheet.alpha_composite(c,(644*i,0))
sheet.convert('RGB').save(f'{R}/proof/pivot-fk-validation.png')
print('cape joints front',J); print('caps',caps); print('cast done',list(cast))

# --- FK chain validation v2: children follow parents, no floating ---
import math as _m
def _place(canvas,piece,target,angle_deg,masked=True):
 p=front['pieces'][piece]; piv=p['pivot_in_piece']
 src=f'{A}/pieces-front-masked/{piece}.png' if masked and os.path.exists(f'{A}/pieces-front-masked/{piece}.png') else f'{A}/pieces-front/{piece}.png'
 im=Image.open(src).convert('RGBA'); th=_m.radians(angle_deg); c,s=_m.cos(th),_m.sin(th)
 # inverse map: in = R^-1 (out-target)+piv ; R=[[c,-s],[s,c]]
 a,b=c,s; d,e=-s,c
 cc=piv[0]-(a*target[0]+b*target[1]); ff=piv[1]-(d*target[0]+e*target[1])
 canvas.alpha_composite(im.transform(canvas.size,Image.AFFINE,(a,b,cc,d,e,ff),resample=Image.BICUBIC))
def _rot(pt,centre,angle_deg):
 th=_m.radians(angle_deg); c,s=_m.cos(th),_m.sin(th); dx,dy=pt[0]-centre[0],pt[1]-centre[1]
 return (centre[0]+c*dx-s*dy, centre[1]+s*dx+c*dy)
poses2=[('rest',0,0,0,0,0,0),('arm_raise',-120,120,0,0,0,0),('elbow_bend',-40,40,-110,110,0,0),('leg_swing_kick',0,0,0,0,-35,50)]
sheet2=Image.new('RGBA',(644*4,1416),(20,20,28,255))
for i,(label,al,ar,el,er,hl,kl) in enumerate(poses2):
 c=Image.new('RGBA',(644,1416),(0,0,0,0))
 p=front['pieces']['cape']; c.alpha_composite(Image.open(f'{A}/pieces-front/cape.png').convert('RGBA'),tuple(p['offset_fig']))
 for piece in ['pelvis','torso']:
  p=front['pieces'][piece]; c.alpha_composite(Image.open(f'{A}/pieces-front-masked/{piece}.png').convert('RGBA'),tuple(p['offset_fig']))
 # legs FK
 _place(c,'thigh_R',J['hip_R'],0); _place(c,'shin_boot_R',J['knee_R'],0)
 _place(c,'thigh_L',J['hip_L'],hl); _place(c,'shin_boot_L',_rot(J['knee_L'],J['hip_L'],hl),hl+kl)
 # arms FK: forearm target = rotated elbow, angle = shoulder+elbow
 _place(c,'upper_arm_L',J['shoulder_L'],al); _place(c,'forearm_hand_L',_rot(J['elbow_L'],J['shoulder_L'],al),al+el)
 _place(c,'upper_arm_R',J['shoulder_R'],ar); _place(c,'forearm_hand_R',_rot(J['elbow_R'],J['shoulder_R'],ar),ar+er)
 hp=f'{A}/expressions/nopupils/pieces-nopupils/front/head.png'
 him=Image.open(hp).convert('RGBA'); hoff=front['pieces']['head']['offset_fig']
 if him.size!=Image.open(f'{A}/pieces-front/head.png').size: him=him.resize(Image.open(f'{A}/pieces-front/head.png').size)
 c.alpha_composite(him,tuple(hoff))
 d=ImageDraw.Draw(c)
 for k,(x,y) in J.items(): d.ellipse([x-7,y-7,x+7,y+7],outline=(255,220,0),width=3)
 d.text((20,20),label+' (yellow=rest pivots)',fill=(255,255,255))
 sheet2.alpha_composite(c,(644*i,0))
sheet2.convert('RGB').save(f'{R}/proof/pivot-fk-validation.png')
print('fk v2 done')
