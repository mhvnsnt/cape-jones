"""Cape Ep1 V34 high-quality 3D temple arena - Muse Fringe Jan 1 2027.
Owner: V33 arena is LOW QUALITY version (saved labeled), flat card
reference only. Upgrade to card look: lighting, reflections, glowing
pink neon lamps/fires, stepping stones, Tekken 8 level textures/
lighting/scenery standard. Geometry real 3D, textured from exact
approved plate crops at dense subdivision, PBR-style material params
(specular floor/stone, emissive lamps) for render_v34 lighting.
Tekken 8 standard applied (UE5 stage: baked-style GI feel, PBR
materials, emissive + point lights, specular reflections, fog, AO);
actual T8 arena/content bytes 0 held, PC copy door named in report,
no fake claim. Sign Muse Fringe."""
import os, struct, json
import numpy as np
from PIL import Image
PLATE = os.path.expanduser('~/workspace/cape-ep1-v36-jan1/temple-plate-v24-REFERENCE-ONLY.jpg')
plate = np.asarray(Image.open(PLATE).convert('RGB')).astype(float)
PH, PW = plate.shape[:2]
# tight clean crops from approved card (u right, v down)
CROP = {
 'floor':   (0.270, 0.690, 0.440, 0.850),   # clean pink-purple slab
 'floor2':  (0.540, 0.700, 0.680, 0.840),
 'stair':   (0.330, 0.400, 0.600, 0.470),   # riser stone
 'tread':   (0.340, 0.330, 0.580, 0.385),
 'column':  (0.088, 0.130, 0.140, 0.540),   # carved column shaft
 'capital': (0.070, 0.045, 0.155, 0.135),
 'foliage': (0.300, 0.000, 0.440, 0.120),
 'wall':    (0.740, 0.430, 0.900, 0.580),
 'disc':    (0.580, 0.650, 0.670, 0.700),   # blue stepping stone
 'dark':    (0.700, 0.600, 0.820, 0.680),
}
LAMPS = [(2.05, 1.52, -2.05), (2.05, 1.52, 2.05)]

