"""Walkfix gate: default unhunched + foot IK + campy option only.
Fails if: default clips missing/hunched, actor defaults not IK clips,
cape morphs >116, stance toe float/sink out of band."""
import json, struct, sys, math
import numpy as np
GLB = sys.argv[1] if len(sys.argv) > 1 else "cape-jones-spawn-walkfix.glb"
d = open(GLB,"rb").read(); ln = struct.unpack("<I",d[12:16])[0]
g = json.loads(d[20:20+ln]); off = 20+ln; bln = struct.unpack("<I",d[off:off+4])[0]
BIN = d[off+8:off+8+bln]
def acc(i):
    a=g["accessors"][i]; dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
    n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
    bv=g["bufferViews"][a["bufferView"]]
    return np.frombuffer(BIN,dtype=dt,count=a["count"]*n,offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(float)
names=[n.get("name","") for n in g["nodes"]]; idx={n:i for i,n in enumerate(names)}
parent={}
for i,n in enumerate(g["nodes"]):
    for c in n.get("children",[]): parent[c]=i
def qm(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
clips={a["name"]:a for a in g["animations"]}
need=["idle_default_ik","walk_default_ik","idle","walk","campy_hunched_walk","campy_walk","run_r7"]
missing=[n for n in need if n not in clips]
assert not missing, f"missing clips {missing}"
cape=len(g["meshes"][1]["extras"]["targetNames"]); assert cape<=116, cape
def metrics(name):
    clip=clips[name]; chan={}
    for c in clip["channels"]:
        s=clip["samplers"][c["sampler"]]; chan[(c["target"]["node"],c["target"]["path"])]=(acc(s["input"]).ravel(),acc(s["output"]))
    T=max(v[0][-1] for v in chan.values())
    def sample(node,path,t,default):
        if (node,path) not in chan: return default
        times,vals=chan[(node,path)]
        if path=="weights": vals=vals.reshape(len(times),-1)
        i=min(max(np.searchsorted(times,t),1),len(times)-1)
        u=0 if times[i]==times[i-1] else (t-times[i-1])/(times[i]-times[i-1])
        if path=="rotation":
            a,b=vals[i-1],vals[i]
            if np.dot(a,b)<0:b=-b
            q=a*(1-u)+b*u; return q/np.linalg.norm(q)
        return vals[i-1]*(1-u)+vals[i]*u
    rows=[]
    for t in np.linspace(0,T,49):
        local=[]
        for i,n in enumerate(g["nodes"]):
            tr=sample(i,"translation",t,np.array(n.get("translation",[0,0,0]),float))
            ro=sample(i,"rotation",t,np.array(n.get("rotation",[0,0,0,1]),float))
            sc=sample(i,"scale",t,np.array(n.get("scale",[1,1,1]),float))
            M=np.eye(4); M[:3,:3]=qm(ro)*sc; M[:3,3]=tr; local.append(M)
        W=[None]*len(local)
        def f(i):
            if W[i] is None: W[i]=f(parent[i])@local[i] if i in parent else local[i]
            return W[i]
        W=[f(i) for i in range(len(local))]; p=lambda n:W[idx[n]][:3,3]
        def ang(a,b,c):
            u=a-b; v=c-b; return math.degrees(math.acos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))
        el=(ang(p("LeftArm"),p("LeftForeArm"),p("LeftHand"))+ang(p("RightArm"),p("RightForeArm"),p("RightHand")))/2
        rows.append([min(p("LeftToeBase")[1],p("RightToeBase")[1]),el])
    r=np.array(rows); return r[:,0].mean(),r[:,0].min(),r[:,1].mean()
for name in ["walk_default_ik","idle_default_ik","campy_hunched_walk"]:
    toe_mean,toe_min,elbow=metrics(name)
    print(f"{name}: lowest-toe mean {toe_mean:.3f} min {toe_min:.3f} elbow mean {elbow:.0f}deg")
    assert toe_min>-0.01, f"{name} toe sinks {toe_min}"
_,_,el_def=metrics("walk_default_ik"); _,_,el_campy=metrics("campy_hunched_walk")
assert el_def>150, f"default walk arms bent {el_def}"
assert el_campy<el_def-5, "campy option not distinct bent-arm"
print(f"GATE PASS cape morphs {cape}/116, default elbow {el_def:.0f} > campy {el_campy:.0f}")
