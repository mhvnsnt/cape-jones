"""Round 5 Cape Jones Tripo: lip/cheek morphs + visemes, cape double-sided/tangents,
cape shoulder-penetration push clips. Existing material only; all 27 round-4 clips
preserved untouched (append-only binary, existing animation JSON unchanged).
Morphs are authored displacement fields on the existing Body head vertices
(mouth located from MouthCavity/Teeth geometry: centre ~(0,1.560,-0.185),
half-width 0.033 m), gated by front-facing normals + Head/Jaw skin weights,
symmetric by construction, stored as sparse morph targets (POSITION+NORMAL)."""
import sys, os, json, math, copy, hashlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk import *

OUT = '/home/hatch/workspace/cape-pantera-round5/cape-tripo'
SRC = '/home/hatch/workspace/cape-pantera-round4/cape-tripo/cape-jones-tripo-rigged-round4.glb'
DST = OUT + '/cape-jones-tripo-rigged-round5.glb'
FPS = 30
rig = Rig(SRC); js, binchunk = load_glb(SRC)
orig_bin_len = len(binchunk)
orig_anims_json = json.dumps(js['animations'], sort_keys=True)
BODY_NODE = rig.name2idx['CapeJones_Body']; EYES_NODE = rig.name2idx['CapeJones_Eyes']
JAW = rig.name2idx['Jaw']
CAPE_IDX = [i for i, n in enumerate(js['nodes']) if n.get('name','').startswith('cape_')]
X = (1,0,0)

# ---------------- morph authoring ----------------
prim = js['meshes'][0]['primitives'][0]
pos = accessor(js, binchunk, prim['attributes']['POSITION']).astype(float)
nor = accessor(js, binchunk, prim['attributes']['NORMAL']).astype(float)
idx = accessor(js, binchunk, prim['indices']).astype(int).reshape(-1,3)
J = accessor(js, binchunk, prim['attributes']['JOINTS_0']).astype(int)
W = accessor(js, binchunk, prim['attributes']['WEIGHTS_0']).astype(float)
joints = js['skins'][0]['joints']; jnames = [js['nodes'][j]['name'] for j in joints]
def weight_of(name):
    k = jnames.index(name); out = np.zeros(len(pos))
    for c in range(4): out += np.where(J[:,c]==k, W[:,c], 0)
    return out
gate_skin = np.clip(weight_of('Head') + weight_of('Jaw'), 0, 1)
# mouth frame from cavity/teeth geometry (measured round5)
Y0, A = 1.560, 0.033          # mouth centre height, half width
x, y, z = pos[:,0], pos[:,1], pos[:,2]
u, v = x/A, (y-Y0)/0.016
front = np.clip((-nor[:,2]-0.10)/0.55, 0, 1) * np.clip((-z-0.09)/0.07, 0, 1)
gate = front * gate_skin
gate_cheek = np.clip((-nor[:,2]+0.25)/0.85, 0, 1) * np.clip((-z-0.02)/0.08, 0, 1) * gate_skin
G = lambda t: np.exp(-t*t)

def basis():
    B = {}
    corner = G((np.abs(u)-1.0)/0.60) * G(v/1.7)
    B['corner_out'] = np.stack([np.sign(x)*corner, np.zeros_like(x), np.zeros_like(x)],1)
    B['corner_up']  = np.stack([np.zeros_like(x), corner, np.zeros_like(x)],1)
    upper = G(u/1.15) * G((v-0.55)/0.80)
    lower = G(u/1.15) * G((v+0.55)/0.80)
    B['upper_dy'] = np.stack([np.zeros_like(x), upper, np.zeros_like(x)],1)
    B['lower_dy'] = np.stack([np.zeros_like(x), lower, np.zeros_like(x)],1)
    B['lower_tuck'] = np.stack([np.zeros_like(x), lower, 0.75*lower],1)  # up+in (FV)
    lips = G(u/1.30) * G(v/1.35)
    B['protrude'] = np.stack([np.zeros_like(x), np.zeros_like(x), -lips],1)
    B['press'] = np.stack([np.zeros_like(x), -(y-Y0)*0.9*lips, 0.0025*lips],1)  # dy in metres already
    chin = G(u/1.5) * G((v+2.6)/1.5)
    B['chin_dy'] = np.stack([np.zeros_like(x), chin, np.zeros_like(x)],1)
    cheek = G((np.abs(x)-0.062)/0.034) * G((y-1.578)/0.034)
    B['cheek'] = np.stack([np.sign(x)*0.45*cheek, cheek, -0.65*cheek],1)
    # apply gates (cheek uses wider gate)
    for k in B:
        B[k] = B[k] * (gate_cheek if k=='cheek' else gate)[:,None]
    return B
