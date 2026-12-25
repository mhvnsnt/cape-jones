"""Build round8 GLB from solution.npz: shared + correctives + basis targets,
reskin JOINTS/WEIGHTS, per-frame cape weights channels. Append-only binary."""
import sys, os, json, hashlib, copy, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/cape/scripts')
from core8 import OUT, FINAL, CLIPS
from glb_lib import load_glb, save_glb, accessor, append_accessor
import numpy as np

DST=OUT+'/cape-jones-tripo-rigged-round8.glb'
sol=np.load(OUT+'/reports/solution.npz')
meta=json.load(open(OUT+'/reports/solution_meta.json'))['meta']
shared=sol['shared']
# corrective order deterministic from meta/PLAN order in solution keys
corr_keys=sorted([k[6:] for k in sol.files if k.startswith('corr__')],
                 key=lambda k:(k.split('__ph')[0],k))
basis_h=sol['basis_hunched']; basis_u=sol['basis_upright']
target_names=['cape_drape_collision']+[f'cape_corr_{k}_r8' for k in corr_keys]\
    +[f'cape_basis_h{i:02d}_r8' for i in range(len(basis_h))]\
    +[f'cape_basis_u{i:02d}_r8' for i in range(len(basis_u))]
deltas=[shared]+[sol['corr__'+k] for k in corr_keys]+list(basis_h)+list(basis_u)
print('targets',len(target_names),target_names,flush=True)

js,binchunk=load_glb(FINAL)
orig_bin_len=len(binchunk); orig_anims=copy.deepcopy(js['animations'])
orig_meshes=copy.deepcopy(js['meshes'])
CAPE_NODE=[i for i,n in enumerate(js['nodes']) if n.get('name')=='CapeJones_Cape'][0]
def prim(mi): return js['meshes'][mi]['primitives'][0]
cpos=accessor(js,binchunk,prim(1)['attributes']['POSITION']).astype(float)
cnor=accessor(js,binchunk,prim(1)['attributes']['NORMAL']).astype(float)
cidx=accessor(js,binchunk,prim(1)['indices']).astype(int).reshape(-1,3)

def vertex_normals(p,idx):
    n=np.zeros_like(p)
    fn=np.cross(p[idx[:,1]]-p[idx[:,0]],p[idx[:,2]]-p[idx[:,0]])
    for c in range(3): np.add.at(n,idx[:,c],fn)
    ln=np.linalg.norm(n,axis=1,keepdims=True); ln[ln==0]=1
    return n/ln
base_nor=vertex_normals(cpos+shared,cidx)
def append_sparse(data,indices,count):
    vals=data.astype('<f4'); inds=indices.astype('<u4')
    while len(binchunk)%4: binchunk.append(0)
    off_i=len(binchunk); binchunk.extend(inds.tobytes())
    js['bufferViews'].append({'buffer':0,'byteOffset':off_i,'byteLength':len(inds.tobytes())})
    bv_i=len(js['bufferViews'])-1
    while len(binchunk)%4: binchunk.append(0)
    off_v=len(binchunk); binchunk.extend(vals.tobytes())
    js['bufferViews'].append({'buffer':0,'byteOffset':off_v,'byteLength':len(vals.tobytes())})
    bv_v=len(js['bufferViews'])-1
    js['accessors'].append({'componentType':5126,'count':count,'type':'VEC3',
        'min':np.minimum(data.min(0),0).tolist(),'max':np.maximum(data.max(0),0).tolist(),
        'sparse':{'count':len(indices),'indices':{'bufferView':bv_i,'componentType':5125},
                  'values':{'bufferView':bv_v}}})
    js['buffers'][0]['byteLength']=len(binchunk)
    return len(js['accessors'])-1

targets=[]
for ti,d in enumerate(deltas):
    sel=np.where(np.linalg.norm(d,axis=1)>1e-4)[0]
    if ti==0:
        nd=vertex_normals(cpos+d,cidx)-cnor
    else:
        nd=vertex_normals(cpos+shared+d,cidx)-base_nor
    targets.append({'POSITION':append_sparse(d[sel],sel,len(cpos)),
                    'NORMAL':append_sparse(nd[sel],sel,len(cpos))})
    print('target',target_names[ti],'sparse verts',len(sel),flush=True)
prim(1)['targets']=targets
js['meshes'][1]['extras']={'targetNames':target_names}
js['meshes'][1]['weights']=[0.0]*len(target_names)

