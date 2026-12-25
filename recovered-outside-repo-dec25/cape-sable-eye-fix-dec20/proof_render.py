import importlib.util, os, json
import numpy as np
from PIL import Image, ImageDraw
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old=load('sable_old',os.path.expanduser('~/workspace/cape-dancers-golden-dec19/sable/rig.py'))
new=load('sable_new',os.path.expanduser('~/workspace/cape-sable-eye-fix-dec20/sable/rig.py'))
panels=[]
for label,mod in [('OLD blink',old),('NEW blink',new),('NEW open',new),('NEW wink',new)]:
    eye='closed' if 'blink' in label else ('open' if 'open' in label else 'wink')
    pose=mod.Pose(eye_L=eye,eye_R=eye)
    c=mod.render_character(pose)
    im=Image.fromarray(np.clip(c,0,255).astype(np.uint8))
    # face crop: find head approx centre top
    crop=im.crop((350,360,730,740)).resize((420,420))
    bg=Image.new('RGBA',(420,460),(24,16,40,255)); bg.alpha_composite(crop,(0,40))
    d=ImageDraw.Draw(bg); d.text((10,10),label,fill=(255,255,255,255))
    panels.append(bg)
sheet=Image.new('RGBA',(420*4,460),(0,0,0,255))
for i,p in enumerate(panels): sheet.alpha_composite(p,(420*i,0))
out=os.path.expanduser('~/workspace/cape-sable-eye-fix-dec20/proof/zoom-eyes-old-vs-new.jpg')
sheet.convert('RGB').save(out,quality=92); print(out)
