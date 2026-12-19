"""Spawn walk-fix GLB from round-8 master.
Defaults remapped to unhunched r7 clips; hunched campy kept as option.
Cape morphs pruned to drape+basis+correctives for clips the Spawn actor
plays (default idle/walk, campy hunched, campy r7, wave, laugh) <=116.
Master untouched."""
import json,struct,hashlib,copy,sys
import numpy as np
SRC="/home/hatch/workspace/cape-pantera-round8/cape/cape-jones-tripo-rigged-round8.glb"
DST="/home/hatch/workspace/cape-spawn-walk-fix-dec19/out/cape-jones-spawn-walkfix.glb"
d=open(SRC,"rb").read(); ln=struct.unpack("<I",d[12:16])[0]; g=json.loads(d[20:20+ln]); off=20+ln; bln=struct.unpack("<I",d[off:off+4])[0]; BIN=bytearray(d[off+8:off+8+bln])
def acc(i):
 a=g["accessors"][i]; dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]; n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
 bv=g["bufferViews"][a["bufferView"]]; return np.frombuffer(bytes(BIN),dtype=dt,count=a["count"]*n,offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(float)
# --- clip remap ---
by={a["name"]:a for a in g["animations"]}
defaults={"idle":"idle_default_r7","walk":"walk_default_r7","run":"run_r7","wave":"wave_r7","talk_gesture":"talk_gesture_r7","react_laugh":"react_laugh_r7"}
for old in defaults:
    if old in by: by[old]["name"]=old+"_legacy_hunched_option"
for alias,src in defaults.items():
    a=copy.deepcopy(by[src]); a["name"]=alias
    # carry speed extras from legacy clip if present
    leg=by.get(alias+"_legacy_hunched_option")
    if leg and "extras" in leg: a["extras"]=copy.deepcopy(leg["extras"])
    g["animations"].append(a)
for alias,src in [("campy_hunched_walk","campy walk_hunched_option"),("campy_walk","campy walk_r7"),("campy_hunched_idle","idle_default_r6_hunched_option")]:
    a=copy.deepcopy(by[src]); a["name"]=alias; g["animations"].append(a)
# --- morph prune ---
cape=g["meshes"][1]; names=cape["extras"]["targetNames"]
keep_prefixes=("cape_corr_idle_default_r7","cape_corr_walk_default_r7","cape_corr_campy_walk","cape_corr_wave_r7","cape_corr_react_laugh_r7")
keep=[i for i,n in enumerate(names) if n=="cape_drape_collision" or "_basis_" in n or n.startswith(keep_prefixes)]
prim=cape["primitives"][0]
prim["targets"]=[prim["targets"][i] for i in keep]
cape["extras"]["targetNames"]=[names[i] for i in keep]
if "weights" in cape: cape["weights"]=[cape["weights"][i] for i in keep]
remapped=0
for anim in g["animations"]:
 for c in anim["channels"]:
  if c["target"]["path"]=="weights" and c["target"]["node"]==141:
   s=anim["samplers"][c["sampler"]]; w=acc(s["output"]).reshape(-1,len(names))[:,keep].astype("<f4")
   while len(BIN)%4: BIN.append(0)
   g["bufferViews"].append({"buffer":0,"byteOffset":len(BIN),"byteLength":w.nbytes}); BIN+=w.tobytes()
   g["accessors"].append({"bufferView":len(g["bufferViews"])-1,"componentType":5126,"count":int(w.size),"type":"SCALAR","max":[float(w.max())],"min":[float(w.min())]})
   s["output"]=len(g["accessors"])-1; remapped+=1
g["buffers"][0]["byteLength"]=len(BIN)
js=json.dumps(g,separators=(",",":")).encode(); js+=b" "*((4-len(js)%4)%4)
BIN+=b"\0"*((4-len(BIN)%4)%4)
total=12+8+len(js)+8+len(BIN)
with open(DST,"wb") as f:
 f.write(struct.pack("<III",0x46546C67,2,total)); f.write(struct.pack("<II",len(js),0x4E4F534A)); f.write(js); f.write(struct.pack("<II",len(BIN),0x004E4942)); f.write(BIN)
man={"source":"cape-jones-tripo-rigged-round8.glb","variant":"cape-jones-spawn-walkfix.glb","bytes":total,"sha256":hashlib.sha256(open(DST,'rb').read()).hexdigest(),
 "default_clips":defaults,"campy_options":["campy_hunched_walk (= campy walk_hunched_option, exact saved hunched)","campy_walk (= campy walk_r7, unhunched campy)","campy_hunched_idle"],
 "cape_morphs_before":len(names),"cape_morphs_after":len(keep),"kept_cape_morphs":cape["extras"]["targetNames"],"weight_channels_remapped":remapped,
 "clips":[a["name"] for a in g["animations"]]}
json.dump(man,open(DST.replace(".glb","_manifest.json"),"w"),indent=1)
print(total,man["sha256"][:16],"cape morphs",len(names),"->",len(keep),"remapped",remapped)
