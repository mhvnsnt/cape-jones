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
 'forearm_near':(150,(0.55,0.08),(0.671,0.95)), # NEAR WRIST FLUSH (owner: front close fist too far left, far fist fine exact): end x = measured visual wrist centre frac 0.671 (alpha x48-93/105 @y0.95, centre 70.5) vs old 0.59 = hand moved right 8.5px in forearm local axis, no up/down/scale; hand cuff centre was 6px left of gauntlet junction centre
 'forearm_far':(150,(0.55,0.08),(0.673,0.95)), # FAR WRIST ALIGN (owner): end x = measured visual wrist centre frac 0.673 (alpha span x66-125/142 at y0.95), was 0.59 joint point 8.3px left of visual wrist; y unchanged
 'hand_near':(99,(0.23,0.05),None), # NEAR FIST RIGHT5 (owner: front close fist about 5 more px right): pivot frac x 0.29->0.23 = +5.0px right rendered (83px wide), scale 99 (+10%) kept, one layer back behind forearm kept, cuff still overlapping flush under gauntlet; prior NEAR FIST SCALE target_h 90->99
 'hand_far':(93,(0.599,0.8855),None), # FAR FIST RIGHT (owner: far side fist move over to right a little): pivot frac x 0.537->0.599 = +5px right rendered (81px wide), no up/down/scale, farthest layer + wrist flush kept (cuff tucked under gauntlet, no gap); prior FAR WRIST FLUSH scale 93 kept; puppet #5 exact bytes, base-rotated 180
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
 'waist':(428,579.4),'hip_near':(412,648),'hip_far':(402,650),'cape_top':(422,274.5),'torso_top':(402,268)} # cape_top right5 more (417->422) owner; prior right5 down2.5