B = basis()
# coefficients in metres (press dy is already metric, coefficient ~1)
MORPHS = {
 #            corner_out corner_up upper_dy lower_dy lower_tuck protrude press chin_dy cheek
 'viseme_A':   dict(corner_out=0.003, corner_up=-0.002, upper_dy=0.0025, lower_dy=-0.007, protrude=-0.001, chin_dy=-0.006, cheek=-0.001),
 'viseme_E':   dict(corner_out=0.007, corner_up=0.002,  upper_dy=0.002,  lower_dy=-0.0025, cheek=0.002),
 'viseme_I':   dict(corner_out=0.009, corner_up=0.0035, upper_dy=0.001,  lower_dy=-0.001, press=0.35, cheek=0.004),
 'viseme_O':   dict(corner_out=-0.012, corner_up=-0.001, upper_dy=0.0035, lower_dy=-0.0055, protrude=0.010, chin_dy=-0.003),
 'viseme_U':   dict(corner_out=-0.015, corner_up=0.0,   upper_dy=0.0015, lower_dy=-0.0025, protrude=0.013),
 'viseme_MBP': dict(corner_out=-0.002, corner_up=-0.0005, press=1.0, protrude=0.002, chin_dy=0.002),
 'viseme_FV':  dict(corner_out=0.002, corner_up=0.0,    upper_dy=-0.001, lower_tuck=0.007),
 'viseme_S':   dict(corner_out=0.005, corner_up=0.001,  upper_dy=0.0008, lower_dy=-0.0008, press=0.45, cheek=0.0015),
 'smile':      dict(corner_out=0.008, corner_up=0.006,  upper_dy=0.001,  cheek=0.005),
 'cheek_raise':dict(corner_out=0.002, corner_up=0.003,  cheek=0.007),
}
MORPH_NAMES = list(MORPHS.keys())
deltas = {}
for name, coefs in MORPHS.items():
    d = np.zeros_like(pos)
    for k, c in coefs.items(): d += c * B[k]
    deltas[name] = d

def vertex_normals(p):
    n = np.zeros_like(p)
    fn = np.cross(p[idx[:,1]]-p[idx[:,0]], p[idx[:,2]]-p[idx[:,0]])
    for c in range(3): np.add.at(n, idx[:,c], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True); ln[ln==0] = 1
    return n/ln

def append_sparse_accessor(data, indices):
    """Sparse VEC3 float accessor, base zeros. data: (len(indices),3)."""
    vals = data.astype('<f4'); inds = indices.astype('<u4')
    while len(binchunk) % 4: binchunk.append(0)
    off_i = len(binchunk); binchunk.extend(inds.tobytes())
    js['bufferViews'].append({'buffer':0,'byteOffset':off_i,'byteLength':len(inds.tobytes())})
    bv_i = len(js['bufferViews'])-1
    while len(binchunk) % 4: binchunk.append(0)
    off_v = len(binchunk); binchunk.extend(vals.tobytes())
    js['bufferViews'].append({'buffer':0,'byteOffset':off_v,'byteLength':len(vals.tobytes())})
    bv_v = len(js['bufferViews'])-1
    full_min = np.minimum(data.min(0), 0).tolist(); full_max = np.maximum(data.max(0), 0).tolist()
    js['accessors'].append({'componentType':5126,'count':len(pos),'type':'VEC3',
        'min':full_min,'max':full_max,
        'sparse':{'count':len(indices),
                  'indices':{'bufferView':bv_i,'componentType':5125},
                  'values':{'bufferView':bv_v}}})
    js['buffers'][0]['byteLength'] = len(binchunk)
    return len(js['accessors'])-1

morph_report = {}
targets = []
# landmarks: nearest verts to mouth corners / lip centres
lm_pts = {'corner_L':(0.033,Y0,-0.18),'corner_R':(-0.033,Y0,-0.18),
          'upper_lip':(0,Y0+0.009,-0.185),'lower_lip':(0,Y0-0.009,-0.185),
          'cheek_L':(0.062,1.578,-0.15)}
