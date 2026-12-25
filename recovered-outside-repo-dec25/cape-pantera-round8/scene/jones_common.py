#!/usr/bin/env python3
"""Shared Jones 2D-rig loading + pose library for round8 scenes.
Jones = Duet clean-sliced approved rig pieces ONLY (no new pieces, no square
crops, no invisible window: full-canvas alpha pieces). Pantera = 3D only.
Dimension gate user Dec19 00:20."""
import os,sys,math,types
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.expanduser('~/workspace/cape-pantera-round8/scene')
sys.path.insert(0,ROOT)
sys.modules['color_key']=types.ModuleType('color_key')
import importlib.util
spec=importlib.util.spec_from_file_location('duet_rig',os.path.join(ROOT,'duet-rig/render_clean_rig_cut.py'))
duet=importlib.util.module_from_spec(spec);spec.loader.exec_module(duet)
duet.SL=os.path.join(ROOT,'duet-rig/sliced');duet._cache.clear();duet._limbs.clear()
def _fast_place(piece,pivot,dest,angle):
 bbox=piece.split()[3].getbbox()
 if bbox is None:return Image.new('RGBA',(duet.CW,duet.CH),(0,0,0,0))
 crop=piece.crop(bbox);piv=(pivot[0]-bbox[0],pivot[1]-bbox[1])
 if not angle:
  layer=Image.new('RGBA',(duet.CW,duet.CH),(0,0,0,0))
  layer.alpha_composite(crop,(round(dest[0]-piv[0]),round(dest[1]-piv[1])));return layer
 a=math.radians(angle);c,sn=math.cos(a),math.sin(a)
 corners=[(0,0),(crop.width,0),(0,crop.height),(crop.width,crop.height)]
 rot=[(c*(x-piv[0])+sn*(y-piv[1]),-sn*(x-piv[0])+c*(y-piv[1])) for x,y in corners]
 minx=min(r[0] for r in rot);miny=min(r[1] for r in rot)
 ow=int(math.ceil(max(r[0] for r in rot)-minx))+2;oh=int(math.ceil(max(r[1] for r in rot)-miny))+2
 piv_out=(-minx,-miny)
 off=(piv[0]-(c*piv_out[0]-sn*piv_out[1]),piv[1]-(sn*piv_out[0]+c*piv_out[1]))
 out=crop.convert('RGBa').transform((ow,oh),Image.AFFINE,(c,-sn,off[0],sn,c,off[1]),resample=Image.BICUBIC).convert('RGBA')
 layer=Image.new('RGBA',(duet.CW,duet.CH),(0,0,0,0))
 layer.alpha_composite(out,(round(dest[0]-piv_out[0]),round(dest[1]-piv_out[1])))
 return layer
duet.place=_fast_place
_cape_cache={}
_orig_cape_warp=duet.cape_warp
def _cape_warp_cached(cape,sweep,flare,lift):
 key=(round(sweep,2),round(flare,2),round(lift,2))
 if key not in _cape_cache:_cape_cache[key]=_orig_cape_warp(cape,*key)
 return _cape_cache[key]
duet.cape_warp=_cape_warp_cached

def jones_fig(pose,h=400):
 fig=duet.figure(pose)
 bbox=fig.split()[3].getbbox();fig=fig.crop(bbox)
 w=round(fig.width*h/fig.height)
 return duet.rim(fig.resize((w,h),Image.LANCZOS),(190,120,255),0.55,side=1)

def smooth01(t):
 t=min(max(t,0.0),1.0);return t*t*(3-2*t)
def track(keys,f):
 """keys [(frame,value)] smoothstep between, held outside (Duet track)."""
 if f<=keys[0][0]:return keys[0][1]
 for (f0,v0),(f1,v1) in zip(keys,keys[1:]):
  if f0<=f<=f1:return v0+(v1-v0)*smooth01((f-f0)/max(1,f1-f0))
 return keys[-1][1]
def mix_pose(a,b,t):
 t=smooth01(t);out=dict(a)
 for k,v in b.items():
  if isinstance(v,(int,float)) and isinstance(a.get(k),(int,float)):
   out[k]=a[k]+(v-a[k])*t
  elif t>0.5:out[k]=v
 return out

