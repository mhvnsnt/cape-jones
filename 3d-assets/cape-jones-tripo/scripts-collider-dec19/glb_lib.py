"""Local glb_lib rebuild (round7 original swept Dec19): load/save/accessor/append."""
import struct, json
import numpy as np

DT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT2':4,'MAT3':9,'MAT4':16}

def load_glb(path):
    d=open(path,'rb').read()
    magic,ver,ln=struct.unpack('<III',d[:12]); assert magic==0x46546C67
    off=12; js=None; binchunk=bytearray()
    while off<ln:
        clen,ct=struct.unpack('<II',d[off:off+8]); off+=8
        chunk=d[off:off+clen]; off+=clen
        if ct==0x4E4F534A: js=json.loads(chunk)
        elif ct==0x004E4942: binchunk=bytearray(chunk)
    return js,binchunk

def save_glb(path,js,binchunk):
    js['buffers'][0]['byteLength']=len(binchunk)
    jb=json.dumps(js).encode()
    while len(jb)%4: jb+=b' '
    bb=bytes(binchunk)
    while len(bb)%4: bb+=b'\x00'
    total=12+8+len(jb)+8+len(bb)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,total))
        f.write(struct.pack('<II',len(jb),0x4E4F534A)); f.write(jb)
        f.write(struct.pack('<II',len(bb),0x004E4942)); f.write(bb)

def accessor(js,binchunk,i):
    a=js['accessors'][i]; ncomp=NC[a['type']]; dt=np.dtype(DT[a['componentType']])
    if 'bufferView' in a:
        bv=js['bufferViews'][a['bufferView']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0)
        stride=bv.get('byteStride')
        if stride and stride!=dt.itemsize*ncomp:
            raw=np.frombuffer(binchunk,dtype=np.uint8,
                              count=stride*(a['count']-1)+dt.itemsize*ncomp,offset=off)
            out=np.lib.stride_tricks.as_strided(raw,shape=(a['count'],ncomp),
                strides=(stride,dt.itemsize)).view(dt).reshape(a['count'],ncomp).copy()
        else:
            out=np.frombuffer(binchunk,dtype=dt,count=a['count']*ncomp,
                              offset=off).reshape(a['count'],ncomp).copy()
    else:
        out=np.zeros((a['count'],ncomp),dtype=dt)
    if a.get('normalized'):
        info=np.iinfo(dt); out=out.astype(np.float64)/max(info.max,1)
        if info.min<0: out=np.maximum(out,-1.0)
    sp=a.get('sparse')
    if sp:
        ibv=js['bufferViews'][sp['indices']['bufferView']]
        idt=np.dtype(DT[sp['indices']['componentType']])
        idx=np.frombuffer(binchunk,dtype=idt,count=sp['count'],
                          offset=ibv.get('byteOffset',0)+sp['indices'].get('byteOffset',0))
        vbv=js['bufferViews'][sp['values']['bufferView']]
        vals=np.frombuffer(binchunk,dtype=dt,count=sp['count']*ncomp,
                           offset=vbv.get('byteOffset',0)+sp['values'].get('byteOffset',0)
                           ).reshape(sp['count'],ncomp)
        out=out.astype(vals.dtype) if out.dtype!=vals.dtype else out
        out[idx]=vals
    return out

def append_accessor(js,binchunk,arr,typ,component_type,minmax=False):
    arr=np.asarray(arr).astype(np.dtype(DT[component_type]))
    raw=arr.tobytes()
    while len(binchunk)%4: binchunk.append(0)
    off=len(binchunk); binchunk.extend(raw)
    js['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(raw)})
    acc={'bufferView':len(js['bufferViews'])-1,'componentType':component_type,
         'count':int(arr.shape[0]),'type':typ}
    if minmax:
        acc['min']=[float(arr.min())]; acc['max']=[float(arr.max())]
    js['accessors'].append(acc)
    js['buffers'][0]['byteLength']=len(binchunk)
    return len(js['accessors'])-1
