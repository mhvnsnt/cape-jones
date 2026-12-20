import rig8
from PIL import Image, ImageDraw
names=list(rig8.POSES); cols=4; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGBA',(cols*400,rows*520),(24,18,48,255))
for i,n in enumerate(names):
    img,_=rig8.render(rig8.POSES[n]); img=img.resize((400,500),Image.LANCZOS)
    x,y=(i%cols)*400,(i//cols)*520; sheet.alpha_composite(img,(x,y))
    ImageDraw.Draw(sheet).text((x+12,y+8),n,fill=(255,255,255,255))
sheet.convert('RGB').save('proof/poses-v8.jpg',quality=92)
zooms=['idle','flex','shrug_tilt','trap_stress']
zs=Image.new('RGBA',(len(zooms)*520,420),(24,18,48,255))
for i,n in enumerate(zooms):
    img,_=rig8.render(rig8.POSES[n]); crop=img.crop((180,0,780,480)).resize((520,416),Image.LANCZOS)
    zs.alpha_composite(crop,(i*520,0)); ImageDraw.Draw(zs).text((i*520+12,8),n,fill=(255,255,255,255))
zs.convert('RGB').save('proof/zoom-girdle-v8.jpg',quality=94)
# fist/head zoom: flex full + head swaps same height
hs=Image.new('RGBA',(1600,420),(24,18,48,255))
img,_=rig8.render(rig8.POSES['flex']); hs.alpha_composite(img.crop((60,80,900,640)).resize((640,420),Image.LANCZOS),(0,0))
for i,k in enumerate(['grin','shout','angry']):
    img,_=rig8.render({'head_expr':k}); hs.alpha_composite(img.crop((330,0,630,330)).resize((300,330),Image.LANCZOS),(660+i*310,40))
    ImageDraw.Draw(hs).text((670+i*310,8),k,fill=(255,255,255,255))
hs.convert('RGB').save('proof/zoom-fist-head-v8.jpg',quality=94)
print('proof done')
