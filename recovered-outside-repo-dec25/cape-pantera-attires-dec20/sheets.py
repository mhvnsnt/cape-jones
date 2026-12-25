from PIL import Image, ImageDraw
import os, json, hashlib
import numpy as np
BASE=os.path.expanduser('~/workspace/cape-pantera-attires-dec20')
NAMES=['01-front','02-3q-front-right','03-side-right','04-3q-back-right','05-back','06-3q-back-left','07-side-left','08-3q-front-left']
TITLES={'leo-man':'SLOT 1 LEO MAN (Tripo)','leopard-king':'SLOT 2 LEOPARD KING (Tripo)',
'classic-purple':'SLOT 3 CLASSIC PURPLE fixed panther design','snow-leopard':'SLOT 4 SNOW LEOPARD blue',
'crimson-rage':'SLOT 5 CRIMSON RAGE','t7-p2-bronze':'SLOT 6 T7 P2 BRONZE'}
gate={}
for attire,title in TITLES.items():
    s=Image.new('RGB',(2000,1740),(24,24,44)); d=ImageDraw.Draw(s)
    d.text((10,8),title+' - 8 angles',fill=(255,255,255)); gate[attire]={}
    for i,n in enumerate(NAMES):
        f=f'{BASE}/attires/{attire}/{n}.png'
        im=Image.open(f).convert('RGBA'); arr=np.array(im)
        border=int(max(arr[0,:,3].max(),arr[-1,:,3].max(),arr[:,0,3].max(),arr[:,-1,3].max()))
        gate[attire][n]={'size':im.size,'border_alpha_max':border,'sha256':hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]}
        im.thumbnail((480,720)); x,y=(i%4)*500,(i//4)*850+40
        s.paste(im,(x+10,y+24),im); d.text((x+10,y+4),n,fill=(255,220,120))
    s.save(f'{BASE}/proof/{attire}-8dir-sheet.jpg',quality=90); print(attire,'sheet',flush=True)
json.dump(gate,open(BASE+'/proof/gate.json','w'),indent=1)
print('gate border max',max(gate[a][n]['border_alpha_max'] for a in gate for n in NAMES))