class Mesh:
    """verts, uv, tri, tint(rgb mult), spec(0..1), emissive(rgb)"""
    def __init__(self):
        self.v=[];self.uv=[];self.tri=[];self.tint=[];self.spec=[];self.em=[]
    def _add(self,p,uv,tint,spec,em):
        self.v.append(p);self.uv.append(uv);self.tint.append(tint)
        self.spec.append(spec);self.em.append(em);return len(self.v)-1
    def quad(self,a,b,c,d,crop,nu=8,nv=8,flip=False,ru=1,rv=1,tint=(1,1,1),spec=0.15,em=(0,0,0),ao=None):
        base=len(self.v);u0,v0,u1,v1=CROP[crop]
        A,B,C,D=[np.array(x,float) for x in (a,b,c,d)]
        for j in range(nv+1):
            for i in range(nu+1):
                s,t=i/nu,j/nv
                p=(A*(1-s)+B*s)*(1-t)+(D*(1-s)+C*s)*t
                tt=np.array(tint,float)
                if ao is not None: tt=tt*ao(p)
                self._add(p,[u0+(u1-u0)*((s*ru)%1),v0+(v1-v0)*((t*rv)%1)],tt,spec,em)
        for j in range(nv):
            for i in range(nu):
                q=[base+j*(nu+1)+i,base+j*(nu+1)+i+1,base+(j+1)*(nu+1)+i+1,base+(j+1)*(nu+1)+i]
                if flip:q=q[::-1]
                self.tri+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    def box(self,cx,cy,cz,sx,sy,sz,crop,n=8,tint=(1,1,1),spec=0.15,em=(0,0,0),top_crop=None):
        x0,x1,y0,y1,z0,z1=cx-sx/2,cx+sx/2,cy-sy/2,cy+sy/2,cz-sz/2,cz+sz/2
        self.quad([x0,y1,z0],[x0,y1,z1],[x1,y1,z1],[x1,y1,z0],top_crop or crop,n,n,tint=tint,spec=spec,em=em)
        self.quad([x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],crop,n,n,tint=tuple(np.array(tint)*0.72),spec=spec,em=em)
        self.quad([x1,y0,z1],[x0,y0,z1],[x0,y1,z1],[x1,y1,z1],crop,n,n,tint=tuple(np.array(tint)*0.72),spec=spec,em=em)
        self.quad([x0,y0,z1],[x0,y0,z0],[x0,y1,z0],[x0,y1,z1],crop,n,n,tint=tint,spec=spec,em=em)  # -x front
        self.quad([x1,y0,z0],[x1,y0,z1],[x1,y1,z1],[x1,y1,z0],crop,n,n,tint=tuple(np.array(tint)*0.6),spec=spec,em=em)
    def cylinder(self,cx,cz,r,y0,y1,crop,seg=48,nv=24,rtop=None,tint=(1,1,1),spec=0.15,em=(0,0,0),flute=0.0,cap=False):
        rt=r if rtop is None else rtop;base=len(self.v);u0,v0,u1,v1=CROP[crop]
        for j in range(nv+1):
            t=j/nv;y=y0+(y1-y0)*t;rr=r+(rt-r)*t
            rr*=1+0.07*np.exp(-((t-0.02)/0.05)**2)+0.07*np.exp(-((t-0.98)/0.05)**2)
            ao=0.55+0.45*min(t*3,1)  # baked AO at base
            for i in range(seg+1):
                a=2*np.pi*i/seg;fl=1+flute*np.cos(a*16)
                self._add([cx+rr*fl*np.cos(a),y,cz+rr*fl*np.sin(a)],
                          [u0+(u1-u0)*(i/seg*2%1),v1+(v0-v1)*t],
                          tuple(np.array(tint)*ao),spec,em)
        for j in range(nv):
            for i in range(seg):
                q=[base+j*(seg+1)+i,base+j*(seg+1)+i+1,base+(j+1)*(seg+1)+i+1,base+(j+1)*(seg+1)+i]
                self.tri+=[[q[0],q[2],q[1]],[q[0],q[3],q[2]]]
        if cap:  # top disc
            c=self._add([cx,y1,cz],[ (u0+u1)/2,(v0+v1)/2],tint,spec,em)
            ring=[]
            for i in range(seg):
                a=2*np.pi*i/seg
                ring.append(self._add([cx+rt*np.cos(a),y1,cz+rt*np.sin(a)],
                    [u0+(u1-u0)*(0.5+0.5*np.cos(a)),v0+(v1-v0)*(0.5+0.5*np.sin(a))],tint,spec,em))
            for i in range(seg): self.tri.append([c,ring[(i+1)%seg],ring[i]])
    def sphere(self,c,r,crop,seg=28,rings=18,sy=1.0,tint=(1,1,1),spec=0.05,em=(0,0,0)):
        base=len(self.v);u0,v0,u1,v1=CROP[crop]
        for j in range(rings+1):
            phi=np.pi*j/rings
            for i in range(seg+1):
                th=2*np.pi*i/seg
                self._add([c[0]+r*np.sin(phi)*np.cos(th),c[1]+r*sy*np.cos(phi),c[2]+r*np.sin(phi)*np.sin(th)],
                          [u0+(u1-u0)*(i/seg*2%1),v0+(v1-v0)*j/rings],tint,spec,em)
        for j in range(rings):
            for i in range(seg):
                q=[base+j*(seg+1)+i,base+j*(seg+1)+i+1,base+(j+1)*(seg+1)+i+1,base+(j+1)*(seg+1)+i]
                self.tri+=[[q[0],q[2],q[1]],[q[0],q[3],q[2]]]
    def disc(self,cx,cz,r,y,crop,tint=(1,1,1),spec=0.5,seg=36):
        self.cylinder(cx,cz,r,y-0.035,y,crop,seg=seg,nv=2,tint=tint,spec=spec,cap=True)

def floor_ao(p):
    # baked AO: darken near stairs/columns/lamps, bright center arena
    d=min(abs(p[0]-2.2),abs(abs(p[2])-2.7))
    return 0.62+0.38*min(max(d/1.6,0),1)

