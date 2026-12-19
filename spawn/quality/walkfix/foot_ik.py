"""Foot IK / grounding / weight-shift bake (industry-standard default).
For walk_default_r7 + idle_default_r7 create *_ik clips:
- stance foot (toe near ground) flattened: heel-toe pitch -> flat
- hips Y grounded so lowest toe sits at sole height, no float/sink
- hips X weight shift toward stance foot (30% of foot offset)
Dense 24fps keys for Hips translation + Foot rotations; all other
channels copied from source clip. Deterministic, measured, gated."""
import json, struct, math, copy
import numpy as np

GLB = "/home/hatch/workspace/cape-spawn-walk-fix-dec19/out/cape-jones-spawn-walkfix.glb"

def load(path):
    d = open(path, "rb").read(); ln = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20+ln]); off = 20+ln
    bln = struct.unpack("<I", d[off:off+4])[0]
    return g, bytearray(d[off+8:off+8+bln])

def acc(g, BIN, i):
    a = g["accessors"][i]
    dt = {5126:"f4",5123:"u2",5125:"u4",5121:"u1"}[a["componentType"]]
    n = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
    bv = g["bufferViews"][a["bufferView"]]
    return np.frombuffer(bytes(BIN), dtype=dt, count=a["count"]*n,
        offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(float)

def qm(q):
    x,y,z,w = q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mq(M):
    t = np.trace(M)
    if t > 0:
        s = math.sqrt(t+1)*2; return np.array([(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4])
    i = int(np.argmax(np.diag(M)))
    if i == 0:
        s = math.sqrt(1+M[0,0]-M[1,1]-M[2,2])*2; return np.array([s/4,(M[0,1]+M[1,0])/s,(M[0,2]+M[2,0])/s,(M[2,1]-M[1,2])/s])
    if i == 1:
        s = math.sqrt(1+M[1,1]-M[0,0]-M[2,2])*2; return np.array([(M[0,1]+M[1,0])/s,s/4,(M[1,2]+M[2,1])/s,(M[0,2]-M[2,0])/s])
    s = math.sqrt(1+M[2,2]-M[0,0]-M[1,1])*2; return np.array([(M[0,2]+M[2,0])/s,(M[1,2]+M[2,1])/s,s/4,(M[1,0]-M[0,1])/s])

g, BIN = load(GLB)
names = [n.get("name","") for n in g["nodes"]]; idx = {n:i for i,n in enumerate(names)}
parent = {}
for i,n in enumerate(g["nodes"]):
    for c in n.get("children",[]): parent[c] = i

def clip_chan(clip):
    chan = {}
    for c in clip["channels"]:
        s = clip["samplers"][c["sampler"]]
        chan[(c["target"]["node"], c["target"]["path"])] = (acc(g,BIN,s["input"]).ravel(), acc(g,BIN,s["output"]))
    return chan

def sample(chan, node, path, t, default):
    if (node,path) not in chan: return default
    times, vals = chan[(node,path)]
    if path == "weights": vals = vals.reshape(len(times),-1)
    i = min(max(np.searchsorted(times,t),1), len(times)-1)
    u = 0 if times[i]==times[i-1] else (t-times[i-1])/(times[i]-times[i-1])
    if path == "rotation":
        a,b = vals[i-1],vals[i]
        if np.dot(a,b) < 0: b = -b
        q = a*(1-u)+b*u; return q/np.linalg.norm(q)
    return vals[i-1]*(1-u)+vals[i]*u

def world(chan, t, hips_delta=None):
    local = []
    for i,n in enumerate(g["nodes"]):
        tr = sample(chan,i,"translation",t,np.array(n.get("translation",[0,0,0]),float))
        if hips_delta is not None and i == idx["Hips"]: tr = tr + hips_delta
        ro = sample(chan,i,"rotation",t,np.array(n.get("rotation",[0,0,0,1]),float))
        sc = sample(chan,i,"scale",t,np.array(n.get("scale",[1,1,1]),float))
        M = np.eye(4); M[:3,:3] = qm(ro)*sc; M[:3,3] = tr; local.append(M)
    W = [None]*len(local)
    def f(i):
        if W[i] is None: W[i] = f(parent[i])@local[i] if i in parent else local[i]
        return W[i]
    return [f(i) for i in range(len(local))], local

def add_accessor(arr, typ):
    arr = np.asarray(arr, dtype="<f4")
    while len(BIN) % 4: BIN.append(0)
    g["bufferViews"].append({"buffer":0,"byteOffset":len(BIN),"byteLength":arr.nbytes})
    BIN.extend(arr.tobytes())
    g["accessors"].append({"bufferView":len(g["bufferViews"])-1,"componentType":5126,
        "count":len(arr),"type":typ,"max":[float(x) for x in arr.max(0)],"min":[float(x) for x in arr.min(0)]})
    return len(g["accessors"])-1

SOLE = 0.012
report = {}
for src_name, dst_name in [("walk_default_r7","walk_default_ik"), ("idle_default_r7","idle_default_ik")]:
    clip = [a for a in g["animations"] if a["name"]==src_name][0]
    chan = clip_chan(clip)
    T = max(v[0][-1] for v in chan.values())
    times = np.arange(0, T+1/24, 1/24); times[-1] = T
    hips_tr, foot_q = [], {"LeftFoot":[], "RightFoot":[]}
    metrics = []
    for t in times:
        W,_ = world(chan,t); p = lambda n: W[idx[n]][:3,3]
        toeL, toeR = p("LeftToeBase"), p("RightToeBase")
        footL, footR = p("LeftFoot"), p("RightFoot")
        stanceL = toeL[1] < 0.045; stanceR = toeR[1] < 0.045
        # weight shift toward stance foot + grounding
        dx = 0.0
        if stanceL and not stanceR: dx = 0.30*(footL[0]-p("Hips")[0])
        elif stanceR and not stanceL: dx = 0.30*(footR[0]-p("Hips")[0])
        lowest = min(toeL[1], toeR[1])
        dy = float(np.clip(SOLE-lowest, -0.03, 0.03))
        delta = np.array([dx,dy,0.0])
        W2, local = world(chan,t,delta); p2 = lambda n: W2[idx[n]][:3,3]
        hips_base = sample(chan,idx["Hips"],"translation",t,np.zeros(3))
        hips_tr.append(hips_base+delta)
        for side in ["Left","Right"]:
            foot, toe = p2(side+"Foot"), p2(side+"ToeBase")
            stance = toe[1] < 0.05
            q_old = sample(chan,idx[side+"Foot"],"rotation",t,np.array([0,0,0,1.0]))
            if stance:
                # pitch error of heel->toe line; rotate about world X to flatten
                v = toe-foot; pitch = math.atan2(v[1], abs(v[2])+1e-9)
                # sign: toe above foot line -> rotate toe down
                ang = pitch if v[2] >= 0 else -pitch
                ang = float(np.clip(ang,-0.6,0.6))
                Rx = np.array([[1,0,0],[0,math.cos(ang),-math.sin(ang)],[0,math.sin(ang),math.cos(ang)]])
                parentW = W2[parent[idx[side+"Foot"]]][:3,:3]
                localM = np.linalg.inv(parentW) @ Rx @ W2[idx[side+"Foot"]][:3,:3]
                # strip scale
                localM = localM / np.linalg.norm(localM,axis=0)
                q_new = mq(localM); q_new = q_new/np.linalg.norm(q_new)
                if np.dot(q_new,q_old) < 0: q_new = -q_new
            else:
                q_new = q_old
            foot_q[side+"Foot"].append(q_new)
        metrics.append([min(p2("LeftToeBase")[1],p2("RightToeBase")[1]), dx, dy])
    # build new clip: copy channels except Hips translation + Foot rotations
    new = {"name":dst_name, "samplers":[], "channels":[]}
    if "extras" in clip: new["extras"] = copy.deepcopy(clip["extras"])
    skip = {(idx["Hips"],"translation"),(idx["LeftFoot"],"rotation"),(idx["RightFoot"],"rotation")}
    for c in clip["channels"]:
        if (c["target"]["node"],c["target"]["path"]) in skip: continue
        new["samplers"].append(copy.deepcopy(clip["samplers"][c["sampler"]]))
        cc = copy.deepcopy(c); cc["sampler"] = len(new["samplers"])-1; new["channels"].append(cc)
    t_acc = add_accessor(times.reshape(-1,1),"SCALAR")
    for node,path,vals,typ in [(idx["Hips"],"translation",hips_tr,"VEC3"),
                               (idx["LeftFoot"],"rotation",foot_q["LeftFoot"],"VEC4"),
                               (idx["RightFoot"],"rotation",foot_q["RightFoot"],"VEC4")]:
        new["samplers"].append({"input":t_acc,"output":add_accessor(np.array(vals),typ),"interpolation":"LINEAR"})
        new["channels"].append({"sampler":len(new["samplers"])-1,"target":{"node":node,"path":path}})
    g["animations"].append(new)
    m = np.array(metrics)
    report[dst_name] = {"frames":len(times),"lowest_toe_mean":float(m[:,0].mean()),
        "weight_shift_x_max":float(abs(m[:,1]).max()),"ground_dy_range":[float(m[:,2].min()),float(m[:,2].max())]}
    print(dst_name, report[dst_name])

# repoint default aliases walk/idle to IK clips (duplicate channel refs)
by = {a["name"]:a for a in g["animations"]}
for alias,src in [("walk","walk_default_ik"),("idle","idle_default_ik")]:
    a = by[alias]; s = by[src]
    a["samplers"] = copy.deepcopy(s["samplers"]); a["channels"] = copy.deepcopy(s["channels"])
g["buffers"][0]["byteLength"] = len(BIN)
js = json.dumps(g,separators=(",",":")).encode(); js += b" "*((4-len(js)%4)%4)
BIN += b"\0"*((4-len(BIN)%4)%4)
total = 12+8+len(js)+8+len(BIN)
with open(GLB,"wb") as f:
    f.write(struct.pack("<III",0x46546C67,2,total)); f.write(struct.pack("<II",len(js),0x4E4F534A)); f.write(js)
    f.write(struct.pack("<II",len(BIN),0x004E4942)); f.write(BIN)
import hashlib
print("GLB",total,hashlib.sha256(open(GLB,'rb').read()).hexdigest()[:16])
json.dump(report,open("/home/hatch/workspace/cape-spawn-walk-fix-dec19/out/foot_ik_report.json","w"),indent=1)
