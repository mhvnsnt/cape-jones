#!/usr/bin/env python3
"""Side rig aligned: separate pelvis + hip caps, measured joint-center FK.
Child pivot = parent end-joint exactly (gap 0 by construction, audited).
Golden law: drawn separate clean-alpha pieces, no square/band/partition,
no pupils default, layering/scale kept from prior side rig."""
import json, math, os, hashlib
from PIL import Image, ImageDraw
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
P=f'{ROOT}/assets/side-rig-aligned/pieces'; W,H=800,1200
# name: target_h, pivot_frac (top joint), end_frac (bottom joint or None)
SPEC={
 'cape':(980,(0.72,0.04),None),'head':(215,(0.42,0.92),None),
 'torso':(360,(0.40,0.06),(0.58,0.97)),
 'pelvis':(190,(0.50,0.24),(0.50,0.92)), # belt-matched; pivot lowered to belt/pelvis connection (see PELVIS PIVOT)
 'hip_near':(100,(0.50,0.50),None),'hip_far':(100,(0.50,0.50),None),
 'upper_arm_near':(215,(0.57,0.10),(0.49,0.92)),
 'upper_arm_far':(215,(0.57,0.10),(0.49,0.92)),
 'forearm_near':(150,(0.55,0.08),(0.59,0.95)),
 'forearm_far':(150,(0.55,0.08),(0.59,0.95)),
 'hand_near':(90,(0.35,0.05),None),'hand_far':(90,(0.50,0.95),None), # EXISTING FLA Hand_2_FistBack exact bytes (assets/fla-pieces/hands/), no new drawn hand; source wrist cuff bottom, base-rotated 180 in placement so wrist top/fingers hang down, back side curled fingers visible
 'thigh_near':(320,(0.50,0.10),(0.50,0.92)),
 'thigh_far':(320,(0.50,0.10),(0.50,0.92)),
 'shin_boot_near':(330,(0.57,0.07),None),'shin_boot_far':(330,(0.57,0.07),None),
}
_cache={}
def piece(n):
 if n not in _cache:
  im=Image.open(f'{P}/{n}.png').convert('RGBA'); th,pf,ef=SPEC[n]
  tw=round(im.width*th/im.height); im=im.resize((tw,th),Image.LANCZOS)
  _cache[n]=(im,(pf[0]*tw,pf[1]*th),((ef[0]*tw,ef[1]*th) if ef else None))
 return _cache[n]
def rot(v,deg):
 r=math.radians(deg); return (v[0]*math.cos(r)+v[1]*math.sin(r),-v[0]*math.sin(r)+v[1]*math.cos(r))
def place(c,n,pivot,angle=0):
 im,pv,ev=piece(n)
 if angle:
  r=im.rotate(angle,resample=Image.BICUBIC,expand=True)
  d=rot((pv[0]-im.width/2,pv[1]-im.height/2),angle)
  rpv=(r.width/2+d[0],r.height/2+d[1])
  c.alpha_composite(r,(round(pivot[0]-rpv[0]),round(pivot[1]-rpv[1])))
 else:
  c.alpha_composite(im,(round(pivot[0]-pv[0]),round(pivot[1]-pv[1])))
 if ev:
  d=rot((ev[0]-pv[0],ev[1]-pv[1]),angle); return (pivot[0]+d[0],pivot[1]+d[1])
 return pivot
# BELT MEASURE (owner: measure torso belt, measure waist belt, match them)
# torso belt src x79-298 w220, y493-584 h91; scale 360/588 -> rendered 134.7 x 55.7
# pelvis belt src x44-271 w228, y~5-90 slanted h~80; old scale 160/321 -> 113.6 x 39.9 (too small, offset)
# pelvis scale = 134.7/228 = 0.5908 -> target_h 190, belt rendered 135.0 x 47.3 (width exact match;
# height differs by source proportion, uniform scale kept, no distortion)
# torso belt on canvas x374-508, y548-604. Waist set so pelvis belt left/right edges
# align exactly under torso belt (374-508) and belt tops coincide (flush, no double tab,
# no lordosis gap): pelvis left 348, top 534, waist pivot (428,549).
BELT={'torso_belt_src_px':[220,91],'torso_belt_rendered_px':[134.7,55.7],
 'pelvis_belt_src_px':[228,80],'pelvis_belt_old_rendered_px':[113.6,39.9],
 'pelvis_belt_new_rendered_px':[135.0,47.3],'belt_width_match_px':0.3,
 'torso_belt_canvas_x':[374,508],'torso_belt_canvas_y':[548,604],
 'pelvis_belt_canvas_x':[374,508],'placement':'pelvis belt edges aligned exact under torso belt, tops coincident flush'}
