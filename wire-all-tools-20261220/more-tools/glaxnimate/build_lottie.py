import os,sys,json,base64,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"shared"))
from layout import LAYOUT,CANVAS,FPS,FRAMES
from PIL import Image
SRC="/home/hatch/workspace/cape-jones-rig/sliced"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"cape-jones-glaxnimate-20261220.json")
assets=[];layers=[]
def kf(vals):
    # vals: list of (frame, [x,y] or [deg])
    return {"a":1,"k":[{"t":t,"s":v,"e":vals[i+1][1] if i+1<len(vals) else v,
            "i":{"x":[0.667],"y":[1]},"o":{"x":[0.333],"y":[0]}} for i,(t,v) in enumerate(vals)]}
for idx,(name,f,cx,cy,s) in enumerate(LAYOUT):
    im=Image.open(os.path.join(SRC,f)); w,h=int(im.width*s),int(im.height*s)
    with open(os.path.join(SRC,f),"rb") as fh: b64=base64.b64encode(fh.read()).decode()
    assets.append({"id":name,"w":im.width,"h":im.height,"u":"","p":"data:image/png;base64,"+b64,"e":1})
    # movement per part
    pos=[];rot=[]
    for fr in range(0,FRAMES+1,6):
        ph=2*math.pi*fr/FRAMES
        bounce=-18*abs(math.sin(ph)) if name not in("cape_back",) else -8*abs(math.sin(ph))
        dx=0; r=0
        if name=="arm_front": r=28*math.sin(ph); dx=10*math.sin(ph)
        if name=="arm_back": r=-14*math.sin(ph)
        if name=="cape_back": r=3*math.sin(ph)
        if name=="head": r=4*math.sin(ph*2)
        if name in("leg_front",): r=6*math.sin(ph)
        if name in("leg_back",): r=-6*math.sin(ph)
        pos.append((fr,[cx+dx,cy+bounce,0])); rot.append((fr,[r]))
    layers.append({"ddd":0,"ind":idx+1,"ty":2,"nm":name,"refId":name,"sr":1,
      "ks":{"o":{"a":0,"k":100},"r":kf(rot),"p":kf(pos),
            "a":{"a":0,"k":[im.width/2,im.height/2,0]},
            "s":{"a":0,"k":[s*100,s*100,100]}},
      "ao":0,"ip":0,"op":FRAMES,"st":0,"bm":0})
# lottie layers render top-first; reverse so cape_back is bottom
layers=layers[::-1]
for i,l in enumerate(layers): l["ind"]=i+1
doc={"v":"5.7.4","fr":FPS,"ip":0,"op":FRAMES,"w":CANVAS[0],"h":CANVAS[1],
     "nm":"Cape Jones Glaxnimate test 20261220","ddd":0,"assets":assets,"layers":layers}
with open(OUT,"w") as fh: json.dump(doc,fh)
print(OUT,os.path.getsize(OUT))