# reskin JOINTS/WEIGHTS (reskin 0.5 cache)
z=np.load(OUT+'/reports/reskin_0.5_0.1_0.3_1.12_1.3.npz')
J,W=z['J'],z['W']
old_j=prim(1)['attributes']['JOINTS_0']; old_w=prim(1)['attributes']['WEIGHTS_0']
print('old joints accessor',js['accessors'][old_j],'weights',js['accessors'][old_w])
# JOINTS component type preserve (5123 ushort expected)
jct=js['accessors'][old_j]['componentType']
if jct==5123:
    raw=J.astype('<u2').tobytes()
    while len(binchunk)%4: binchunk.append(0)
    off=len(binchunk); binchunk.extend(raw)
    js['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(raw)})
    js['accessors'].append({'bufferView':len(js['bufferViews'])-1,'componentType':5123,
                            'count':len(J),'type':'VEC4'})
    prim(1)['attributes']['JOINTS_0']=len(js['accessors'])-1
else:
    prim(1)['attributes']['JOINTS_0']=append_accessor(js,binchunk,J.astype(np.uint32),'VEC4',5125)
prim(1)['attributes']['WEIGHTS_0']=append_accessor(js,binchunk,W.astype(np.float32),'VEC4',5126)

# weights channels
corr_index={k:1+i for i,k in enumerate(corr_keys)}
basis_offset={'hunched':1+len(corr_keys),'upright':1+len(corr_keys)+len(basis_h)}
# clip -> (meta key, corr keys list or single, basis family)
REUSE={'talk_gesture_r7':'talk_gesture_r6_clothsim','run_r7':'run_r6_clothsim',
       'walk_default_r6_hunched_option':'walk_default_r6',
       'idle_default_r6_hunched_option':'idle_default_r6',
       'campy walk_hunched_option':'campy walk'}
def weights_rows(clip):
    src=REUSE.get(clip,clip); mk=src.replace(' ','_')
    m=meta[mk]; phases=m['phases']; centers=m['centers']; fi=m['frame_fi']
    bw=sol['bw__'+mk]  # frames x K
    rows=[]; times=[]
    for k in range(len(fi)):
        row=np.zeros(len(target_names)); row[0]=1.0
        if phases==1:
            row[corr_index[mk]]=1.0
        else:
            if k<=centers[0]: row[corr_index[f'{mk}__ph0']]=1.0
            elif k>=centers[-1]: row[corr_index[f'{mk}__ph{phases-1}']]=1.0
            else:
                for ph in range(phases-1):
                    if centers[ph]<=k<=centers[ph+1]:
                        f=(k-centers[ph])/(centers[ph+1]-centers[ph])
                        row[corr_index[f'{mk}__ph{ph}']]=1-f
                        row[corr_index[f'{mk}__ph{ph+1}']]=f
        off=basis_offset[m['basis_family']]
        row[off:off+len(bw[k])]=bw[k]
        rows.append(row); times.append(fi[k]/30.0)
    return np.array(times),np.array(rows)

changed=[]
for anim in js['animations']:
    clip=anim['name']
    src=REUSE.get(clip,clip)
    if src.replace(' ','_') not in meta: continue
    times,rows=weights_rows(clip)
    # ensure last key at clip duration for constant-ish hold: append duplicate at dur if needed
    dur=0.0
    for samp in anim['samplers']:
        t=accessor(js,binchunk,samp['input']).flatten(); dur=max(dur,float(t.max()))
    if times[-1]<dur-1e-6:
        times=np.append(times,dur); rows=np.vstack([rows,rows[-1]])
    if times[0]>0:
        times=np.insert(times,0,0.0); rows=np.vstack([rows[0],rows])
    in_acc=append_accessor(js,binchunk,times.reshape(-1,1),'SCALAR',5126,minmax=True)
    out_acc=append_accessor(js,binchunk,rows.reshape(-1,1),'SCALAR',5126)
    existing=[c for c in anim['channels']
              if c['target'].get('node')==CAPE_NODE and c['target']['path']=='weights']
    if existing:
        samp=anim['samplers'][existing[0]['sampler']]
        samp['input']=in_acc; samp['output']=out_acc; samp['interpolation']='LINEAR'
    else:
        anim['samplers'].append({'input':in_acc,'output':out_acc,'interpolation':'LINEAR'})
        anim['channels'].append({'sampler':len(anim['samplers'])-1,
                                 'target':{'node':CAPE_NODE,'path':'weights'}})
    anim.setdefault('extras',{})['cape_morph_r8']={'shared':1.0,'basis_family':meta[src.replace(' ','_')]['basis_family']}
    changed.append(clip)
print('clips changed',changed,flush=True)
save_glb(DST,js,binchunk)

# verification
js2,bin2=load_glb(DST)
assert bytes(bin2[:orig_bin_len])==bytes(load_glb(FINAL)[1][:orig_bin_len]),'bin prefix changed'
assert len(js2['animations'])==len(orig_anims)
diff=[]
for a_old,a_new in zip(orig_anims,js2['animations']):
    if json.dumps(a_old,sort_keys=True)!=json.dumps(a_new,sort_keys=True): diff.append(a_old['name'])
print('anim diffs',diff)
assert set(diff)==set(changed),(diff,changed)
assert js2['meshes'][0]==orig_meshes[0] and js2['meshes'][2]==orig_meshes[2]
assert js2['meshes'][1]['extras']['targetNames']==target_names
# cape weights sampler lengths valid
for anim in js2['animations']:
    for ch in anim['channels']:
        if ch['target'].get('node')==CAPE_NODE and ch['target']['path']=='weights':
            s=anim['samplers'][ch['sampler']]
            t=accessor(js2,bin2,s['input']).flatten(); v=accessor(js2,bin2,s['output']).flatten()
            assert len(v)==len(t)*len(target_names),(anim['name'],len(v),len(t))
report={'source':FINAL,'output':DST,'size_bytes':os.path.getsize(DST),
 'sha256':hashlib.sha256(open(DST,'rb').read()).hexdigest(),
 'animations_total':len(js2['animations']),'clips_changed':changed,
 'targets':target_names,'original_binary_prefix_preserved':True,
 'reskin':'Spine2->shoulder helper fmax0.5 |x|0.10-0.30 y1.12-1.30'}
json.dump(report,open(OUT+'/reports/build_report.json','w'),indent=1)
print(json.dumps(report,indent=1))
