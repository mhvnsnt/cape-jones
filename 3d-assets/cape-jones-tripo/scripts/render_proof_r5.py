"""Round5 proof render (software painter, existing GLB material/textures).
Segments: viseme sequence face, talk morphs face, smile/cheek, runtime foot IK
off/on over uneven terrain, cape-push back view. Labels burned in; contact
sheet with viseme grid + cape/IK before-after stills."""
import sys, os, json, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skin import Model
from runtime_foot_ik import evaluate, ground_h, clip_frames, solve_frame
from PIL import Image, ImageDraw, ImageFont

OUT='/home/hatch/workspace/cape-pantera-round5/cape-tripo'
m=Model(OUT+'/cape-jones-tripo-rigged-round5.glb')
os.makedirs(OUT+'/proof/frames',exist_ok=True)
try: FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',19)
except: FONT=ImageFont.load_default()
def label(img,text):
    d=ImageDraw.Draw(img); d.rectangle([0,img.height-30,img.width,img.height],fill=(10,10,14))
    d.text((8,img.height-25),text,fill=(255,255,255),font=FONT); return img
def face_frame(clip,t):
    world,mw=m.pose_at(clip,t); JM=m.joint_matrices(world)
    cav,_=m.skin_mesh(3,JM); mouth=cav.mean(0)
    fwd=mouth-m.rig.pos(world,'Head'); fwd[1]=0; fwd/=np.linalg.norm(fwd)
    side=np.cross([0,1,0],fwd); side/=np.linalg.norm(side)
    cam=mouth+fwd*0.52+side*0.10+np.array([0,0.045,0])
    return m.render_frame(world,mw,tuple(cam),tuple(mouth+np.array([0,0.01,0])),
        size=(560,560),lens_mm=52,
        cull_box=(tuple(mouth+[-0.4,-0.35,-0.4]),tuple(mouth+[0.4,0.45,0.4])))
def full_frame(world,cam=(1.45,1.2,-3.1),tgt=(0,0.85,0),ground=0.0):
    return m.render_frame(world,{},cam,tgt,size=(560,640),lens_mm=42,ground_y=ground)

frames=[]; segments=[]
def add_segment(name, imgs):
    start=len(frames); frames.extend(imgs)
    segments.append({'label':name,'start':start,'end':len(frames)-1}); print(name,len(imgs),flush=True)

# 1 viseme sequence (15fps)
add_segment('viseme_sequence_r5 A E I O U MBP FV S morphs+jaw',
  [label(face_frame('viseme_sequence_r5',fi/30),
         f"viseme_sequence_r5  {'A E I O U MBP FV S smile'.split()[min(int(fi/30/0.45),8)]}")
   for fi in range(0,120,2)])
# 2 talk morphs
add_segment('talk_morphs_r5 syllable morph stream',
  [label(face_frame('talk_morphs_r5',fi/30),'talk_morphs_r5 lip/cheek morphs')
   for fi in range(0,90,2)])
# 3 smile cheek
add_segment('smile_cheek_r5',
  [label(face_frame('smile_cheek_r5',fi/30),'smile_cheek_r5') for fi in range(0,36,2)])
# 4 runtime IK off/on, walk x2 on uneven terrain
res,solved,stance=evaluate(m.rig,'walk_clean_r4')
raw=clip_frames(m.rig,'walk_clean_r4')
for tag,src in [('runtime IK OFF (baked clip on uneven ground)',raw),
                ('runtime IK ON (solver per frame)',solved)]:
    imgs=[]
    for rep in range(2):
        for fi in range(0,len(src),2):
            world=m.rig.pose_local(src[fi])
            imgs.append(label(full_frame(world,ground=ground_h),tag))
    add_segment(tag,imgs)
# 5 cape push back view walk
imgs=[]
for fi in range(0,33,2):
    world,mw=m.pose_at('walk_clean_r5_capepush',fi/30)
    imgs.append(label(full_frame(world,cam=(1.7,1.35,2.9),tgt=(0,0.9,0.1)),
                      'walk_clean_r5_capepush (back, cape double-sided)'))
add_segment('capepush back view',imgs)

for i,img in enumerate(frames):
    # pad to common 560x640
    canvas=Image.new('RGB',(560,640),(24,27,34)); canvas.paste(img,(0,(640-img.height)//2))
    canvas.save(f'{OUT}/proof/frames/f_{i:04d}.png')
json.dump(segments,open(OUT+'/proof/segments.json','w'),indent=1)
subprocess.run(['ffmpeg','-y','-framerate','15','-i',OUT+'/proof/frames/f_%04d.png',
  '-c:v','libx264','-pix_fmt','yuv420p','-crf','20',OUT+'/proof/cape-jones-round5-proof.mp4'],
  check=True,capture_output=True)
print('video frames',len(frames))

# contact sheet: viseme grid + cape/IK before-after
cells=[]
for clip,t,lab in [('idle_r4',1.45,'neutral'),('viseme_A_r5',0.45,'A'),('viseme_E_r5',0.45,'E'),
                   ('viseme_I_r5',0.45,'I'),('viseme_O_r5',0.45,'O'),('viseme_U_r5',0.45,'U'),
                   ('viseme_MBP_r5',0.45,'MBP'),('viseme_FV_r5',0.45,'FV'),('viseme_S_r5',0.45,'S'),
                   ('smile_cheek_r5',0.6,'smile+cheek')]:
    cells.append(label(face_frame(clip,t).resize((360,360)),lab))
for clip,lab in [('idle_r4','cape idle_r4 (before)'),('idle_r5_capepush','cape idle_r5_capepush')]:
    world,mw=m.pose_at(clip,1.0)
    cells.append(label(full_frame(world,cam=(1.7,1.35,2.9),tgt=(0,0.9,0.1)).resize((315,360)),lab))
for tag,src in [('IK OFF uneven',raw),('IK ON uneven',solved)]:
    world=m.rig.pose_local(src[8])
    cells.append(label(full_frame(world,ground=ground_h).resize((315,360)),tag))
sheet=Image.new('RGB',(360*5,360*3),(18,18,22))
for i,c in enumerate(cells[:10]): sheet.paste(c,((i%5)*360,(i//5)*360))
for i,c in enumerate(cells[10:]): sheet.paste(c,(i*360+22,720))
sheet.save(OUT+'/proof/contact_sheet.png')
print('contact sheet saved')
