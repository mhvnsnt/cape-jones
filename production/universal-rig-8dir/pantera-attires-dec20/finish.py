from PIL import Image, ImageDraw
import os, glob, json, subprocess, hashlib
BASE=os.path.expanduser('~/workspace/cape-pantera-attires-dec20')
NAMES=['01-front','02-3q-front-right','03-side-right','04-3q-back-right','05-back','06-3q-back-left','07-side-left','08-3q-front-left']
# split generated turnaround sheets into 8 cells with clean alpha (navy key)
gen={'leo-man':'media-generation-create-a-clean-2d-cartoon-char-0-6d0799e3-19a0-4b58-b8bf-4f556abf55a5.webp',
'leopard-king':'media-generation-create-a-clean-2d-cartoon-char-0-454ef41a-3928-4662-9bae-b1be751710ca.webp'}
import numpy as np
from scipy import ndimage
for attire,fn in gen.items():
    im=Image.open(f'{BASE}/generated/{fn}').convert('RGB'); W,H=im.size
    os.makedirs(f'{BASE}/attires/{attire}',exist_ok=True)
    for i,name in enumerate(NAMES):
        cx,cy=i%4,i//4
        cell=im.crop((cx*W//4,cy*H//2,(cx+1)*W//4,(cy+1)*H//2))
        a=np.array(cell).astype(int)
        bg=(a[:,:,0]<45)&(a[:,:,1]<45)&(a[:,:,2]>35)&(a[:,:,2]<95)
        alpha=np.where(bg,0,255).astype(np.uint8)
        # keep largest component
        lab,n=ndimage.label(alpha>0)
        if n:
            sizes=ndimage.sum(alpha>0,lab,range(1,n+1)); alpha=np.where(lab==np.argmax(sizes)+1,255,0).astype(np.uint8)
        out=np.dstack([a.astype(np.uint8),alpha])
        img=Image.fromarray(out); bbox=img.getchannel('A').getbbox()
        img=img.crop(bbox)
        # canonical 1000x1500 height1400 baseline1460
        scale=1400/img.size[1]; img=img.resize((int(img.size[0]*scale),1400),Image.LANCZOS)
        canvas=Image.new('RGBA',(1000,1500),(0,0,0,0))
        canvas.alpha_composite(img,((1000-img.size[0])//2,60))
        canvas.save(f'{BASE}/attires/{attire}/{name}.png')
    print(attire,'split')
# classic into attires/classic-purple
os.makedirs(f'{BASE}/attires/classic-purple',exist_ok=True)
for f in glob.glob(BASE+'/fixed/classic-purple/*.png'):
    Image.open(f).save(f"{BASE}/attires/classic-purple/{os.path.basename(f)}")
TITLES={'leo-man':'SLOT 1 LEO MAN (Tripo)','leopard-king':'SLOT 2 LEOPARD KING (Tripo)',
'classic-purple':'SLOT 3 CLASSIC PURPLE fixed panther design','snow-leopard':'SLOT 4 SNOW LEOPARD blue',
'crimson-rage':'SLOT 5 CRIMSON RAGE','t7-p2-bronze':'SLOT 6 T7 P2 BRONZE'}
def sheet(attire):
    files=[f'{BASE}/attires/{attire}/{n}.png' for n in NAMES]
    if not all(os.path.exists(f) for f in files): print('missing',attire); return
    s=Image.new('RGB',(2000,1740),(24,24,44)); d=ImageDraw.Draw(s)
    d.text((10,8),TITLES[attire]+' - 8 angles',fill=(255,255,255))
    for i,f in enumerate(files):
        im=Image.open(f).convert('RGBA'); im.thumbnail((480,720))
        x,y=(i%4)*500,(i//4)*850+40
        s.paste(im,(x+10,y+24),im); d.text((x+10,y+4),NAMES[i],fill=(255,220,120))
    s.save(f'{BASE}/proof/{attire}-8dir-sheet.jpg',quality=90)
    print(attire,'sheet')
for a in TITLES: sheet(a)
# design zoom sheet
items=[('King_PantsLower_D purple tights: BLACK LEAPING PANTHER red claw scratches',BASE+'/glb-textures/50-King_PantsLower_D.png'),
('Decal library exact thigh decal red scratches',BASE+'/source-wh/customization__decal-library__pantera__pantera-logo-red-scratches.png'),
('King_PantsLogo_D: PANTERA / ANGER OF BEAST',BASE+'/glb-textures/38-Image-Image.png'),
('King_PantsUpper_D black trunks navy claw bars',BASE+'/glb-textures/44-King_PantsUpper_D.png'),
('Snow leopard blue tights decal baked',BASE+'/source-wh/customization__decal-library__pantera__tights-blue-snow-leopard.png'),
('P2 black tights bronze tribal',BASE+'/source-wh/roster__pantera__attires__p2__King_PantsLower_P2_D.png'),
('P2 bronze KING ANGER OF BEAST logo',BASE+'/source-wh/roster__pantera__attires__p2__King_PantsLogo_P2_D.png'),
('P2 trunks bronze claw bars chevrons',BASE+'/source-wh/roster__pantera__attires__p2__King_PantsUpper_P2_D.png')]
s=Image.new('RGB',(2000,1500),(24,24,44)); d=ImageDraw.Draw(s)
d.text((10,8),'PANTERA EXACT PANTS DESIGNS from GLB textures + Western Heart decal library / P2 diffuse pack',fill=(255,255,255))
for i,(label,p) in enumerate(items):
    im=Image.open(p).convert('RGBA'); im.thumbnail((470,640))
    x,y=(i%4)*500,(i//4)*740+40
    bg=Image.new('RGBA',(480,660),(240,240,240,255)); bg.alpha_composite(im,((480-im.size[0])//2,(660-im.size[1])//2))
    s.paste(bg.convert('RGB'),(x+10,y+36)); d.text((x+10,y+8),label[:58],fill=(255,220,120))
s.save(BASE+'/proof/design-zoom-sheet.jpg',quality=92)
# thigh zoom before/after
z=Image.new('RGB',(1600,760),(24,24,44)); d=ImageDraw.Draw(z)
for i,name in enumerate(['01-front','03-side-right','02-3q-front-right','05-back']):
    im=Image.open(f'{BASE}/attires/classic-purple/{name}.png').convert('RGBA').crop((280,600,720,1080)).resize((396,432))
    z.paste(im,(i*400+2,40),im); d.text((i*400+10,10),name+' FIXED exact panther',fill=(255,220,120))
    old=Image.open(os.path.expanduser(f'~/workspace/cape-cast-8dir-dec20/afrobeatz-pantera/pantera-2d/directions/{name}.png')).convert('RGBA').crop((280,600,720,1080)).resize((198,216))
    z.paste(old,(i*400+100,510),old); d.text((i*400+10,512),'BEFORE splotch',fill=(255,150,150))
z.save(BASE+'/proof/classic-thigh-zoom-before-after.jpg',quality=92)
# turntable classic hard cuts
frames=[]
for n in NAMES:
    im=Image.open(f'{BASE}/attires/classic-purple/{n}.png').convert('RGBA')
    bg=Image.new('RGBA',(1000,1500),(24,24,44,255)); bg.alpha_composite(im); frames.append(bg.convert('RGB'))
for i,f in enumerate(frames): f.save(f'/tmp/pantera-frame-{i}.png')
subprocess.run(['ffmpeg','-y','-framerate','2','-i','/tmp/pantera-frame-%d.png','-c:v','libx264','-pix_fmt','yuv420p','-r','24',BASE+'/proof/classic-fixed-turntable.mp4'],capture_output=True)
# gate
gate={}
for a in TITLES:
    gate[a]={}
    for n in NAMES:
        p=f'{BASE}/attires/{a}/{n}.png'
        if not os.path.exists(p): gate[a][n]='MISSING'; continue
        im=Image.open(p).convert('RGBA'); arr=np.array(im)
        border=max(arr[0,:,3].max(),arr[-1,:,3].max(),arr[:,0,3].max(),arr[:,-1,3].max())
        gate[a][n]={'size':im.size,'border_alpha_max':int(border),'sha256':hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]}
json.dump(gate,open(BASE+'/proof/gate.json','w'),indent=1)
print(json.dumps({a:[gate[a][n].get('border_alpha_max') if isinstance(gate[a][n],dict) else gate[a][n] for n in NAMES] for a in gate},indent=1))
