"""Real 3D temple arena replica - Muse Fringe Jan 1 2027.
Owner: flat card does not look good with moving fight/changing camera;
build high-quality 3D replica, flat card saved reference only.
Geometry is real 3D (floor, 14-step staircase, fluted columns with
capitals/bases, braziers, back pillars, tree canopy, sky backdrop)
textured from the exact approved plate crops so look/layout match.
Parallax correct from every camera angle. Exports GLB for reuse."""
import os, struct, json
import numpy as np
from PIL import Image
PLATE = os.path.expanduser('~/workspace/cape-ep1-v25-dec27/temple-plate-v24.jpg')
plate = np.asarray(Image.open(PLATE).convert('RGB')).astype(float)
PH, PW = plate.shape[:2]
# crops in plate uv (u right, v down): floor, stair, column, foliage, wall
CROP = {'floor': (0.03, 0.60, 0.97, 0.99), 'stair': (0.28, 0.18, 0.72, 0.58),
        'column': (0.085, 0.10, 0.165, 0.58), 'foliage': (0.0, 0.0, 0.24, 0.13),
        'wall': (0.74, 0.32, 0.92, 0.58), 'sky': (0.18, 0.05, 0.30, 0.35)}

class Mesh:
    def __init__(self): self.v = []; self.uv = []; self.tri = []
    def quad(self, a, b, c, d, crop, nu=8, nv=8, flip=False, ru=1, rv=1):
        """Subdivided quad a-b-c-d (a->b u, a->d v), textured from crop."""
        base = len(self.v); u0, v0, u1, v1 = CROP[crop]
        A, B, C, D = [np.array(x, float) for x in (a, b, c, d)]
        for j in range(nv + 1):
            for i in range(nu + 1):
                s, t = i / nu, j / nv
                p = (A * (1 - s) + B * s) * (1 - t) + (D * (1 - s) + C * s) * t
                self.v.append(p); self.uv.append([u0 + (u1 - u0) * ((s*ru) % 1), v0 + (v1 - v0) * ((t*rv) % 1)])
        for j in range(nv):
            for i in range(nu):
                q = [base + j * (nu + 1) + i, base + j * (nu + 1) + i + 1,
                     base + (j + 1) * (nu + 1) + i + 1, base + (j + 1) * (nu + 1) + i]
                if flip: q = q[::-1]
                self.tri += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    def box(self, cx, cy, cz, sx, sy, sz, crop, n=6):
        x0, x1, y0, y1, z0, z1 = cx - sx/2, cx + sx/2, cy - sy/2, cy + sy/2, cz - sz/2, cz + sz/2
        self.quad([x0,y1,z0],[x0,y1,z1],[x1,y1,z1],[x1,y1,z0], crop, n, n)          # top
        self.quad([x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0], crop, n, n)          # -z
        self.quad([x1,y0,z1],[x0,y0,z1],[x0,y1,z1],[x1,y1,z1], crop, n, n)          # +z
        self.quad([x0,y0,z1],[x0,y0,z0],[x0,y1,z0],[x0,y1,z1], crop, n, n)          # -x front
        self.quad([x1,y0,z0],[x1,y0,z1],[x1,y1,z1],[x1,y1,z0], crop, n, n)          # +x
    def cylinder(self, cx, cz, r, y0, y1, crop, seg=44, nv=22, rtop=None):
        rt = r if rtop is None else rtop
        base = len(self.v); u0, v0, u1, v1 = CROP[crop]
        for j in range(nv + 1):
            t = j / nv; y = y0 + (y1 - y0) * t; rr = r + (rt - r) * t
            # entasis + base/capital flare
            rr *= 1 + 0.10 * np.exp(-((t - 0.02) / 0.05) ** 2) + 0.10 * np.exp(-((t - 0.98) / 0.05) ** 2)
            for i in range(seg + 1):
                a = 2 * np.pi * i / seg
                flute = 1 + 0.035 * np.cos(a * 14)
                self.v.append([cx + rr * flute * np.cos(a), y, cz + rr * flute * np.sin(a)])
                self.uv.append([u0 + (u1 - u0) * (i / seg), v1 + (v0 - v1) * t])
        for j in range(nv):
            for i in range(seg):
                q = [base + j*(seg+1)+i, base + j*(seg+1)+i+1, base + (j+1)*(seg+1)+i+1, base + (j+1)*(seg+1)+i]
                self.tri += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]
    def sphere(self, c, r, crop, seg=20, rings=12, sy=1.0):
        base = len(self.v); u0, v0, u1, v1 = CROP[crop]
        for j in range(rings + 1):
            phi = np.pi * j / rings
            for i in range(seg + 1):
                th = 2 * np.pi * i / seg
                self.v.append([c[0] + r*np.sin(phi)*np.cos(th), c[1] + r*sy*np.cos(phi),
                               c[2] + r*np.sin(phi)*np.sin(th)])
                self.uv.append([u0 + (u1-u0)*i/seg, v0 + (v1-v0)*j/rings])
        for j in range(rings):
            for i in range(seg):
                q = [base+j*(seg+1)+i, base+j*(seg+1)+i+1, base+(j+1)*(seg+1)+i+1, base+(j+1)*(seg+1)+i]
                self.tri += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]