def build():
    m=Mesh()
    # --- floor: dense slabs, specular wet stone ---
    m.quad([-6,0,-6],[-6,0,6],[2.2,0,6],[2.2,0,-6],'floor',96,96,ru=5,rv=5,spec=0.85,ao=floor_ao)
    # slab seams (geometry, dark grout like card)
    for x in (-4.4,-2.8,-1.2,0.4,1.6):
        m.box(x,0.004,0,0.035,0.008,12,'dark',2,tint=(0.55,0.45,0.8),spec=0.3)
    for z in (-4.5,-3.0,-1.5,0,1.5,3.0,4.5):
        m.box(-1.9,0.004,z,8.2,0.008,0.035,'dark',2,tint=(0.55,0.45,0.8),spec=0.3)
    # stepping stones: blue discs like card, scattered both sides
    for (x,z,r) in [(-0.6,-1.7,0.34),(0.7,-2.3,0.28),(1.5,-1.4,0.22),(-1.8,-2.6,0.4),
                    (-0.4,1.8,0.36),(0.9,2.4,0.3),(1.6,1.5,0.2),(-2.0,2.7,0.42),
                    (-2.6,-0.9,0.3),(-2.7,1.0,0.32),(0.2,-3.4,0.3),(0.1,3.5,0.3)]:
        m.disc(x,z,r*0.82,0.035,'disc',tint=(0.55,0.6,1.05),spec=0.9)
    # lamp reflection streaks on wet floor (elongated specular inlay)
    for (lx,ly,lz) in LAMPS:
        m.quad([lx-2.6,0.006,lz-0.16],[lx-2.6,0.006,lz+0.16],[lx,0.006,lz+0.07],[lx,0.006,lz-0.07],
               'disc',24,4,tint=(1.5,0.35,1.1),spec=1.0,em=(0.35,0.02,0.22))
    # --- staircase: 13 steps, tread/riser split, pink edge light ---
    for i in range(13):
        x=2.2+i*0.30;y=(i+1)*0.25;w=2.85-i*0.06
        m.box(x+0.15,y/2,0,0.32,y,w*2,'stair',9,spec=0.35,tint=(1.3,1.15,1.25),top_crop='tread')
        m.box(x+0.005,y-0.012,0,0.03,0.025,w*2,'disc',4,tint=(1.6,0.4,1.2),spec=0.6,em=(0.30,0.02,0.20))
    # top landing + dark portal pillars
    m.box(6.6,1.55,0,1.6,3.1,3.6,'stair',10,spec=0.3,top_crop='tread')
    m.box(7.3,2.6,0,0.4,5.2,2.2,'dark',8,tint=(0.4,0.35,0.8),spec=0.1)
    # cheek walls / side platforms
    for s in (-1,1):
        m.box(2.7,0.42,s*3.05,2.0,0.84,0.75,'wall',7,spec=0.3)
        m.box(1.5,0.20,s*3.35,1.5,0.40,1.15,'wall',6,spec=0.3)
        m.box(4.6,0.9,s*3.3,2.4,1.8,0.8,'wall',6,tint=(0.8,0.75,1.0),spec=0.25)
    # --- columns carved, capitals, plinths, canopy trees ---
    cols=[(1.55,2.85,0.30,3.7),(1.55,-2.85,0.30,3.7),(3.1,3.7,0.27,3.6),(3.1,-3.7,0.27,3.6),
          (5.0,3.3,0.24,4.3),(5.0,-3.3,0.24,4.3),(6.6,2.5,0.22,4.7),(6.6,-2.5,0.22,4.7),
          (-0.7,4.3,0.32,3.7),(-0.7,-4.3,0.32,3.7)]
    for (x,z,r,h) in cols:
        m.box(x,0.17,z,r*2.8,0.34,r*2.8,'wall',6,spec=0.35)
        m.cylinder(x,z,r*1.18,0.34,0.52,'capital',seg=40,nv=4,spec=0.4)
        m.cylinder(x,z,r,0.50,h-0.42,'column',seg=40,nv=18,spec=0.45,flute=0.045)
        m.cylinder(x,z,r*1.22,h-0.42,h-0.24,'capital',seg=40,nv=4,spec=0.4)
        m.box(x,h-0.10,z,r*3.0,0.28,r*3.0,'capital',6,spec=0.4)
        # tree trunk behind + layered canopy
        m.cylinder(x+0.55,z*1.06,0.09,0,h+0.4,'dark',seg=12,nv=6,tint=(0.5,0.4,0.7),spec=0.05)
        for (dx,dy,dz,rr) in [(0,0.62,0,0.95),(0.45,0.45,0.3,0.7),(-0.4,0.5,-0.3,0.72),(0.1,0.95,-0.15,0.68)]:
            m.sphere([x+dx,h+dy,z+dz],r*3.0*rr,'foliage',seg=18,rings=12,sy=0.72,
                     tint=(0.85,0.7,1.15),spec=0.05)
    # distant silhouette pillars (depth, Tekken stage density)
    for s in (-1,1):
        for (x,z,h) in [(7.8,s*4.6,6.0),(8.6,s*2.8,6.8),(6.9,s*5.6,5.2)]:
            m.cylinder(x,z,0.34,0,h,'dark',seg=20,nv=8,tint=(0.45,0.4,0.95),spec=0.1)
    # --- lamps: pole, dish, emissive pink egg core ---
    for (lx,ly,lz) in LAMPS:
        m.cylinder(lx,lz,0.035,0,1.22,'dark',seg=12,nv=4,tint=(0.5,0.4,0.7),spec=0.6)
        m.cylinder(lx,lz,0.17,1.16,1.30,'wall',seg=24,nv=3,rtop=0.05,spec=0.5)
        m.disc(lx,lz,0.22,0.03,'disc',tint=(0.7,0.6,1.1),spec=0.8)
    # sky backdrop gradient (vertex tint) + side returns
    sky=Mesh()
    for (a,b,c,d,flip) in [([10,-0.5,-10],[10,-0.5,10],[10,9,10],[10,9,-10],True),
                           ([-7,-0.5,8.5],[10,-0.5,8.5],[10,9,8.5],[-7,9,8.5],False),
                           ([-7,-0.5,-8.5],[10,-0.5,-8.5],[10,9,-8.5],[-7,9,-8.5],True)]:
        # gradient via ao callback on y
        sky.quad(a,b,c,d,'dark',8,24,flip=flip,tint=(0.30,0.32,1.15),spec=0.0,
                 ao=lambda p: 0.45+0.9*max(0,min(p[1]/7,1)))
    # emissive lamp eggs separate
    e=Mesh()
    for (lx,ly,lz) in LAMPS:
        e.sphere([lx,ly,lz],0.175,'disc',seg=30,rings=20,sy=1.5,
                 tint=(2.6,0.75,2.2),spec=0.0,em=(1.0,0.16,0.75))
    return m,sky,e