# --- pose library (angles: PIL CCW+; arm_R screen-right toward Pantera.
# Hanging arm = 0; raising right arm out/up = +; forearm total = upper+fore.
# Guard = elbows tucked to ribs, forearms UP, fists at chin (boxing), NOT
# akimbo (round7 guard upper_R58/fore_R-58 = elbow out, forearm hanging).
BASE=dict(cape_sweep=0.0,cape_flare=0.03,cape_lift=0.0,breath=0.0,root_x=0,
 upper_L=-6,fore_L=8,wrist_L=0,upper_R=6,fore_R=-8,wrist_R=0,
 thigh_L=2,shin_L=-2,thigh_R=-2,shin_R=2,head_x=10,head_y=0,nod=0,
 eyes='pupil',pupil_roll=0.15,mouth='halfsmile')
def pose(**kw):
 p=dict(BASE);p.update(kw);return p
GUARD=pose(upper_R=34,fore_R=86,upper_L=16,fore_L=104,  # fists up at chin, elbows in
 thigh_L=11,shin_L=-7,thigh_R=-13,shin_R=5,head_x=14,mouth='closed',cape_sweep=-0.03)
GUARD_B=pose(upper_R=26,fore_R=98,upper_L=22,fore_L=92,
 thigh_L=11,shin_L=-7,thigh_R=-13,shin_R=5,head_x=14,mouth='closed',cape_sweep=-0.03)
# Recoil: asymmetric fling, elbows BENT, torso/root thrown back, stagger legs.
# Never symmetric straight-arm T (round7 upper +-138 fore -+14).
RECOIL=pose(root_x=-30,upper_R=102,fore_R=34,upper_L=-58,fore_L=-64,
 thigh_L=17,shin_L=-13,thigh_R=-19,shin_R=9,head_x=-10,head_y=-4,nod=-4,
 mouth='O',cape_sweep=-0.20,cape_flare=0.10)
RECOIL_B=pose(root_x=-22,upper_R=76,fore_R=72,upper_L=-92,fore_L=-26,
 thigh_L=14,shin_L=-10,thigh_R=-16,shin_R=7,head_x=-6,nod=-3,
 mouth='O',cape_sweep=-0.16,cape_flare=0.08)
STARTLE=pose(root_x=-14,upper_R=64,fore_R=58,upper_L=-44,fore_L=-70,
 thigh_L=12,shin_L=-8,thigh_R=-14,shin_R=6,head_x=2,mouth='O',cape_sweep=-0.10)
POINT=pose(upper_R=86,fore_R=2,upper_L=-10,fore_L=26,thigh_L=9,shin_L=-5,
 thigh_R=-10,shin_R=4,head_x=16,mouth='A')
TALK=pose(upper_R=44,fore_R=38,upper_L=-4,fore_L=54,thigh_L=8,shin_L=-4,
 thigh_R=-9,shin_R=3,head_x=15,mouth='A')
PUNCH=pose(root_x=26,upper_R=90,fore_R=0,upper_L=-30,fore_L=64,
 thigh_L=18,shin_L=-10,thigh_R=-20,shin_R=8,head_x=18,mouth='A',cape_sweep=0.16,cape_flare=0.08)
COCKED=pose(root_x=10,upper_R=18,fore_R=104,upper_L=30,fore_L=78,
 thigh_L=14,shin_L=-8,thigh_R=-16,shin_R=6,head_x=16,mouth='closed',cape_sweep=0.08)
TIRED=pose(root_x=-6,upper_R=20,fore_R=34,upper_L=-16,fore_L=28,
 thigh_L=7,shin_L=-4,thigh_R=-8,shin_R=3,head_x=6,nod=9,mouth='closed',cape_sweep=-0.05)
HANDS_UP=pose(upper_R=134,fore_R=20,upper_L=-130,fore_L=-16,
 thigh_L=10,shin_L=-5,thigh_R=-11,shin_R=4,head_x=12,mouth='A',cape_flare=0.09)
THINK=pose(upper_R=22,fore_R=126,upper_L=-8,fore_L=48,thigh_L=8,shin_L=-4,
 thigh_R=-9,shin_R=3,head_x=13,nod=4,mouth='closed')
LEAN_IN=pose(root_x=16,upper_R=30,fore_R=70,upper_L=10,fore_L=88,
 thigh_L=12,shin_L=-6,thigh_R=-13,shin_R=5,head_x=20,mouth='halfsmile')