lm_idx = {k: int(np.argmin(np.linalg.norm(pos-np.array(p),axis=1))) for k,p in lm_pts.items()}
for name in MORPH_NAMES:
    d = deltas[name]
    mag = np.linalg.norm(d, axis=1)
    sel = np.where(mag > 2e-5)[0]
    nd = vertex_normals(pos+d) - nor
    p_acc = append_sparse_accessor(d[sel], sel)
    n_acc = append_sparse_accessor(nd[sel], sel)
    targets.append({'POSITION':p_acc, 'NORMAL':n_acc})
    morph_report[name] = {
        'verts_moved_gt_0.02mm': int(len(sel)),
        'max_delta_mm': round(float(mag.max())*1000,2),
        'mean_delta_moved_mm': round(float(mag[sel].mean())*1000,2),
        'landmark_delta_mm': {k: (d[lm_idx[k]]*1000).round(2).tolist() for k in lm_pts}}
    print(name, morph_report[name]['verts_moved_gt_0.02mm'], 'verts, max',
          morph_report[name]['max_delta_mm'], 'mm')
prim['targets'] = targets
js['meshes'][0]['weights'] = [0.0]*len(MORPH_NAMES)
js['meshes'][0]['extras'] = {'targetNames': MORPH_NAMES}

# ---------------- cape tangents + double-sided material ----------------
cprim = js['meshes'][1]['primitives'][0]
cpos = accessor(js, binchunk, cprim['attributes']['POSITION']).astype(float)
cnor = accessor(js, binchunk, cprim['attributes']['NORMAL']).astype(float)
cuv  = accessor(js, binchunk, cprim['attributes']['TEXCOORD_0']).astype(float)
cidx = accessor(js, binchunk, cprim['indices']).astype(int).reshape(-1,3)
tan = np.zeros_like(cpos); bit = np.zeros_like(cpos)
e1 = cpos[cidx[:,1]]-cpos[cidx[:,0]]; e2 = cpos[cidx[:,2]]-cpos[cidx[:,0]]
duv1 = cuv[cidx[:,1]]-cuv[cidx[:,0]]; duv2 = cuv[cidx[:,2]]-cuv[cidx[:,0]]
det = duv1[:,0]*duv2[:,1]-duv2[:,0]*duv1[:,1]
ok = np.abs(det) > 1e-12
r = np.zeros(len(cidx)); r[ok] = 1.0/det[ok]
t_tri = (e1*duv2[:,1,None]-e2*duv1[:,1,None])*r[:,None]
b_tri = (e2*duv1[:,0,None]-e1*duv2[:,0,None])*r[:,None]
for c in range(3):
    np.add.at(tan, cidx[:,c], t_tri); np.add.at(bit, cidx[:,c], b_tri)
# Gram-Schmidt against normal
tan = tan - cnor*np.einsum('ij,ij->i', cnor, tan)[:,None]
ln = np.linalg.norm(tan, axis=1)
degenerate = ln < 1e-8
# fallback: any vector perpendicular to normal
alt = np.where(np.abs(cnor[:,1:2]) < 0.9, np.array([0.,1,0]), np.array([1.,0,0]))
alt = alt - cnor*np.einsum('ij,ij->i', cnor, alt)[:,None]
tan[degenerate] = alt[degenerate]; ln = np.linalg.norm(tan, axis=1)
tan = tan/ln[:,None]
w_sign = np.sign(np.einsum('ij,ij->i', np.cross(cnor, tan), bit)); w_sign[w_sign==0] = 1
tangents = np.concatenate([tan, w_sign[:,None]], 1)
cprim['attributes']['TANGENT'] = append_accessor(js, binchunk, tangents, 'VEC4', 5126)
cape_mat = copy.deepcopy(js['materials'][cprim['material']])
cape_mat['name'] = 'CJ_Cape'; cape_mat['doubleSided'] = True
js['materials'].append(cape_mat)
cprim['material'] = len(js['materials'])-1
tangent_report = {'cape_verts': int(len(cpos)), 'degenerate_uv_verts_fallback': int(degenerate.sum()),
    'handedness_plus_frac': round(float((w_sign>0).mean()),3),
    'max_abs_dot_tangent_normal': round(float(np.abs(np.einsum('ij,ij->i',tan,cnor)).max()),6),
    'material': 'CJ_Cape (clone of CJ_Tripo) doubleSided=true; Eyes keep CJ_Tripo single-sided'}
print('tangents', tangent_report)

