"""Build residual-fix GLB in place (same path). Base = pre-residual round8 GLB
(r7 source swept Dec19; body/bind identical, cape already reskin0.5).
Replaces cape morph targets + cape weights channels, then compacts binary
(drops orphaned accessors/bufferViews from replaced data)."""
import sys, os, json, hashlib, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import OUT
from glb_lib import load_glb, save_glb, accessor, append_accessor
import numpy as np

SRC=OUT+'/reports/backup_pre_residual/cape-jones-tripo-rigged-round8-pre-residual.glb'
DST=OUT+'/cape-jones-tripo-rigged-round8.glb'
sol=np.load(OUT+'/reports/solution.npz')
meta=json.load(open(OUT+'/reports/solution_meta.json'))['meta']
shared=sol['shared']
corr_keys=sorted([k[6:] for k in sol.files if k.startswith('corr__')],
                 key=lambda k:(k.split('__ph')[0],k))
basis_h=sol['basis_hunched']; basis_u=sol['basis_upright']
target_names=['cape_drape_collision']+[f'cape_corr_{k}_r8' for k in corr_keys]\
    +[f'cape_basis_h{i:02d}_r8' for i in range(len(basis_h))]\
    +[f'cape_basis_u{i:02d}_r8' for i in range(len(basis_u))]
deltas=[shared]+[sol['corr__'+k] for k in corr_keys]+list(basis_h)+list(basis_u)
print('targets',len(target_names),flush=True)

js,binchunk=load_glb(SRC)
orig_anims=copy.deepcopy(js['animations']); orig_meshes=copy.deepcopy(js['meshes'])
# hash body/other mesh accessor data for verification
def acc_hash(js_,bin_,i):
    return hashlib.sha256(accessor(js_,bin_,i).tobytes()).hexdigest()
keep_mesh_hash={}
for mi in (0,2,3,4,5,6):
    p=orig_meshes[mi]['primitives'][0]
    for name,i in p['attributes'].items(): keep_mesh_hash[(mi,name)]=acc_hash(js,binchunk,i)
    keep_mesh_hash[(mi,'indices')]=acc_hash(js,binchunk,p['indices'])
    for ti,tg in enumerate(p.get('targets',[])):
        for name,i in tg.items(): keep_mesh_hash[(mi,f'target{ti}{name}')]=acc_hash(js,binchunk,i)
CAPE_NODE=[i for i,n in enumerate(js['nodes']) if n.get('name')=='CapeJones_Cape'][0]
def prim(mi): return js['meshes'][mi]['primitives'][0]
cpos=accessor(js,binchunk,prim(1)['attributes']['POSITION']).astype(float)
cnor=accessor(js,binchunk,prim(1)['attributes']['NORMAL']).astype(float)
cidx=accessor(js,binchunk,prim(1)['indices']).astype(int).reshape(-1,3)
cape_bind_hash={name:acc_hash(js,binchunk,prim(1)['attributes'][name])
                for name in ('POSITION','NORMAL','TEXCOORD_0')}
cape_bind_hash['indices']=acc_hash(js,binchunk,prim(1)['indices'])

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
    if ti==0: nd=vertex_normals(cpos+d,cidx)-cnor
    else: nd=vertex_normals(cpos+shared+d,cidx)-base_nor
    targets.append({'POSITION':append_sparse(d[sel],sel,len(cpos)),
                    'NORMAL':append_sparse(nd[sel],sel,len(cpos))})
    print('target',target_names[ti],'sparse verts',len(sel),flush=True)
prim(1)['targets']=targets
js['meshes'][1]['extras']={'targetNames':target_names}
js['meshes'][1]['weights']=[0.0]*len(target_names)

# verify cape JOINTS/WEIGHTS already equal reskin0.5 cache; replace if not
z=np.load(OUT+'/reports/reskin_0.5_0.1_0.3_1.12_1.3.npz'); J,W=z['J'],z['W']
curJ=accessor(js,binchunk,prim(1)['attributes']['JOINTS_0']).astype(int)
curW=accessor(js,binchunk,prim(1)['attributes']['WEIGHTS_0']).astype(float)
print('reskin already applied:',np.array_equal(curJ,J),np.allclose(curW,W,atol=1e-6),flush=True)
if not (np.array_equal(curJ,J) and np.allclose(curW,W,atol=1e-6)):
    prim(1)['attributes']['JOINTS_0']=append_accessor(js,binchunk,J.astype(np.uint16),'VEC4',5123)
    prim(1)['attributes']['WEIGHTS_0']=append_accessor(js,binchunk,W.astype(np.float32),'VEC4',5126)

corr_index={k:1+i for i,k in enumerate(corr_keys)}
basis_offset={'hunched':1+len(corr_keys),'upright':1+len(corr_keys)+len(basis_h)}
REUSE={'talk_gesture_r7':'talk_gesture_r6_clothsim','run_r7':'run_r6_clothsim',
       'walk_default_r6_hunched_option':'walk_default_r6',
       'idle_default_r6_hunched_option':'idle_default_r6',
       'campy walk_hunched_option':'campy walk'}
def weights_rows(clip):
    src=REUSE.get(clip,clip); mk=src.replace(' ','_')
    m=meta[mk]; phases=m['phases']; centers=m['centers']; fi=m['frame_fi']
    bw=sol['bw__'+mk]; rows=[]; times=[]
    for k in range(len(fi)):
        row=np.zeros(len(target_names)); row[0]=1.0
        if phases==1: row[corr_index[mk]]=1.0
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
    clip=anim['name']; src=REUSE.get(clip,clip)
    if src.replace(' ','_') not in meta: continue
    times,rows=weights_rows(clip)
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
    anim.setdefault('extras',{})['cape_morph_r8']={'shared':1.0,
        'basis_family':meta[src.replace(' ','_')]['basis_family'],'residual_refine':True}
    changed.append(clip)