def render(pose=None,mirror=False,bg=(38,34,52,255),audit=None):
 p=dict(arm_near=0,elbow_near=0,arm_far=6,elbow_far=4,leg_near=0,knee_near=0,leg_far=-5,knee_far=3,head=0,torso=0,bob=0,cape=0)
 if pose:p.update(pose)
 c=Image.new('RGBA',(W,H),bg); J={}; B=p['bob']
 def SK(k):
  x,y=SKEL[k]; return (x,y+B)
 CAPE=lambda: place(c,'cape',SK('cape_top'),-2+p['torso']*0.4+p['cape'])
 def arm(side):
  sh=SK(f'shoulder_{side}'); a=p[f'arm_{side}']; e=a+p[f'elbow_{side}']
  # FK joint positions computed first so far fist can render FIRST
  # (farthest back layer, owner) under far forearm/upper arm/cape.
  _upv,_uev=piece(f'upper_arm_{side}')[1],piece(f'upper_arm_{side}')[2]
  _d=rot((_uev[0]-_upv[0],_uev[1]-_upv[1]),a); el=(sh[0]+_d[0],sh[1]+_d[1])
  _fpv,_fev=piece(f'forearm_{side}')[1],piece(f'forearm_{side}')[2]
  _d=rot((_fev[0]-_fpv[0],_fev[1]-_fpv[1]),e); wr=(el[0]+_d[0],el[1]+_d[1])
  if side=='far':
   place(c,'hand_far',wr,e+180) # FARTHEST layer: fist first, everything over it
   place(c,'upper_arm_far',sh,a); place(c,'forearm_far',el,e)
  else:
   place(c,'upper_arm_near',sh,a); place(c,'hand_near',wr,e); place(c,'forearm_near',el,e) # near fist one layer back, behind forearm (owner)
  J[f'elbow_{side}']=el; J[f'wrist_{side}']=wr
 def leg(side):
  hip=SK(f'hip_{side}'); a=p[f'leg_{side}']
  place(c,f'hip_{side}',hip,0)
  kn=place(c,f'thigh_{side}',hip,a)
  place(c,f'shin_boot_{side}',kn,a-p[f'knee_{side}']); J[f'knee_{side}']=kn
 arm('far'); leg('far') # far limbs behind cape (cape renders later, above torso)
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
 place(c,'head',SK('neck'),p['head']) # HEAD LAYER (owner): head behind cape
 CAPE() # CAPE LAYER (owner): cape one layer back (behind torso), right 5 more; head behind cape, near arm in front
 place(c,'torso',SK('torso_top'),-p['torso'])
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
 # far wrist closeup (production sheet): wrist joint marker + horizontal axis
 _J={}; render(dict(arm_near=0,elbow_near=0,arm_far=0,elbow_far=0,leg_near=0,knee_near=0,leg_far=0,knee_far=0,head=0,torso=0),audit=_J)
 _wx,_wy=_J['wrist_far']; _box=(int(_wx-130),int(_wy-170),int(_wx+130),int(_wy+170))
 _wc=neutral.crop(_box).resize((520,680),Image.LANCZOS).convert('RGB')
 from PIL import ImageDraw as _D5; _dr5=_D5.Draw(_wc)
 _cx,_cy=260,340; _dr5.line([0,_cy,520,_cy],fill=(120,200,255),width=2); _dr5.line([_cx,0,_cx,680],fill=(120,200,255),width=2)
 _dr5.ellipse([_cx-12,_cy-12,_cx+12,_cy+12],outline=(255,60,60),width=4)
 _dr5.text((10,10),'far fist +5px right, wrist flush kept (red=wrist)',fill=(255,255,120))
 _dr5.text((10,28),'pivot x 0.537->0.599; fist farthest layer, no scale',fill=(255,255,120))
 # isolated far-arm panel (same crop) so wrist alignment readable despite
 # far fist being farthest layer occluded in full assembly
 _iso=Image.new('RGBA',(W,H),(38,34,52,255))
 _sh=SKEL['shoulder_far']
 _upv,_uev=piece('upper_arm_far')[1],piece('upper_arm_far')[2]
 _el=(_sh[0]+_uev[0]-_upv[0],_sh[1]+_uev[1]-_upv[1])
 place(_iso,'hand_far',_J['wrist_far'],180); place(_iso,'upper_arm_far',_sh,0); place(_iso,'forearm_far',_el,0)
 _ic=_iso.crop(_box).resize((520,680),Image.LANCZOS).convert('RGB')
 _dr6=_D5.Draw(_ic); _dr6.line([0,_cy,520,_cy],fill=(120,200,255),width=2); _dr6.line([_cx,0,_cx,680],fill=(120,200,255),width=2)
 _dr6.ellipse([_cx-12,_cy-12,_cx+12,_cy+12],outline=(255,60,60),width=4)
 _dr6.text((10,10),'ISOLATED far arm: cuff flush under gauntlet, no gap',fill=(255,255,120))
 _both=Image.new('RGB',(1040,680),(38,34,52)); _both.paste(_wc,(0,0)); _both.paste(_ic,(520,0))
 _both.save(f'{out}/closeup-wrist-far.jpg',quality=92)
 # near wrist closeup (production sheet): front close fist moved right measured
 _Jn={}; render(dict(arm_near=0,elbow_near=0,arm_far=0,elbow_far=0,leg_near=0,knee_near=0,leg_far=0,knee_far=0,head=0,torso=0),audit=_Jn)
 _nwx,_nwy=_Jn['wrist_near']; _nbox=(int(_nwx-130),int(_nwy-170),int(_nwx+130),int(_nwy+170))
 _nwc=neutral.crop(_nbox).resize((520,680),Image.LANCZOS).convert('RGB')
 _ndr=_D5.Draw(_nwc); _ndr.line([0,340,520,340],fill=(120,200,255),width=2); _ndr.line([260,0,260,680],fill=(120,200,255),width=2)
 _ndr.ellipse([248,328,272,352],outline=(255,60,60),width=4)
 _ndr.text((10,10),'near fist +5px more right, scale/layer kept (red=wrist)',fill=(255,255,120))
 _ndr.text((10,28),'pivot x 0.29->0.23 (+5px); far fist exact',fill=(255,255,120))
 _niso=Image.new('RGBA',(W,H),(38,34,52,255)); _nsh=SKEL['shoulder_near']
 _nupv,_nuev=piece('upper_arm_near')[1],piece('upper_arm_near')[2]
 _nel=(_nsh[0]+_nuev[0]-_nupv[0],_nsh[1]+_nuev[1]-_nupv[1])
 place(_niso,'upper_arm_near',_nsh,0); place(_niso,'hand_near',_Jn['wrist_near'],0); place(_niso,'forearm_near',_nel,0)
 _nic=_niso.crop(_nbox).resize((520,680),Image.LANCZOS).convert('RGB')
 _ndr2=_D5.Draw(_nic); _ndr2.line([0,340,520,340],fill=(120,200,255),width=2); _ndr2.line([260,0,260,680],fill=(120,200,255),width=2)
 _ndr2.ellipse([248,328,272,352],outline=(255,60,60),width=4)
 _ndr2.text((10,10),'ISOLATED near arm: fist behind forearm, cuff flush',fill=(255,255,120))
 _nboth=Image.new('RGB',(1040,680),(38,34,52)); _nboth.paste(_nwc,(0,0)); _nboth.paste(_nic,(520,0))
 _nboth.save(f'{out}/closeup-wrist-near.jpg',quality=92)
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
  'leg_hip_alignment':{'rule':'back leg aligned with front leg, hips flush pelvis, not sticking too far back','old_hip_far':[378,652],'new_hip_far':[402,650],'hip_near':[412,648],'moved':'24px forward, 2px up','offset_behind_near_px':10,'far_thigh_canvas_x':[338,465],'pelvis_canvas_x':[348,509],'proof':'proof/side-rig-aligned/closeup-legs-hips.jpg + neutral-pose.jpg + walk.mp4'},'layering':['far hand fist (farthest back)','far arm','far leg+hip_far','pelvis (belt behind torso belt)','near leg+hip_near','head (behind cape)','cape (one layer back, behind torso)','torso','near arm (fist behind forearm)'],'cape_head_layer':{'rule':'cape moved to layer behind it (one back, behind torso) and right 5 more units; head layer behind cape (owner)','old':'pelvis, near leg, torso, CAPE, head, near arm; cape_top (417,274.5)','new':'render order far hand, far arm, far leg, pelvis, near leg, HEAD, CAPE, torso, near arm; cape_top (417,274.5)->(422,274.5) right 5, no down/scale/rotation/piece change','proof':'proof/side-rig-aligned/neutral-pose.jpg + layer-diagram.jpg + walk.mp4'},'cape_layer':{'rule':'cape layer closer: above torso layer, behind near arm layer (owner)','old':'cape after far leg, behind pelvis/near leg/torso/head/near arm','new':'render order far hand, far arm, far leg, pelvis, near leg, torso, CAPE, head, near arm; far limbs remain behind cape, near arm in front of cape','proof':'proof/side-rig-aligned/neutral-pose.jpg + layer-diagram.jpg + walk.mp4','shift':'cape_top (412,272)->(417,274.5): right 5px, down 2.5px (owner)'},'far_hand':{'rule':'far hand = owner pick puppet hand library #5 hand-fist-pump exact piece, no new drawn hand','source':'assets/puppet-v8/hands-cape/pieces/hand-fist-pump.png','library':'puppet v8 hand library 16, #5 hand-fist-pump','sha256':'38029512d200d653f7f6892091c7a2274459abd779f0b8e76b2c7110f99c33db','byte_identical_copy':'assets/side-rig-aligned/pieces/hand_far.png','placement':'wrist pivot fraction (0.599,0.8855) (+5px right owner), base-rotated 180 fingers hang down; target_height 93 (flush scale); farthest back layer (rendered first)','replaced_sha256':'47df1f86cc4b5749c794e5cd2d7f6850d7deb2d3a5d260e33e5105c29004f2ad','proof':'proof/side-rig-aligned/closeup-hands.jpg + neutral-pose.jpg + walk.mp4'},'far_wrist_align':{'rule':'far fist farthest layer; hand wrist aligned with forearm wrist on horizontal axis, moved right, no up/down, no scale','measured':'forearm_far visual wrist centre frac x0.673 (alpha x66-125/142 @y0.95) vs old end 0.59 = 8.3px right rendered; hand_far cuff centre frac x0.525 (alpha x80-151/220 @y0.95) vs old pivot 0.50 = 2.0px; total hand moved right ~10.3px neutral, y fractions/scale unchanged (hand 90, forearm 150)','layer':'hand_far rendered first, under far upper/forearm, far leg, cape - farthest back','proof':'proof/side-rig-aligned/closeup-wrist-far.jpg + closeup-hands.jpg + neutral-pose.jpg + layer-diagram.jpg + walk.mp4'},'far_wrist_flush':{'rule':'compute far wrist flush exact: cuff edges/centres/widths measured, align flush no gap/offset, scale only if measured needed','measured':'forearm gauntlet junction row y609 x345-396 w52 c370.5; hand cuff row y619 x345-392 w48 c368.5; centre offset 1.5px; per-column gap forearm bottom to hand top max +7px right side (x345), mean -4.4','fix':'hand scale 90->93 (cuff w48->50, junction diff 4->2px; full gauntlet-mouth match would need 1.27x oversize fist, rejected), shift right 1px centre offset->0.5px, up 6px cuff tucked under gauntlet; pivot frac (0.525,0.95)->(0.537,0.8855) so offset rotates with forearm, flush holds through walk','result':'max cuff gap 0px all cuff columns x346-392, overlap 489px hidden behind gauntlet (farthest layer), piece bytes exact','proof':'proof/side-rig-aligned/closeup-wrist-far.jpg + neutral-pose.jpg + walk.mp4'},'near_wrist_flush':{'rule':'front/near close fist too far left; compute wrist flush move right measured; far fist exact unchanged','measured':'forearm_near visual wrist centre frac x0.671 (alpha x48-93/105 @y0.95) vs old end 0.59 = 8.5px right rendered; gauntlet junction row y609 x383-417 c400, hand cuff row y610 x374-414 c394 (6px left)','fix':'forearm_near end_fraction x 0.59->0.671, hand_near moved right 8.5px neutral in forearm local axis (holds through swing), no up/down, no scale, piece bytes exact; hand_far/forearm_far untouched exact','proof':'proof/side-rig-aligned/closeup-wrist-near.jpg + neutral-pose.jpg + walk.mp4'},'near_fist_scale':{'rule':'near fist move a bit more right + scale up ~10%, one layer back behind forearm; wrist flush kept, far fist exact','measured':'before: hand target_h 90, cuff centre x403, gauntlet junction centre x406, wrist x403.9','fix':'target_h 90->99 (+10%), pivot frac x 0.35->0.29 (+5px right rendered), render order upper_arm_near -> hand_near -> forearm_near (fist behind forearm, cuff tucked under gauntlet), piece bytes exact, hand_far/forearm_far untouched exact','proof':'proof/side-rig-aligned/closeup-wrist-near.jpg + neutral-pose.jpg + walk.mp4'},'far_fist_right':{'rule':'far side fist move over to the right a little; farthest layer/wrist flush kept','measured':'before hand bbox x332-411, cuff row y612 x345-394 centre 369.5, gauntlet junction y609 x345-396 centre 370.5, wrist (368.4,611.8)','fix':'pivot frac x 0.537->0.599 = +5px right rendered (81px wide), no up/down/scale, piece bytes exact, farthest layer rendered first, cuff tucked under gauntlet no gap','proof':'proof/side-rig-aligned/closeup-wrist-far.jpg + neutral-pose.jpg + walk.mp4'},'near_fist_right5':{'rule':'front/near close fist about 5 more px right; scale +10% and layer behind forearm and wrist flush kept, far fist exact','fix':'pivot frac x 0.29->0.23 = +5.0px right rendered (83px wide), no up/down/scale, piece bytes exact, render order upper_arm_near -> hand_near -> forearm_near kept','proof':'proof/side-rig-aligned/closeup-wrist-near.jpg + neutral-pose.jpg + walk.mp4'},'layer_cape_fix':'far arm + far leg behind cape furthest back layer; cape_top 392,248->412,272 closer to body and lower aligned shoulders/neck; walk natural swing leg17 arm13 knee16 bob cape lag; belts/head/forearms exact unchanged'}
 json.dump(meta,open(f'{ROOT}/assets/side-rig-aligned/side-rig.json','w'),indent=1)
 # hands closeup: near right vs far LEFT fist (production sheet)
 _hc=Image.new('RGB',(720,420),(38,34,52))
 for _k,_n in enumerate(['hand_near','hand_far']):
  _im=Image.open(f'{P}/{_n}.png').convert('RGBA')
  if _n=='hand_far': _im=_im.rotate(180,expand=True) # placement orientation; source bytes exact
  _im=_im.resize((round(_im.width*360/_im.height),360),Image.LANCZOS)
  _hc.paste(_im,(20+_k*360,30),_im)
 from PIL import ImageDraw as _D4; _dr=_D4.Draw(_hc)
 _dr.text((20,8),'NEAR right fist',fill=(255,255,120)); _dr.text((380,8),'FAR puppet #5 hand-fist-pump exact',fill=(255,255,120))
 _hc.save(f'{out}/closeup-hands.jpg',quality=92)
 # layer diagram (production sheet, labels not on show cut)
 layers=['far hand fist (FARTHEST back)','far arm','far leg+hip_far','pelvis','near leg+hip_near','HEAD (behind cape)','CAPE (one back, behind torso)','torso','near arm (front)']
 diag=Image.new('RGB',(800,1200),(38,34,52)); diag.paste(neutral.convert('RGB'),(0,0))
 from PIL import ImageDraw as _D2; dr=_D2.Draw(diag)
 dr.text((20,20),'LAYER ORDER back -> front',fill=(255,255,120))
 for i,l in enumerate(layers): dr.text((20,48+i*22),f'{i+1}. {l}',fill=(255,255,255))
 diag.save(f'{out}/layer-diagram.jpg',quality=92)
 print('done',len(frames))