# ---------------- clip helpers ----------------
_time_cache = {}
def append_times(tt):
    key = tt.astype('<f4').tobytes()
    if key not in _time_cache:
        _time_cache[key] = append_accessor(js, binchunk, tt, 'SCALAR', 5126, minmax=True)
    return _time_cache[key]

def extract(clip):
    times, data = rig.clip_frames(clip)
    N = len(times)-1  # round4 clips carry appended loop key
    frames = [{i:(rig.sample(data,i,'translation',fi/FPS),
                  qnorm(rig.sample(data,i,'rotation',fi/FPS)),
                  rig.sample(data,i,'scale',fi/FPS)) for i in range(len(rig.nodes))}
              for fi in range(N)]
    static = set()
    for ch in rig.clip(clip)['channels']:
        tt = accessor(js, binchunk, rig.clip(clip)['samplers'][ch['sampler']]['input']).flatten()
        if len(tt) <= 2: static.add((ch['target']['node'], ch['target']['path']))
    return N, frames, static

_, idle_frames0, _ = extract('idle')
JAW_CLOSED = idle_frames0[0][JAW][1].copy()
def set_jaw(frames, deg_array):
    for fi, local in enumerate(frames):
        t,q,s = local[JAW]
        local[JAW] = (t, qnorm(qmul(JAW_CLOSED, qaxis(X, -float(deg_array[fi])))), s)
def jaw_deg(frames):
    return np.array([qangle(f[JAW][1], JAW_CLOSED) for f in frames])
def blink_weights(N, blink_times, strength=1.0):
    w = np.zeros(N)
    for bt in blink_times:
        for fi in range(N):
            t = fi/FPS-bt
            if 0 <= t < 0.09: v = t/0.09
            elif 0.09 <= t < 0.16: v = 1.0
            elif 0.16 <= t < 0.30: v = 1-(t-0.16)/0.14
            else: v = 0.0
            w[fi] = max(w[fi], v*strength)
    w[0] = 0.0
    return np.stack([w,w],1)
def smoothstep(e):
    e = np.clip(e,0,1); return e*e*(3-2*e)

_chan_cache = {}
def write_clip(name, frames, static, body_w=None, blink_w=None, loop=True, extras=None):
    N = len(frames); dur = N/FPS
    nkeys = N+1 if loop else N
    times_full = np.array([[i/FPS] for i in range(nkeys)])
    anim = {'name':name,'channels':[],'samplers':[],'extras':extras or {}}
    for i in js['skins'][0]['joints']:
        for pi, path in enumerate(('translation','rotation','scale')):
            vals = np.array([f[i][pi] for f in frames])
            if (i,path) in static and np.max(np.abs(vals-vals[0])) < 1e-7:
                tt = np.array([[0.],[dur if loop else (N-1)/FPS]]); vv = np.stack([vals[0],vals[0]])
            else:
                tt = times_full; vv = np.vstack([vals, vals[0:1]]) if loop else vals
            key = (tt.astype('<f4').tobytes(), vv.astype('<f4').tobytes())
            if key not in _chan_cache:
                _chan_cache[key] = (append_times(tt),
                    append_accessor(js,binchunk,vv,'VEC3' if vv.shape[1]==3 else 'VEC4',5126))
            in_acc, out_acc = _chan_cache[key]
            anim['samplers'].append({'input':in_acc,'output':out_acc,'interpolation':'LINEAR'})
            anim['channels'].append({'sampler':len(anim['samplers'])-1,'target':{'node':i,'path':path}})
    for node, wts in ((BODY_NODE, body_w), (EYES_NODE, blink_w)):
        if wts is None: continue
        vv = np.vstack([wts, wts[0:1]]).reshape(-1,1) if loop else wts.reshape(-1,1)
        anim['samplers'].append({'input':append_times(times_full),
            'output':append_accessor(js,binchunk,vv,'SCALAR',5126),'interpolation':'LINEAR'})
        anim['channels'].append({'sampler':len(anim['samplers'])-1,'target':{'node':node,'path':'weights'}})
    js['animations'].append(anim)
    print('added', name, 'frames', N, 'channels', len(anim['channels']))
    return anim

VISEME_JAW = {'A':13.0,'E':6.0,'I':4.0,'O':9.0,'U':5.5,'MBP':0.0,'FV':2.5,'S':3.0}
def morph_row(**kw):
    r = np.zeros(len(MORPH_NAMES))
    for k,v in kw.items(): r[MORPH_NAMES.index(k)] = v
    return r

