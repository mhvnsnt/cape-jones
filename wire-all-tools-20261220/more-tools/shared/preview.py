import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from layout import LAYOUT,CANVAS
from PIL import Image
SRC="/home/hatch/workspace/cape-jones-rig/sliced"
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
canvas=Image.new("RGBA",CANVAS,(30,34,48,255))
for name,f,cx,cy,s in LAYOUT:
    im=Image.open(os.path.join(SRC,f)).convert("RGBA")
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    canvas.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
out=os.path.join(W,"shared","cape-jones-layout-preview-20261220.png")
canvas.convert("RGB").save(out)
print(out)