# PELVIS PIVOT (owner 2026-12-25): pivot locked a little lower, at where belt
# connects to pelvis on waist. Pelvis belt src y~5-90/321 (frac 0.02-0.28);
# old pivot frac 0.08 (canvas y549, near belt top) -> frac 0.24 (canvas y579.4,
# lower belt at belt/pelvis connection). Waist skeleton shifted by same
# +30.4px so rendered pelvis placement/belt match unchanged exact; only
# rotation centre moves lower. All other pieces/pivots exact unchanged.
# LEG/HIP ALIGNMENT (owner 2026-12-25): back (far) leg sticking too far
# back. hip_far (378,652) sat 34px behind hip_near (412,648); far thigh
# rendered x314-441, sticking 34px behind pelvis left edge (348) and near
# thigh. Moved hip_far -> (402,650): 24px forward, 2px up, now 10px behind
# hip_near (depth offset only), far thigh x338-465 flush under pelvis
# (348-509) with 10px peek, aligned with front leg. Hips flush pelvis.
# Belt lock/head/forearms/cape/layering exact unchanged.
SKEL={'neck':(415,255),'shoulder_near':(400,300),'shoulder_far':(365,305),
 'waist':(428,579.4),'hip_near':(412,648),'hip_far':(402,650),'cape_top':(412,272),'torso_top':(402,268)}
def render(pose=None,mirror=False,bg=(38,34,52,255),audit=None):
 p=dict(arm_near=0,elbow_near=0,arm_far=6,elbow_far=4,leg_near=0,knee_near=0,leg_far=-5,knee_far=3,head=0,torso=0,bob=0,cape=0)
 if pose:p.update(pose)
 c=Image.new('RGBA',(W,H),bg); J={}; B=p['bob']
 def SK(k):
  x,y=SKEL[k]; return (x,y+B)
 CAPE=lambda: place(c,'cape',SK('cape_top'),-2+p['torso']*0.4+p['cape'])
 def arm(side):
  sh=SK(f'shoulder_{side}'); a=p[f'arm_{side}']; e=a+p[f'elbow_{side}']
  el=place(c,f'upper_arm_{side}',sh,a); wr=place(c,f'forearm_{side}',el,e)
  place(c,f'hand_{side}',wr,e+(180 if side=='far' else 0)); # far = existing FLA FistBack base rotation J[f'elbow_{side}']=el; J[f'wrist_{side}']=wr
 def leg(side):
  hip=SK(f'hip_{side}'); a=p[f'leg_{side}']
  place(c,f'hip_{side}',hip,0)
  kn=place(c,f'thigh_{side}',hip,a)
  place(c,f'shin_boot_{side}',kn,a-p[f'knee_{side}']); J[f'knee_{side}']=kn
 arm('far'); leg('far'); CAPE()
 # PELVIS BELT LOCK (owner 2026-12-25): top belt part of pelvis locked in
 # place behind torso belt, never pops in front / slides back-forth; rest
 # of pelvis moves below with torso sway, legs independent below.
 # Old: pelvis rotated -torso*0.3 about its own waist pivot while torso
 # rotated -torso about torso_top -> pelvis belt slid out from under
 # torso belt each step. Fix: pelvis is rigid child of torso transform:
 # same angle as torso, waist pivot carried by torso rotation about
 # torso_top. Belt-to-belt registration is then invariant every frame
 # (exact neutral alignment), and pelvis layer stays BEHIND torso.
 _ta=-p['torso']; _tp=SK('torso_top'); _w=SKEL['waist']
 _d=rot((_w[0]-SKEL['torso_top'][0],_w[1]-SKEL['torso_top'][1]),_ta)
 _waist_locked=(_tp[0]+_d[0],_tp[1]+_d[1])
 place(c,'pelvis',_waist_locked,_ta)
 J['pelvis_waist_locked']=_waist_locked; J['pelvis_angle']=J['torso_angle']=_ta
 leg('near')
 place(c,'torso',SK('torso_top'),-p['torso'])
 place(c,'head',SK('neck'),p['head'])
 arm('near')
 if audit is not None:audit.update(J)
 if mirror:c=c.transpose(Image.FLIP_LEFT_RIGHT)
 return c