# individual viseme clips on idle body segment (morph + jaw, envelope in/out)
N_idle, idle_frames, idle_static = extract('idle_r4')
base_seg = idle_frames[30:57]  # 0.9 s
for vname, deg in VISEME_JAW.items():
    frames = [{i:(f[i][0].copy(),f[i][1].copy(),f[i][2].copy()) for i in f} for f in base_seg]
    N = len(frames); t = np.arange(N)/FPS
    env = smoothstep(np.minimum(t/0.18, (0.9-t)/0.25))
    set_jaw(frames, deg*env)
    body_w = np.outer(env, morph_row(**{f'viseme_{vname}':1.0}))
    write_clip(f'viseme_{vname}_r5', frames, idle_static, body_w=body_w,
               blink_w=np.zeros((N,2)), loop=False,
               extras={'frames':N,'fps':FPS,'loop':False,'jaw_open_deg':deg,
                       'description':f'Round5 viseme {vname}: authored lip/cheek morph viseme_{vname} on Body + jaw {deg}deg, envelope on idle_r4 body segment. Replaces jaw-only placeholder for shape; round4 clip preserved.'})

# smile + cheek demo
frames = [{i:(f[i][0].copy(),f[i][1].copy(),f[i][2].copy()) for i in f} for f in idle_frames[30:66]]
N = len(frames); t = np.arange(N)/FPS
env = smoothstep(np.minimum(t/0.35,(1.2-t)/0.35))
set_jaw(frames, 3.0*env)
body_w = np.outer(env, morph_row(smile=1.0, cheek_raise=0.8))
write_clip('smile_cheek_r5', frames, idle_static, body_w=body_w,
           blink_w=blink_weights(N,[0.55],0.85), loop=False,
           extras={'frames':N,'fps':FPS,'loop':False,
                   'description':'Round5 smile + cheek_raise morphs on idle_r4 body segment, partial blink squeeze.'})

# viseme sequence with morphs on idle_r4 body (4 s loop, smile tail)
frames = [{i:(f[i][0].copy(),f[i][1].copy(),f[i][2].copy()) for i in f} for f in idle_frames]
N = len(frames); seq = ['A','E','I','O','U','MBP','FV','S']
body_w = np.zeros((N,len(MORPH_NAMES))); jaw = np.zeros(N)
for fi in range(N):
    t = fi/FPS
    if t < 3.6:
        si = min(int(t/0.45),7); lt = t-si*0.45
        env = smoothstep(min(lt/0.10,(0.45-lt)/0.10)) if lt>0.35 or lt<0.10 else 1.0
        env = float(np.clip(env,0,1))
        body_w[fi] = env*morph_row(**{f'viseme_{seq[si]}':1.0})
        jaw[fi] = VISEME_JAW[seq[si]]*env
    else:
        env = float(smoothstep((t-3.6)/0.15)*smoothstep((4.0-t)/0.12))
        body_w[fi] = env*morph_row(smile=1.0, cheek_raise=0.7); jaw[fi] = 3.0*env
set_jaw(frames, jaw)
write_clip('viseme_sequence_r5', frames, idle_static, body_w=body_w,
           blink_w=blink_weights(N,[0.2,3.75]), loop=True,
           extras={'frames':N+1,'fps':FPS,'loop':True,'derived_from':'idle_r4 body',
                   'description':'Round5 viseme sequence A E I O U MBP FV S (0.45s each) with authored lip/cheek morphs + jaw, smile/cheek tail, blinks. Round4 jaw-only sequence preserved.'})

# talk with morphs: syllable viseme stream scaled by existing jaw flaps
N_talk, talk_frames, talk_static = extract('talk_gesture_r4')
frames = talk_frames
jd = jaw_deg(frames)
rng = np.random.default_rng(20261218)
syll = ['A','E','O','I','S','U','FV','E','A','O','MBP','E','I','A','S','O','U','E','FV','A']
body_w = np.zeros((N_talk,len(MORPH_NAMES)))
t_cur = 0.05; si = 0
while t_cur < N_talk/FPS-0.1:
    dur = float(rng.uniform(0.11,0.20)); vname = syll[si % len(syll)]; si += 1
    for fi in range(N_talk):
        t = fi/FPS
        if t_cur <= t < t_cur+dur:
            lt = (t-t_cur)/dur
            env = float(smoothstep(min(lt/0.35,(1-lt)/0.35)))
            amp = 0.45+0.55*min(jd[fi]/10.0,1.0) if vname!='MBP' else 1.0
            body_w[fi] += env*amp*morph_row(**{f'viseme_{vname}':1.0})
    t_cur += dur
