"""v8 puppet depth: eyes 10->37, mouths 32->144, brows 1->16, hands +16,
cape cycle 12 + parts 4. Generated-drawn lanes assets/puppet-v8/*.
Law: default all-white NO pupils (pupils-* expression only); clean alpha,
no black halo/extra outline inside pieces; measured placement."""
from PIL import Image, ImageDraw
import json, os, shutil, glob
B=os.path.expanduser("~/workspace/cape-jones-rig"); OUT=f"{B}/assets/banks"; V8=f"{B}/assets/puppet-v8"
bank=json.load(open(f"{OUT}/bank.json")); placement=json.load(open(f"{OUT}/placement.json"))
before={k:len(bank.get(k,{})) for k in ("eyes","mouths","brows")}
PROV="generated-drawn (identity-locked sheet, magenta-keyed, decontaminated, no black halo; puppet-v8)"
def register(src,width,centre):
    p=Image.open(src).convert("RGBA"); bb=p.getchannel("A").getbbox()
    if bb: p=p.crop(bb)
    h=max(1,round(p.height*width/p.width)); p=p.resize((width,h),Image.LANCZOS)
    out=Image.new("RGBA",(450,222),(0,0,0,0))
    out.alpha_composite(p,(centre[0]-width//2,centre[1]-h//2)); return out,p.size
# eyes+brows native pieces -> 450x222 overlays, measured centres
for kind,centre,width in [("eyes",(238,96),96),("brows",(238,80),96)]:
    for f in sorted(glob.glob(f"{V8}/eyes-brows/pieces/{kind}-*.png")):
        label=os.path.basename(f)[len(kind)+1:-4]
        im,psz=register(f,width,centre); im.save(f"{OUT}/{kind}-{label}.png")
        bank[kind][label]={"file":f"assets/banks/{kind}-{label}.png","provenance":PROV,
          "source_piece":os.path.relpath(f,B),"expression_only":label.startswith("pupils-")}
        placement["pieces"][f"{kind}-{label}"]={"centre":list(centre),"width_px":width,"piece_px":list(psz)}
# mouths already 450x222 registered
for lane in ("mouths-a","mouths-b"):
    man=json.load(open(f"{V8}/{lane}/manifest.json"))
    for f in sorted(glob.glob(f"{V8}/{lane}/pieces/mouths-*.png")):
        label=os.path.basename(f)[7:-4]; shutil.copy(f,f"{OUT}/mouths-{label}.png")
        bank["mouths"][label]={"file":f"assets/banks/mouths-{label}.png","provenance":PROV,
          "source_piece":os.path.relpath(f,B)}
        placement["pieces"][f"mouths-{label}"]={"centre":[239,154]}
# hands/cape sections (native pieces, pivots in lane manifest)
man=json.load(open(f"{V8}/hands-cape/manifest.json"))
bank["hands_new"]={}; bank["cape_cycle"]={}; bank["cape_parts"]={}
for f in sorted(glob.glob(f"{V8}/hands-cape/pieces/*.png")):
    n=os.path.basename(f)[:-4]
    sec="hands_new" if n.startswith("hand-") else "cape_cycle" if n.startswith("cape-cycle") else "cape_parts"
    bank[sec][n]={"file":os.path.relpath(f,B),"provenance":PROV}
bank["counts_v8"]={"before":before,
 "after":{k:len(bank[k]) for k in ("eyes","mouths","brows","hands_new","cape_cycle","cape_parts")},
 "targets":"eyes 37 (GB200), mouths 133 (GB200) exceeded, brows bank built",
 "defects_flagged":"mouths-a 35 flagged incl pout/lip-ring set; eyes look-direction subtle; hands snap/salute/claw notes — see lane manifests, owner verdict"}
json.dump(bank,open(f"{OUT}/bank.json","w"),indent=1)
json.dump(placement,open(f"{OUT}/placement.json","w"),indent=1)
# puppet.json frame labels rebuild
pup=json.load(open(f"{B}/assets/puppet/puppet.json"))
pup["frame_labels"]={k:{lab:{"frame":i+1,"label":lab,"file":v["file"],"provenance":v.get("provenance","")}
  for i,(lab,v) in enumerate(bank[k].items())} for k in ("eyes","mouths","brows")}
pup["frame_labels"]["hands_new"]={lab:{"frame":i+1,"label":lab,"file":v["file"]} for i,(lab,v) in enumerate(bank["hands_new"].items())}
pup["cycles"]={"cape":{"frames":12,"fps":12,"files":[bank["cape_cycle"][k]["file"] for k in sorted(bank["cape_cycle"])]},
 "idle":{"frames":24,"fps":12,"system":"FK joint sine, index.html cycle player"},
 "walk":{"frames":16,"fps":12,"system":"FK thigh/shin/arm swing, index.html"},
 "fight":{"frames":16,"fps":12,"system":"FK arm raise/forearm snap + thigh, index.html"}}
pup["face_mask"]={"clip":"ellipse(14% 30% at 53% 64%) in overlay coords; tan_face [194,121,288,203], eye socket [190,87,286,105]",
 "wired":"index.html .facemask wrapper; godot FACE_MASK rect + mask_contains()"}
json.dump(pup,open(f"{B}/assets/puppet/puppet.json","w"),indent=1)
# index.html: selects from bank + mask wrapper + cycle player
html=open(f"{B}/index.html").read()
import re
def opts(kind): return "".join(f"<option>{l}</option>" for l in bank[kind])
html=re.sub(r'(<select id=eyes>).*?(</select>)',r'\g<1>'+opts("eyes")+r'\g<2>',html)
html=re.sub(r'(<select id=mouth>).*?(</select>)',r'\g<1>'+opts("mouths")+r'\g<2>',html)
html=re.sub(r'(<select id=brows>).*?(</select>)',r'\g<1>'+opts("brows")+r'\g<2>',html)
html=html.replace("Rig v7 178-ANGLE","Rig v8 PUPPET DEPTH 178-ANGLE").replace("Rig v7","Rig v8")
if "facemask" not in html:
    html=html.replace('<img id=ovB','<div class=facemask style="position:absolute;inset:0;clip-path:ellipse(14% 30% at 53% 64%);pointer-events:none"><img id=ovB')
    html=html.replace('pointer-events:none"></div>\n<label>Yaw','pointer-events:none"></div></div>\n<label>Yaw')
    html=html.replace("(angry brow = eyes angry piece)","face swaps clipped by FaceMask (measured ellipse)")
if "cycleSel" not in html:
    html=html.replace('<label>Arm L raise','<label>Cycle <select id=cycleSel><option>none</option><option>idle</option><option>walk</option><option>fight</option><option>cape</option></select></label><img id=capeCyc style="height:18vh;display:none">\n<label>Arm L raise')
    html=html.replace("</script>","""// cycles: graphic-symbol frame-sync (12fps), FK joints + cape cycle frames
let cycT=0;const capeFrames=Array.from({length:12},(_,i)=>`assets/puppet-v8/hands-cape/pieces/cape-cycle-${String(i+1).padStart(2,'0')}.png`);
setInterval(()=>{const c=document.getElementById('cycleSel').value;if(c==='none')return;cycT+=1/12;const t=cycT,s=Math.sin;
 const set=(id,v)=>document.getElementById(id).value=v;
 if(c==='idle'){set('aL',6*s(t*2));set('fL',-8+5*s(t*2+1));set('tL',2*s(t*2));set('tR',-2*s(t*2));}
 if(c==='walk'){set('tL',30*s(t*6));set('tR',-30*s(t*6));set('sL',25+25*s(t*6+1));set('sR',25-25*s(t*6+1));set('aL',20*s(t*6));}
 if(c==='fight'){set('aL',-70+35*s(t*9));set('fL',-40+40*s(t*9+1.5));set('tL',12*s(t*4.5));set('tR',-12*s(t*4.5));}
 const cc=document.getElementById('capeCyc');cc.style.display=c==='cape'?'block':'none';
 if(c==='cape')cc.src=capeFrames[Math.floor(t*12)%12];draw();},83);
</script>""")
open(f"{B}/index.html","w").write(html)
# godot labels/mask/cycles
gd=open(f"{B}/godot/orbit_face.gd").read()
if "FACE_MASK" not in gd:
    gd+=f'''
# v8 puppet depth: frame labels (eyes {len(bank["eyes"])}, mouths {len(bank["mouths"])}, brows {len(bank["brows"])})
const EYE_LABELS := {list(bank["eyes"])}
const MOUTH_LABELS := {list(bank["mouths"])}
const BROW_LABELS := {list(bank["brows"])}
const FACE_MASK := Rect2(180, 80, 123, 125) # measured head-canvas mask (tan face + eye socket)
func mask_contains(p: Vector2) -> bool: return FACE_MASK.has_point(p) # clip swaps inside face
func cycle_frame(t: float, fps: float, frames: int) -> int: return int(t * fps) % frames # graphic-symbol sync
const CYCLES := {{"cape": 12, "idle": 24, "walk": 16, "fight": 16}}
'''
    open(f"{B}/godot/orbit_face.gd","w").write(gd)
# proofs: eyes/brows/mouths sample composites
head=Image.open(f"{B}/assets/banks/base-head-clean-nopupils.png").convert("RGBA")
tan=head.getpixel((239,140))[:3]
def comp(kind,label):
    im=head.copy()
    # blank original feature by vertical interpolation of exact sampled pixels
    # above/below per column (mask purple / tan shading preserved, no flat fill)
    box={"mouths":(205,138,274,172),"eyes":(183,82,294,110)}.get(kind)
    if box:
        x0,y0,x1,y1=box
        for x in range(x0,x1+1):
            top=head.getpixel((x,y0-2)); bot=head.getpixel((x,y1+2))
            for y in range(y0,y1+1):
                t=(y-y0)/(y1-y0); im.putpixel((x,y),tuple(round(top[i]*(1-t)+bot[i]*t) for i in range(3))+(255,))
    im.alpha_composite(Image.open(f"{OUT}/{kind}-{label}.png"))
    return im.crop((150,40,330,222)).resize((270,273),Image.LANCZOS)
for kind in ("eyes","brows","mouths"):
    labels=list(bank[kind]); cols=8; cw,ch=278,295; rows=(len(labels)+cols-1)//cols
    s=Image.new("RGBA",(cw*cols,ch*rows),(18,18,24,255)); d=ImageDraw.Draw(s)
    for i,lab in enumerate(labels):
        x,y=(i%cols)*cw,(i//cols)*ch; s.alpha_composite(comp(kind,lab),(x+4,y+20)); d.text((x+6,y+5),lab,fill=(255,255,0))
    s.save(f"{B}/proof/bank-v8-{kind}.png"); print(kind,len(labels),s.size)
print("before",before,"after",bank["counts_v8"]["after"])
