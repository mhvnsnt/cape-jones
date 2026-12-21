#!/usr/bin/env python3
"""Ep01 proof far-foot flip: mirror ONLY Cape Jones far (leg_L, furthest
from Pantera) foot around its ankle vertical axis in the rig piece.
Shin/hip/upper leg/pose/placement unchanged every frame."""
import os, sys, json, subprocess, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
LANE=os.path.expanduser('~/workspace/cape-ep1-footflip-dec20')
sys.path.insert(0, os.path.expanduser('~/workspace/cape-fight-v2-dec19/tekken2d/scripts'))
import build_fight_v2 as B
from jones_common import duet

# --- patch leg_L lower (shin+foot) piece: flip foot below ankle only ---
L=duet.limb_pieces('leg_L')
lower=L['lower'].copy()
S=duet.S
cut_y=int(round(552*S))          # ankle cut row in piece px
axis_x=94.5*S                    # shin centreline at ankle = flip axis
arr=np.array(lower)
shin_before=arr[:cut_y].copy()
foot=lower.crop((0,cut_y,lower.width,lower.height))
# expand canvas right so mirrored toe fits; origin/pivot unchanged
new_w=int(np.ceil(2*axis_x))+4
new_lower=Image.new('RGBA',(max(lower.width,new_w),lower.height),(0,0,0,0))
new_lower.alpha_composite(lower.crop((0,0,lower.width,cut_y)),(0,0))
mirrored=foot.transpose(Image.FLIP_LEFT_RIGHT)  # mirror within foot crop
# place so x -> 2*axis_x - x : mirrored crop left edge at 2*axis_x - width
new_lower.alpha_composite(mirrored,(round(2*axis_x-lower.width),cut_y))
L['lower']=new_lower
# gate data: shin identical, foot toe side flipped
na=np.array(new_lower)
shin_same=bool(np.array_equal(na[:cut_y,:lower.width],shin_before))
def toe_side(a):
    band=a[int(610*S):, :, 3]>40
    xs=np.nonzero(band.any(axis=0))[0]
    return int(xs.min()),int(xs.max())
gate={'cut_y_piece_px':cut_y,'axis_x_piece_px':axis_x,'shin_pixels_identical_above_cut':shin_same,
      'foot_band_x_before':toe_side(arr),'foot_band_x_after':toe_side(na),
      'hip_L':duet.HIP['L'],'joint_leg_L':L['joint']}
print(gate)
assert shin_same
# piece proof sheet
os.makedirs(f'{LANE}/proof',exist_ok=True)
sheet=Image.new('RGB',(700,700),(35,25,65))
for i,im in enumerate([lower,new_lower]):
    bg=Image.new('RGBA',(350,700),(35,25,65,255))
    crop=im.crop((0,430,im.width,im.height)); crop=crop.resize((crop.width*2,crop.height*2),Image.NEAREST)
    bg.alpha_composite(crop,(20,20)); sheet.paste(bg.convert('RGB'),(i*350,0))
d=ImageDraw.Draw(sheet); f=ImageFont.truetype(B.FONT,22)
d.text((20,660),'BEFORE far foot',font=f,fill=(255,255,255)); d.text((370,660),'AFTER flipped on axis',font=f,fill=(255,255,255))
sheet.save(f'{LANE}/proof/foot-flip-piece-before-after.jpg',quality=92)

B.JCACHE=os.path.join(LANE,'cache_jones_flip'); os.makedirs(B.JCACHE,exist_ok=True)
frames=os.path.join(LANE,'frames'); os.makedirs(frames,exist_ok=True)
font=ImageFont.truetype(B.FONT,26)
text="I don't even want to be here..."
for out_f,f in enumerate(range(48,240)):
    img,info=B.composite(f)
    d=ImageDraw.Draw(img)
    tw=d.textlength(text,font=font)
    d.text(((1280-tw)/2,648),text,font=font,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
    img.save(os.path.join(frames,f'f{out_f:04d}.jpg'),quality=92)
    if out_f%48==0: print(out_f,f,info['seg'],flush=True)
gate['frames']='fight-v2 f48-239, 192 frames, poses/placement unchanged, only leg_L foot mirrored'
json.dump(gate,open(f'{LANE}/proof/gate.json','w'),indent=1)
out=f'{LANE}/proof/ep01-arena-arrival-far-foot-flipped.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',os.path.join(frames,'f%04d.jpg'),
 '-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
# contact sheet + zoom before/after at proof t=1s (fight f72)
picks=[0,24,48,72,96,120,144,168]
sheet=Image.new('RGB',(4*320,2*200),(12,8,24)); d=ImageDraw.Draw(sheet); ff=ImageFont.truetype(B.FONT,15)
for j,pf in enumerate(picks):
    im=Image.open(os.path.join(frames,f'f{pf:04d}.jpg')).resize((320,180))
    x,y=(j%4)*320,(j//4)*200; sheet.paste(im,(x,y)); d.text((x+6,y+184),f'proof f{pf}',font=ff,fill=(235,225,255))
sheet.save(f'{LANE}/proof/contact-sheet.jpg',quality=92)
after=Image.open(os.path.join(frames,'f0024.jpg')).crop((250,180,650,620)).resize((800,880))
after.save(f'{LANE}/proof/jones-after-zoom.jpg',quality=92)
print('DONE',out,os.path.getsize(out))
