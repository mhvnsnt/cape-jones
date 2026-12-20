"""Build Spine-4.2-style skeleton JSON + texture atlas (Rigby2D export format)
and DragonBones 5.5 armature JSON from shared layout. Used by rigby2d/ and dragonbones/."""
import os,sys,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from layout import LAYOUT,CANVAS,FPS,FRAMES
from PIL import Image
SRC="/home/hatch/workspace/cape-jones-rig/sliced"
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def build_atlas(outdir,basename):
    # simple shelf pack, scaled pieces
    items=[]
    for name,f,cx,cy,s in LAYOUT:
        im=Image.open(os.path.join(SRC,f)).convert("RGBA")
        im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
        items.append((name,im))
    AW=1024; x=y=0; rowh=0; rects={}
    for name,im in items:
        if x+im.width>AW: x=0; y+=rowh+2; rowh=0
        rects[name]=(x,y,im.width,im.height); x+=im.width+2; rowh=max(rowh,im.height)
    AH=y+rowh+2
    atlas=Image.new("RGBA",(AW,AH),(0,0,0,0))
    for name,im in items: atlas.alpha_composite(im,rects[name][:2])
    atlas.save(os.path.join(outdir,basename+".png"))
    with open(os.path.join(outdir,basename+".atlas"),"w") as fh:
        fh.write(f"{basename}.png\nsize: {AW},{AH}\nformat: RGBA8888\nfilter: Linear,Linear\nrepeat: none\n")
        for name,(rx,ry,rw,rh) in rects.items():
            fh.write(f"{name}\n  rotate: false\n  xy: {rx}, {ry}\n  size: {rw}, {rh}\n  orig: {rw}, {rh}\n  offset: 0, 0\n  index: -1\n")
    return rects,(AW,AH)

def spine(outdir):
    rects,size=build_atlas(outdir,"cape-jones-rigby2d-20261220")
    bones=[{"name":"root","x":360,"y":480}]
    slots=[]; skin={}
    for name,f,cx,cy,s in LAYOUT:
        bones.append({"name":name,"parent":"root","x":cx-360,"y":-(cy-480),"length":50})
        slots.append({"name":name,"bone":name,"attachment":name})
        rw,rh=rects[name][2],rects[name][3]
        skin[name]={name:{"x":0,"y":0,"width":rw,"height":rh}}
    def rot_keys(amp,phase=0):
        return [{"time":round(fr/FPS,3),"value":round(amp*math.sin(2*math.pi*fr/FRAMES+phase),2)} for fr in range(0,FRAMES+1,6)]
    anim={"bones":{
        "root":{"translate":[{"time":round(fr/FPS,3),"x":0,"y":round(18*abs(math.sin(2*math.pi*fr/FRAMES)),2)} for fr in range(0,FRAMES+1,6)]},
        "arm_front":{"rotate":rot_keys(-28)},"arm_back":{"rotate":rot_keys(14)},
        "cape_back":{"rotate":rot_keys(-3)},"head":{"rotate":rot_keys(-4)},
        "leg_front":{"rotate":rot_keys(-6)},"leg_back":{"rotate":rot_keys(6)}}}
    doc={"skeleton":{"hash":"capejones20261220","spine":"4.2.43","x":0,"y":0,
                     "width":CANVAS[0],"height":CANVAS[1],"images":"./","audio":""},
         "bones":bones,"slots":slots,"skins":[{"name":"default","attachments":skin}],
         "animations":{"bounce-wave":anim}}
    p=os.path.join(outdir,"cape-jones-rigby2d-20261220.json")
    json.dump(doc,open(p,"w"),indent=1); print(p,os.path.getsize(p),"atlas",size)

def dragonbones(outdir):
    rects,size=build_atlas(outdir,"cape-jones-dragonbones-20261220_tex")
    bones=[{"name":"root","transform":{"x":360,"y":480}}]
    slots=[]; skins=[{"name":"","slot":[]}]
    for name,f,cx,cy,s in LAYOUT:
        bones.append({"name":name,"parent":"root","transform":{"x":cx-360,"y":cy-480}})
        slots.append({"name":name,"parent":name,"displayIndex":0})
        rw,rh=rects[name][2],rects[name][3]
        skins[0]["slot"].append({"name":name,"display":[{"name":name,"type":"image",
            "transform":{"x":0,"y":0},"pivot":{"x":0.5,"y":0.5}}]})
    def bone_tl(name,amp,trans=False):
        frames=[]
        for fr in range(0,FRAMES+1,6):
            ph=2*math.pi*fr/FRAMES
            if trans: frames.append({"duration":6,"transform":{"x":0,"y":-18*abs(math.sin(ph))},"tweenEasing":0})
            else: frames.append({"duration":6,"transform":{"skX":amp*math.sin(ph),"skY":amp*math.sin(ph)},"tweenEasing":0})
        return {"name":name,"translateFrame" if trans else "rotateFrame":frames}
    doc={"frameRate":FPS,"name":"CapeJones","version":"5.5","compatibleVersion":"5.5",
      "armature":[{"type":"Armature","frameRate":FPS,"name":"CapeJones",
        "aabb":{"x":0,"y":0,"width":CANVAS[0],"height":CANVAS[1]},
        "bone":bones,"slot":slots,"skin":skins,
        "animation":[{"name":"bounce-wave","playTimes":0,"duration":FRAMES,
          "bone":[bone_tl("root",0,True),bone_tl("arm_front",28),bone_tl("arm_back",-14),
                  bone_tl("cape_back",3),bone_tl("head",4),bone_tl("leg_front",6),bone_tl("leg_back",-6)]}]}]}
    p=os.path.join(outdir,"cape-jones-dragonbones-20261220_ske.json")
    json.dump(doc,open(p,"w"),indent=1)
    tex={"imagePath":"cape-jones-dragonbones-20261220_tex.png","name":"CapeJones",
         "width":size[0],"height":size[1],
         "SubTexture":[{"name":n,"x":r[0],"y":r[1],"width":r[2],"height":r[3]} for n,r in rects.items()]}
    tp=os.path.join(outdir,"cape-jones-dragonbones-20261220_tex.json")
    json.dump(tex,open(tp,"w"),indent=1); print(p,os.path.getsize(p),tp)

if __name__=="__main__":
    spine(os.path.join(W,"rigby2d")); dragonbones(os.path.join(W,"dragonbones"))