# gentle smile/cheek underlay, smooth, cap
body_w += morph_row(smile=0.18, cheek_raise=0.12)[None,:]
for _ in range(2):
    body_w = 0.25*np.roll(body_w,1,0)+0.5*body_w+0.25*np.roll(body_w,-1,0)
body_w = np.clip(body_w,0,1)
write_clip('talk_morphs_r5', frames, talk_static, body_w=body_w,
           blink_w=blink_weights(N_talk,[0.5,1.7,2.9]), loop=True,
           extras={'frames':N_talk+1,'fps':FPS,'loop':True,'derived_from':'talk_gesture_r4',
                   'description':'Round5 talk: talk_gesture_r4 body/jaw/blinks + authored lip/cheek morph syllable stream (amplitude scaled by jaw flap, MBP closures), smile underlay. Timing is procedural, not lip-sync to audio.'})

# ---------------- cape shoulder push clips ----------------
PUSH = [0.030,0.024,0.016,0.008,0.003,0.0,0.0,0.0]  # metres +Z world by down-row
def cape_push_clip(src_name):
    src = rig.clip(src_name)
    anim = copy.deepcopy(src)
    anim['name'] = src_name.replace('_r4','_r5_capepush')
    times, data = rig.clip_frames(src_name)
    # Spine2 world quaternion per key time
    spine_q = []
    for tm in times:
        w,_ = rig.pose(data, tm); spine_q.append(w[rig.name2idx['Spine2']][1])
    for ch in anim['channels']:
        node = ch['target']['node']
        if node not in CAPE_IDX or ch['target']['path'] != 'translation': continue
        a, b = [int(s) for s in js['nodes'][node]['name'].split('_')[1:]]
        across = 0.55+0.45*math.cos((a-5)/5*math.pi/2)
        push = PUSH[b]*across
        vals = np.array([rig.sample(data,node,'translation',tm) for tm in times])
        if push > 0:
            for ki in range(len(times)):
                vals[ki] = vals[ki] + qrot(qconj(spine_q[ki]), np.array([0,0,push]))
        samp = anim['samplers'][ch['sampler']]
        samp['input'] = append_times(np.array([[tm] for tm in times]))
        samp['output'] = append_accessor(js, binchunk, vals, 'VEC3', 5126)
    anim['extras'] = dict(anim.get('extras') or {})
    anim['extras'].update({'round':'cape-pantera-round5 laneA','derived_from':src_name,
        'description':'Round5 cape shoulder push: cape bone translations offset backward (+Z world) tapered by down-row '
                      f'{PUSH} m x across factor, to reduce upper-cape/body penetration measured in reports/metrics.json. '
                      'All other channels identical to '+src_name+'; original preserved.'})
    js['animations'].append(anim)
    print('added', anim['name'])
    return anim['name']

push_clips = [cape_push_clip(c) for c in
    ['idle_r4','talk_gesture_r4','wave_r4','react_laugh_r4','run_r4','walk_clean_r4',
     'bended up comedic arms and walk - fixed campy_r4','bended up comedic arms and walk_r4']]

save_glb(DST, js, binchunk)
# preservation check: first 27 anims identical, original bin is prefix
js2, bin2 = load_glb(DST)
assert json.dumps(js2['animations'][:27], sort_keys=True) == orig_anims_json
assert bytes(bin2[:orig_bin_len]) == bytes(load_glb(SRC)[1][:orig_bin_len])
report = {'source':SRC,'output':DST,'size_bytes':os.path.getsize(DST),
  'sha256':hashlib.sha256(open(DST,'rb').read()).hexdigest(),
  'animations_total':len(js2['animations']),
  'animations_added':[a['name'] for a in js2['animations'][27:]],
  'round4_clips_preserved_identical':True,'original_binary_prefix_preserved':True,
  'morphs':morph_report,'morph_names':MORPH_NAMES,'tangents':tangent_report,
  'cape_push_m_by_down_row':PUSH,'cape_push_clips':push_clips,
  'viseme_jaw_deg':VISEME_JAW}
json.dump(report, open(OUT+'/reports/build_report.json','w'), indent=1)
print('saved', DST, report['size_bytes'], report['sha256'][:16], 'anims', len(js2['animations']))