# --- anchored figure: constant scale, paste by BODY centre + feet line.
# Round7 pasted by bbox centre at bbox-height scale: body slid sideways and
# shrank when arms raised. Anchor = figure-canvas x550 (body centre), feet
# canvas y1338 (FIG_FEET). Returns (fig, anchor_x, feet_y) in fig px.
JONES_S=400.0/1090.0
def jones_fig_a(pose):
 fig=duet.figure(pose)
 bbox=fig.split()[3].getbbox()
 crop=fig.crop(bbox)
 w=max(1,round(crop.width*JONES_S));h=max(1,round(crop.height*JONES_S))
 out=duet.rim(crop.resize((w,h),Image.LANCZOS),(190,120,255),0.55,side=1)
 anchor_x=(550-bbox[0])*JONES_S
 feet_y=(1338-bbox[1])*JONES_S
 return out,anchor_x,feet_y
# revised poses after pose-sheet eye-check v1 (guard elbow-in, recoil bent/asymmetric)
GUARD=pose(upper_R=14,fore_R=108,upper_L=10,fore_L=112,
 thigh_L=11,shin_L=-7,thigh_R=-13,shin_R=5,head_x=14,mouth='closed',cape_sweep=-0.03)
RECOIL=pose(root_x=-30,upper_R=118,fore_R=52,upper_L=-40,fore_L=-22,
 thigh_L=24,shin_L=-18,thigh_R=-26,shin_R=12,head_x=-12,head_y=-4,nod=-4,
 mouth='O',cape_sweep=-0.20,cape_flare=0.10)
RECOIL_B=pose(root_x=-24,upper_R=94,fore_R=86,upper_L=-72,fore_L=-56,
 thigh_L=20,shin_L=-14,thigh_R=-22,shin_R=10,head_x=-8,nod=-3,
 mouth='O',cape_sweep=-0.17,cape_flare=0.08)
STARTLE=pose(root_x=-12,upper_R=72,fore_R=66,upper_L=-52,fore_L=-44,
 thigh_L=14,shin_L=-9,thigh_R=-16,shin_R=7,head_x=0,mouth='O',cape_sweep=-0.10)
PUNCH=pose(root_x=26,upper_R=90,fore_R=0,upper_L=12,fore_L=110,
 thigh_L=20,shin_L=-12,thigh_R=-22,shin_R=9,head_x=18,mouth='A',cape_sweep=0.16,cape_flare=0.08)
RUSH=pose(root_x=18,upper_R=30,fore_R=92,upper_L=-46,fore_L=42,
 thigh_L=28,shin_L=-30,thigh_R=-24,shin_R=14,head_x=17,mouth='closed',cape_sweep=0.18,cape_flare=0.09)
TALK=pose(upper_R=36,fore_R=54,upper_L=-2,fore_L=62,thigh_L=8,shin_L=-4,
 thigh_R=-9,shin_R=3,head_x=15,mouth='A')
THINK=pose(upper_R=10,fore_R=120,upper_L=-6,fore_L=52,thigh_L=8,shin_L=-4,
 thigh_R=-9,shin_R=3,head_x=13,nod=4,mouth='closed')
GUARD_C=pose(upper_R=6,fore_R=145,upper_L=10,fore_L=112,
 thigh_L=11,shin_L=-7,thigh_R=-13,shin_R=5,head_x=14,mouth='closed',cape_sweep=-0.03)
GUARD_D=pose(upper_R=10,fore_R=132,upper_L=14,fore_L=104,
 thigh_L=11,shin_L=-7,thigh_R=-13,shin_R=5,head_x=14,mouth='closed',cape_sweep=-0.03)
THINK_C=pose(upper_R=4,fore_R=152,upper_L=-6,fore_L=52,thigh_L=8,shin_L=-4,
 thigh_R=-9,shin_R=3,head_x=13,nod=4,mouth='closed')
STARTLE_C=pose(root_x=-12,upper_R=58,fore_R=88,upper_L=-30,fore_L=-94,
 thigh_L=14,shin_L=-9,thigh_R=-16,shin_R=7,head_x=0,mouth='O',cape_sweep=-0.10)
GUARD=GUARD_C;STARTLE=STARTLE_C;LOOK=THINK_C