def build():
    m = Mesh()
    # floor arena (fighters at origin, temple +x)
    m.quad([-6,0,-6],[-6,0,6],[3.4,0,6],[3.4,0,-6], 'floor', 150, 150, ru=3, rv=3)
    # staircase 14 steps narrowing, x 3.4 -> 7.6, top y 3.36
    for i in range(14):
        x = 3.4 + i * 0.30; y = (i + 1) * 0.24; w = 2.75 - i * 0.055
        m.box(x + 0.15, y / 2, 0, 0.32, y, w * 2, 'stair', 14)
    # stair cheek walls + side platforms
    for s in (-1, 1):
        m.box(3.9, 0.45, s * 3.05, 2.2, 0.9, 0.7, 'wall', 8)
        m.box(2.6, 0.22, s * 3.3, 1.4, 0.44, 1.1, 'wall', 6)
    # columns: front pair + mid pair + back pillars, both sides
    for (x, z, r, h) in [(2.0,3.15,0.30,3.6),(2.0,-3.15,0.30,3.6),
                         (3.6,3.9,0.27,3.5),(3.6,-3.9,0.27,3.5),
                         (5.6,3.6,0.24,4.2),(5.6,-3.6,0.24,4.2),
                         (7.2,2.6,0.22,4.6),(7.2,-2.6,0.22,4.6),
                         (0.2,4.6,0.30,3.6),(0.2,-4.6,0.30,3.6)]:
        m.box(x, 0.18, z, r*2.7, 0.36, r*2.7, 'wall', 4)          # plinth
        m.cylinder(x, z, r, 0.34, h - 0.28, 'column')
        m.box(x, h - 0.14, z, r*2.9, 0.28, r*2.9, 'column', 4)    # capital
        m.sphere([x, h + 0.55, z], r * 3.1, 'foliage', sy=0.72)   # tree canopy
    # braziers glowing pink eggs on poles (plate lamps)
    for s in (-1, 1):
        m.cylinder(2.35, s * 2.15, 0.035, 0, 1.25, 'wall', seg=10, nv=4)
        m.cylinder(2.35, s * 2.15, 0.16, 1.18, 1.30, 'wall', seg=16, nv=2, rtop=0.05)
    # sky backdrop + side returns
    m.quad([9.5,-0.5,-9],[9.5,-0.5,9],[9.5,8,9],[9.5,8,-9], 'sky', 16, 16, flip=True)
    for s in (-1, 1):
        m.quad([-6,-0.5,s*7.5],[9.5,-0.5,s*7.5],[9.5,8,s*7.5],[-6,8,s*7.5], 'sky', 16, 8,
               flip=(s > 0))
    v = np.array(m.v); uv = np.array(m.uv); tri = np.array(m.tri)
    # vertex colors from plate texture
    px = np.clip((uv[:,0] % 1) * (PW-1), 0, PW-1).astype(int)
    py = np.clip((uv[:,1] % 1) * (PH-1), 0, PH-1).astype(int)
    cols = np.clip(plate[py, px] * 1.55 + 18, 0, 255)
    # brazier eggs separate emissive-bright part
    e = Mesh()
    for s in (-1, 1): e.sphere([2.35, 1.52, s*2.15], 0.17, 'sky', seg=18, rings=12, sy=1.45)
    ev = np.array(e.v); etri = np.array(e.tri)
    ecol = np.tile(np.array([255., 70, 190]), (len(ev), 1))
    return (v, uv, tri, cols), (ev, np.array(e.uv), etri, ecol)

def parts():
    out = []
    for v, uv, tri, cols in build():
        tp = v[tri]; tc = cols[tri]
        fn = np.cross(tp[:,1]-tp[:,0], tp[:,2]-tp[:,0])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        out.append((tp, tc, np.repeat(fn[:,None,:], 3, axis=1)))
    return out

def export_glb(path):
    (v, uv, tri, cols), (ev, euv, etri, ecol) = build()
    V = np.concatenate([v, ev]).astype(np.float32)
    UV = np.concatenate([uv, euv]).astype(np.float32)
    I = np.concatenate([tri, etri + len(v)]).ravel().astype(np.uint32)
    fn = np.zeros_like(V)
    tp = V[tri] if False else None
    img = open(PLATE, 'rb').read()
    bufs = [V.tobytes(), UV.tobytes(), I.tobytes(), img]
    views, off = [], 0
    for b in bufs:
        pad = (-off) % 4; off += pad
        views.append((off, len(b))); off += len(b)
    gltf = {'asset': {'version': '2.0', 'generator': 'Muse Fringe temple3d'},
      'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'temple-arena-3d'}],
      'meshes': [{'name': 'temple-arena-3d', 'primitives': [{'attributes': {'POSITION': 0, 'TEXCOORD_0': 1}, 'indices': 2, 'material': 0}]}],
      'materials': [{'name': 'temple-plate-texture', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 0.9}, 'doubleSided': True}],
      'textures': [{'source': 0}], 'images': [{'bufferView': 3, 'mimeType': 'image/jpeg', 'name': 'temple-plate-v24-reference'}],
      'accessors': [
        {'bufferView': 0, 'componentType': 5126, 'count': len(V), 'type': 'VEC3',
         'min': V.min(0).tolist(), 'max': V.max(0).tolist()},
        {'bufferView': 1, 'componentType': 5126, 'count': len(UV), 'type': 'VEC2'},
        {'bufferView': 2, 'componentType': 5125, 'count': len(I), 'type': 'SCALAR'}],
      'bufferViews': [{'buffer': 0, 'byteOffset': o, 'byteLength': l} for o, l in views],
      'buffers': [{'byteLength': off}]}
    js = json.dumps(gltf).encode(); js += b' ' * ((-len(js)) % 4)
    binchunk = b''
    for b in bufs:
        binchunk += b'\0' * ((-len(binchunk)) % 4) + b
    total = 12 + 8 + len(js) + 8 + len(binchunk)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binchunk), 0x004E4942)); f.write(binchunk)
    return len(V), len(I) // 3, os.path.getsize(path)

if __name__ == '__main__':
    p = os.path.expanduser('~/workspace/cape-ep1-v33-jan1/temple-arena-3d.glb')
    print('glb verts/tris/bytes', export_glb(p))
