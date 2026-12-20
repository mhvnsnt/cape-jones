import rig7, json, math
from PIL import Image, ImageDraw
names=list(rig7.POSES)
cols=4; rows=(len(names)+cols-1)//cols
sheet=Image.new("RGBA",(cols*400,rows*520),(24,18,48,255))
for i,n in enumerate(names):
    img,_=rig7.render(rig7.POSES[n]); img=img.resize((400,500),Image.LANCZOS)
    x,y=(i%cols)*400,(i//cols)*520
    sheet.alpha_composite(img,(x,y)); ImageDraw.Draw(sheet).text((x+12,y+8),n,fill=(255,255,255,255))
sheet.convert("RGB").save("proof/poses-v7.jpg",quality=92)
# trap zoom stress poses
zooms=["idle","flex","shrug_tilt","trap_stress"]
zs=Image.new("RGBA",(len(zooms)*520,420),(24,18,48,255))
for i,n in enumerate(zooms):
    img,_=rig7.render(rig7.POSES[n])
    crop=img.crop((180,0,780,480)).resize((520,416),Image.LANCZOS)
    zs.alpha_composite(crop,(i*520,0)); ImageDraw.Draw(zs).text((i*520+12,8),n,fill=(255,255,255,255))
zs.convert("RGB").save("proof/zoom-trap-v7.jpg",quality=94)
# hands + face sheet
hs=Image.new("RGBA",(8*200,300),(24,18,48,255))
for i,k in enumerate(rig7.FLA_HANDS):
    p={"upper_R":40,"fore_R":50,"hand_R":k,"upper_L":-40,"fore_L":-50,"hand_L":k}
    img,_=rig7.render(p); crop=img.crop((80,120,880,720)).resize((200,150),Image.LANCZOS)
    hs.alpha_composite(crop,(i*200,0)); ImageDraw.Draw(hs).text((i*200+8,8),k,fill=(255,255,255,255))
for i,k in enumerate(rig7.FLA_HEADS):
    img,_=rig7.render({"head_expr":k}); crop=img.crop((330,0,630,330)).resize((200,220),Image.LANCZOS)
    hs.alpha_composite(crop,(i*200,80))
hs.crop((0,0,1600,300)).convert("RGB").save("proof/fla-pieces-v7.jpg",quality=92)
print("proof sheets done",names)