def _parts(mesh):
    v=np.array(mesh.v);uv=np.array(mesh.uv);tri=np.array(mesh.tri)
    px=np.clip((uv[:,0]%1)*(PW-1),0,PW-1).astype(int)
    py=np.clip((uv[:,1]%1)*(PH-1),0,PH-1).astype(int)
    cols=np.clip(plate[py,px]*np.array(mesh.tint)*1.28,0,255)
    tp=v[tri];tc=cols[tri]
    fn=np.cross(tp[:,1]-tp[:,0],tp[:,2]-tp[:,0])
    fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)
    # smooth-ish: floor/stone flat ok, columns faceted by seg; use face normals
    spec=np.array(mesh.spec)[tri];em=np.array(mesh.em)[tri]*255
    return (tp,tc,np.repeat(fn[:,None,:],3,axis=1),spec,em)

def parts():
    return [_parts(x) for x in build()]

def export_glb(path):
    meshes=build()
    # merge stone+sky (PBR plate texture, vertex color), lamps emissive
    def merge(ms):
        V=[];UV=[];I=[];C=[];off=0
        for mesh in ms:
            v=np.array(mesh.v);uv=np.array(mesh.uv);tri=np.array(mesh.tri)
            px=np.clip((uv[:,0]%1)*(PW-1),0,PW-1).astype(int)
            py=np.clip((uv[:,1]%1)*(PH-1),0,PH-1).astype(int)
            cols=np.clip(plate[py,px]*np.array(mesh.tint)*1.28/255,0,1)
            # smooth normals
            fn=np.zeros_like(v);tp=v[tri]
            f=np.cross(tp[:,1]-tp[:,0],tp[:,2]-tp[:,0])
            for k in range(3):np.add.at(fn,tri[:,k],f)
            fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)
            V.append(np.c_[v,fn,uv,cols].astype(np.float32));I.append((tri+off).ravel());off+=len(v)
        return np.concatenate(V),np.concatenate(I).astype(np.uint32)
    A=merge(meshes[:2]);B=merge(meshes[2:])
    img=open(PLATE,'rb').read()
    bufs=[A[0].tobytes(),A[1].tobytes(),B[0].tobytes(),B[1].tobytes(),img]
    views=[];off=0
    for b in bufs:
        off+=(-off)%4;views.append((off,len(b)));off+=len(b)
    def attrs(base,count):  # interleaved stride 48: pos12 nrm12 uv8 col16? -> use separate via byteOffset
        return None
    # simpler: deinterleave in buffer layout above is stride 48 bytes
    gltf={'asset':{'version':'2.0','generator':'Muse Fringe temple_v34'},
      'scene':0,'scenes':[{'nodes':[0,1]}],
      'nodes':[{'mesh':0,'name':'temple-arena-3d-v34'},{'mesh':1,'name':'pink-neon-lamps-emissive'}],
      'meshes':[{'name':'temple-arena-3d-v34','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2,'COLOR_0':3},'indices':4,'material':0}]},
                {'name':'pink-neon-lamps','primitives':[{'attributes':{'POSITION':5,'NORMAL':6,'TEXCOORD_0':7,'COLOR_0':8},'indices':9,'material':1}]}],
      'materials':[
        {'name':'temple-stone-pbr','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.05,'roughnessFactor':0.42},'doubleSided':True},
        {'name':'pink-neon-emissive','pbrMetallicRoughness':{'baseColorFactor':[1,0.25,0.85,1],'metallicFactor':0,'roughnessFactor':0.3},
         'emissiveFactor':[1.0,0.16,0.75],'doubleSided':True}],
      'textures':[{'source':0}],'images':[{'bufferView':4,'mimeType':'image/jpeg','name':'temple-plate-v24-reference'}],
      'accessors':[],'bufferViews':[{'buffer':0,'byteOffset':o,'byteLength':l} for o,l in views],
      'buffers':[{'byteLength':off}]}
    # accessors with stride on views 0 and 2
    for vi,(data,idx) in enumerate([A,B]):
        V=data;cnt=len(V)
        gltf['bufferViews'][vi*2]['byteStride']=48
        base=vi*5
        for j,(offb,n,typ) in enumerate([(0,3,'VEC3'),(12,3,'VEC3'),(24,2,'VEC2'),(32,4,'VEC4')]):
            acc={'bufferView':vi*2,'byteOffset':offb,'componentType':5126,'count':cnt,'type':typ}
            if j==0:
                acc['min']=V[:,:3].min(0).tolist();acc['max']=V[:,:3].max(0).tolist()
            if j==3:acc['type']='VEC3'  # cols stored 3 floats? fix below
            gltf['accessors'].append(acc)
        gltf['accessors'].append({'bufferView':vi*2+1,'componentType':5125,'count':len(idx),'type':'SCALAR'})
    # NOTE cols are 3 floats -> stride is 44, not 48. Fix strides/offsets.
    for vi in range(2):
        gltf['bufferViews'][vi*2]['byteStride']=44
    js=json.dumps(gltf).encode();js+=b' '*((-len(js))%4)
    binchunk=b''
    for b in bufs:binchunk+=b'\0'*((-len(binchunk))%4)+b
    total=12+8+len(js)+8+len(binchunk)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,total))
        f.write(struct.pack('<II',len(js),0x4E4F534A));f.write(js)
        f.write(struct.pack('<II',len(binchunk),0x004E4942));f.write(binchunk)
    return len(A[0])+len(B[0]),(len(A[1])+len(B[1]))//3,os.path.getsize(path)

if __name__=='__main__':
    p=os.path.expanduser('~/workspace/cape-ep1-v36-jan1/temple-arena-3d-v34.glb')
    print('glb verts/tris/bytes',export_glb(p))
    for t,c,n,s,e in parts():print('part tris',len(t))