print('clips changed',changed,flush=True)

# ---- compaction: drop unreferenced accessors / bufferViews ----
ref_acc=set()
for m in js['meshes']:
    for p in m['primitives']:
        ref_acc.update(p['attributes'].values())
        if 'indices' in p: ref_acc.add(p['indices'])
        for tg in p.get('targets',[]): ref_acc.update(tg.values())
for s in js.get('skins',[]):
    if 'inverseBindMatrices' in s: ref_acc.add(s['inverseBindMatrices'])
for a in js['animations']:
    for s in a['samplers']: ref_acc.add(s['input']); ref_acc.add(s['output'])
acc_remap={old:new for new,old in enumerate(sorted(ref_acc))}
ref_bv=set()
for old in ref_acc:
    a=js['accessors'][old]
    if 'bufferView' in a: ref_bv.add(a['bufferView'])
    if 'sparse' in a:
        ref_bv.add(a['sparse']['indices']['bufferView'])
        ref_bv.add(a['sparse']['values']['bufferView'])
for im in js.get('images',[]):
    if 'bufferView' in im: ref_bv.add(im['bufferView'])
bv_remap={old:new for new,old in enumerate(sorted(ref_bv))}
new_bin=bytearray(); new_bvs=[]
for old in sorted(ref_bv):
    bv=copy.deepcopy(js['bufferViews'][old])
    off=bv.get('byteOffset',0); data=bytes(binchunk[off:off+bv['byteLength']])
    while len(new_bin)%4: new_bin.append(0)
    bv['byteOffset']=len(new_bin); new_bin.extend(data); new_bvs.append(bv)
new_accs=[]
for old in sorted(ref_acc):
    a=copy.deepcopy(js['accessors'][old])
    if 'bufferView' in a: a['bufferView']=bv_remap[a['bufferView']]
    if 'sparse' in a:
        a['sparse']['indices']['bufferView']=bv_remap[a['sparse']['indices']['bufferView']]
        a['sparse']['values']['bufferView']=bv_remap[a['sparse']['values']['bufferView']]
    new_accs.append(a)
for m in js['meshes']:
    for p in m['primitives']:
        p['attributes']={k:acc_remap[v] for k,v in p['attributes'].items()}
        if 'indices' in p: p['indices']=acc_remap[p['indices']]
        if 'targets' in p:
            p['targets']=[{k:acc_remap[v] for k,v in tg.items()} for tg in p['targets']]
for s in js.get('skins',[]):
    if 'inverseBindMatrices' in s: s['inverseBindMatrices']=acc_remap[s['inverseBindMatrices']]
for a in js['animations']:
    for s in a['samplers']:
        s['input']=acc_remap[s['input']]; s['output']=acc_remap[s['output']]
for im in js.get('images',[]):
    if 'bufferView' in im: im['bufferView']=bv_remap[im['bufferView']]
print(f"compaction accessors {len(js['accessors'])}->{len(new_accs)} "
      f"bufferViews {len(js['bufferViews'])}->{len(new_bvs)} bin {len(binchunk)}->{len(new_bin)}",flush=True)
js['accessors']=new_accs; js['bufferViews']=new_bvs; binchunk=new_bin
save_glb(DST,js,binchunk)

# ---- verification ----
js2,bin2=load_glb(DST)
assert len(js2['animations'])==len(orig_anims)
assert js2['meshes'][1]['extras']['targetNames']==target_names
for (mi,name),h in keep_mesh_hash.items():
    p=js2['meshes'][mi]['primitives'][0]
    if name=='indices': i=p['indices']
    elif name.startswith('target'):
        ti=int(name[6:name.index('POSITION')]) if 'POSITION' in name else int(name[6:name.index('NORMAL')])
        i=p['targets'][ti]['POSITION' if 'POSITION' in name else 'NORMAL']
    else: i=p['attributes'][name]
    assert acc_hash(js2,bin2,i)==h,(mi,name)
p1=js2['meshes'][1]['primitives'][0]
for name,h in cape_bind_hash.items():
    i=p1['indices'] if name=='indices' else p1['attributes'][name]
    assert acc_hash(js2,bin2,i)==h,('cape',name)
assert np.array_equal(accessor(js2,bin2,p1['attributes']['JOINTS_0']).astype(int),J)
assert np.allclose(accessor(js2,bin2,p1['attributes']['WEIGHTS_0']).astype(float),W,atol=1e-6)
for anim in js2['animations']:
    for ch in anim['channels']:
        if ch['target'].get('node')==CAPE_NODE and ch['target']['path']=='weights':
            s=anim['samplers'][ch['sampler']]
            t=accessor(js2,bin2,s['input']).flatten(); v=accessor(js2,bin2,s['output']).flatten()
            assert len(v)==len(t)*len(target_names),(anim['name'],len(v),len(t))
report={'source':SRC,'output':DST,'size_bytes':os.path.getsize(DST),
 'sha256':hashlib.sha256(open(DST,'rb').read()).hexdigest(),
 'animations_total':len(js2['animations']),'clips_changed':changed,
 'targets':target_names,'original_binary_prefix_preserved':False,
 'note':'r7 source swept; rebuilt from pre-residual r8 GLB, binary compacted, body/other mesh + cape bind data hash-verified identical',
 'reskin':'Spine2->shoulder helper fmax0.5 |x|0.10-0.30 y1.12-1.30'}
json.dump(report,open(OUT+'/reports/build_report.json','w'),indent=1)
print(json.dumps({k:v for k,v in report.items() if k!='targets'},indent=1))
print('targets',len(target_names))