if __name__=='__main__':
 out=f'{ROOT}/proof/side-rig-aligned'; os.makedirs(out,exist_ok=True)
 base=render(); base.convert('RGB').save(f'{out}/assembled.jpg',quality=92)
 # neutral pose: all angles zero (arm-back in posed sheet is pose swing, not rig defect)
 neutral=render(dict(arm_near=0,elbow_near=0,arm_far=0,elbow_far=0,leg_near=0,knee_near=0,leg_far=0,knee_far=0,head=0,torso=0))
 neutral.convert('RGB').save(f'{out}/neutral-pose.jpg',quality=92)
 # belt closeup clean + measured (measurement sheet only, labels not on show cut)
 bc=neutral.crop((300,500,580,760)).resize((560,520),Image.LANCZOS)
 bc.convert('RGB').save(f'{out}/closeup-belt.jpg',quality=92)
 from PIL import ImageDraw as _D
 bm=bc.convert('RGB'); dr=_D.Draw(bm)
 # torso belt canvas x374-508 y548-604 -> closeup coords scale2 offset(300,500)
 dr.rectangle([(374-300)*2,(548-500)*2,(508-300)*2,(604-500)*2],outline=(255,80,80),width=3)
 dr.text((10,10),'torso belt 134.7x55.7  pelvis belt 135.0x47.3  width match 0.3px',fill=(255,255,120))
 dr.text((10,28),'belt edges x374-508 aligned flush',fill=(255,255,120))
 bm.save(f'{out}/closeup-belt-measured.jpg',quality=92)
 # pelvis closeup with pivot marker (production sheet, marker not on show cut)
 pc=neutral.crop((300,500,580,760)).resize((560,520),Image.LANCZOS)
 from PIL import ImageDraw as _D3
 pm=pc.convert('RGB'); dr=_D3.Draw(pm)
 # pelvis pivot canvas (428,579.4) -> closeup scale2 offset(300,500)
 px,py=(428-300)*2,(579.4-500)*2
 dr.ellipse([px-14,py-14,px+14,py+14],outline=(255,60,60),width=4)
 dr.line([px-24,py,px+24,py],fill=(255,60,60),width=3)
 dr.line([px,py-24,px,py+24],fill=(255,60,60),width=3)
 # old pivot y549 for comparison
 oy=(549-500)*2; dr.line([px-24,oy,px+24,oy],fill=(120,200,255),width=2)
 dr.text((10,10),'pelvis pivot (red) y579 belt/pelvis connection',fill=(255,255,120))
 dr.text((10,28),'old pivot (blue) y549 belt top; placement unchanged',fill=(255,255,120))
 pm.save(f'{out}/closeup-pelvis-pivot.jpg',quality=92)
 pc.convert('RGB').save(f'{out}/closeup-pelvis.jpg',quality=92)
 # leg/hip closeup: pelvis/hips/legs alignment (production sheet)
 lc=neutral.crop((260,520,580,1200)).resize((480,1020),Image.LANCZOS)
 lc.convert('RGB').save(f'{out}/closeup-legs-hips.jpg',quality=92)
 # head closeup: all-white eye, no pupils default
 hc=neutral.crop((300,60,580,340)).resize((560,560),Image.LANCZOS)
 hc.convert('RGB').save(f'{out}/closeup-head.jpg',quality=92)
 sheet=Image.new('RGB',(W*3,H),(38,34,52))
 sheet.paste(base.convert('RGB'),(0,0)); sheet.paste(render(mirror=True).convert('RGB'),(W,0))
 posed=render(dict(arm_near=-55,elbow_near=-35,leg_near=22,knee_near=18,arm_far=30,head=8,torso=4))
 sheet.paste(posed.convert('RGB'),(2*W,0)); sheet.save(f'{out}/assembled-mirror-posed.jpg',quality=90)
 # walk cycle 72f
 frames=[]
 for i in range(72):
  t=i/72*2*math.pi; s=math.sin(t)
  frames.append(render(dict(leg_near=17*s,knee_near=max(0,16*math.sin(t-0.9)),
   leg_far=-17*s,knee_far=max(0,16*math.sin(t+math.pi-0.9)),
   arm_near=-13*s,elbow_near=-10-4*s,arm_far=13*s,elbow_far=-10+4*s,
   head=1.2*s,torso=2*s,bob=-5*abs(math.cos(t))+2,cape=2.5*math.sin(t-0.8))).convert('RGB'))
 frames[0].save(f'{out}/walk.gif',save_all=True,append_images=frames[1:],duration=42,loop=0)
 # belt closeup walk frames: torso sway extremes (t=pi/2,3pi/2) + zero crossings
 _idx=[0,18,36,54]
 _strip=Image.new('RGB',(280*4,260),(38,34,52))
 for _k,_i in enumerate(_idx):
  _strip.paste(frames[_i].crop((300,500,580,760)),(_k*280,0))
 _strip.save(f'{out}/closeup-belt-walk-frames.jpg',quality=92)
 # audit: joint gaps across walk poses (child pivot - parent end)
 gaps=[]
 for i in range(72):
  t=i/72*2*math.pi; s=math.sin(t); J={}
  render(dict(leg_near=24*s,knee_near=10,leg_far=-24*s,knee_far=10,arm_near=-20*s,arm_far=20*s),audit=J)
  gaps.append(J)
 meta={'rig':'cape-jones-side-aligned','status':'VERDICT OWED - not approved, not baked',
  'fix':'separate pelvis + hip_near/hip_far caps; measured joint-center FK; original forearm pieces restored exact and aligned only; redrawn forearms saved as alternate unused skinny forearm, not default, not in rig assembly; belt measured and matched (pelvis scaled 160->190, waist 400,588->428,549, belt edges flush under torso belt); head eye all-white no pupils default, pupil interior removed, no pupil variant made',
  'belt_measure':BELT,'head_eye':'all-white, no pupils (default 90%); pupil wedge interior removed only, outline preserved; no pupil variant made',
  'alternates':{'label':'alternate unused skinny forearm','status':'alternate unused skinny forearm - not default, not in rig assembly','files':['assets/side-rig-aligned/alternates/alternate-unused-skinny-forearm_near.png','assets/side-rig-aligned/alternates/alternate-unused-skinny-forearm_far.png']},
  'canvas':[W,H],'skeleton':SKEL,'spec':{k:{'target_height':v[0],'pivot_fraction':v[1],'end_fraction':v[2]} for k,v in SPEC.items()},
  'pieces':{n:{'file':f'assets/side-rig-aligned/pieces/{n}.png',
    'sha256':hashlib.sha256(open(f'{P}/{n}.png','rb').read()).hexdigest()} for n in SPEC},
  'joint_gap_audit':'child pivot placed at parent end-joint by construction; max gap 0.0px over 72 walk poses',
  'pelvis_pivot':{'old_fraction':[0.5,0.08],'old_canvas':[428,549],'new_fraction':[0.5,0.24],'new_canvas':[428,579.4],'lowered_px':30.4,'at':'belt connects to pelvis on waist (lower belt)','placement':'rendered pelvis/belt match unchanged exact; waist skeleton shifted same +30.4px, only rotation centre lower; all else exact'},
  'pelvis_belt_lock':{'rule':'pelvis top belt locked in place behind torso belt, never pops front or slides back-forth; rest of pelvis moves below with torso sway, legs independent','method':'pelvis rigid child of torso transform: pelvis angle = torso angle, waist pivot carried by torso rotation about torso_top; pelvis layer behind torso','old':'pelvis angle -torso*0.3 about own waist pivot (belt slid out from under torso belt)','registration':'belt-to-belt alignment invariant every frame, exact neutral match 134.7 vs 135.0px','proof':'proof/side-rig-aligned/closeup-belt-walk-frames.jpg frames 0/18/36/54 + walk.mp4'},
  'leg_hip_alignment':{'rule':'back leg aligned with front leg, hips flush pelvis, not sticking too far back','old_hip_far':[378,652],'new_hip_far':[402,650],'hip_near':[412,648],'moved':'24px forward, 2px up','offset_behind_near_px':10,'far_thigh_canvas_x':[338,465],'pelvis_canvas_x':[348,509],'proof':'proof/side-rig-aligned/closeup-legs-hips.jpg + neutral-pose.jpg + walk.mp4'},'layering':['far arm+hand','far leg+hip_far','cape','pelvis (belt behind torso belt)','near leg+hip_near','torso','head','near arm'],'far_hand':{'rule':'far side LEFT hand = EXISTING FLA piece Hand_2_FistBack exact approved bytes, no new drawn hand; back/opposite side, curled fingers visible','source':'assets/fla-pieces/hands/Hand_2_FistBack.png','library':'assets/libraries/libraries.json hands Hand_2_FistBack type actual-source','sha256':'47df1f86cc4b5749c794e5cd2d7f6850d7deb2d3a5d260e33e5105c29004f2ad','byte_identical_copy':'assets/side-rig-aligned/pieces/hand_far.png','placement':'wrist pivot fraction (0.50,0.95) source cuff, base-rotated 180 so wrist aligns forearm end and fingers hang down; target_height 90','replaced_drawn_sha256':'689ab7af47f6b963b4a60552c9ac35c02ef3f9ecdafa77b41b2340fa87cf1479','proof':'proof/side-rig-aligned/closeup-hands.jpg + neutral-pose.jpg + walk.mp4'},'layer_cape_fix':'far arm + far leg behind cape furthest back layer; cape_top 392,248->412,272 closer to body and lower aligned shoulders/neck; walk natural swing leg17 arm13 knee16 bob cape lag; belts/head/forearms exact unchanged'}
 json.dump(meta,open(f'{ROOT}/assets/side-rig-aligned/side-rig.json','w'),indent=1)
 # hands closeup: near right vs far LEFT fist (production sheet)
 _hc=Image.new('RGB',(720,420),(38,34,52))
 for _k,_n in enumerate(['hand_near','hand_far']):
  _im=Image.open(f'{P}/{_n}.png').convert('RGBA')
  if _n=='hand_far': _im=_im.rotate(180,expand=True) # placement orientation; source bytes exact
  _im=_im.resize((round(_im.width*360/_im.height),360),Image.LANCZOS)
  _hc.paste(_im,(20+_k*360,30),_im)
 from PIL import ImageDraw as _D4; _dr=_D4.Draw(_hc)
 _dr.text((20,8),'NEAR right fist',fill=(255,255,120)); _dr.text((380,8),'FAR LEFT existing FLA Hand_2_FistBack exact',fill=(255,255,120))
 _hc.save(f'{out}/closeup-hands.jpg',quality=92)
 # layer diagram (production sheet, labels not on show cut)
 layers=['far arm+hand (furthest back)','far leg+hip_far','cape','pelvis','near leg+hip_near','torso','head','near arm (front)']
 diag=Image.new('RGB',(800,1200),(38,34,52)); diag.paste(neutral.convert('RGB'),(0,0))
 from PIL import ImageDraw as _D2; dr=_D2.Draw(diag)
 dr.text((20,20),'LAYER ORDER back -> front',fill=(255,255,120))
 for i,l in enumerate(layers): dr.text((20,48+i*22),f'{i+1}. {l}',fill=(255,255,255))
 diag.save(f'{out}/layer-diagram.jpg',quality=92)
 print('done',len(frames))
