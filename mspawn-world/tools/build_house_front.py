# Builds the front of Cape Jones's house and the living room's added decor as two GLBs for the M Spawn world.
# Marq, Dec 18 2026: "We need to build an actual front to his house, a front door, windows, like porch lights,
# stuff around his house, some bushes, stuff like that. And actual inner decor to his house as well."
#   /root/tools/bpyenv/bin/python mspawn-world/tools/build_house_front.py -- <out_dir>
#   writes <out_dir>/house-front.glb and <out_dir>/room-decor.glb
#
# Coordinates in this file are WORLD coordinates (x right, y up, z toward the lot), the same numbers the
# world's yaml uses; W() turns them into Blender's (x, -z, y) so the glTF exporter puts them back.
# The living room (stages/cape-house/living-room.glb) is 7 x 6 m, x -3.5..3.5, z -3..3, 3 m high, open at z = 3.
# The front wall closes z = 3.0..3.16 with a door where he walks out (x 0.45..1.45) and a window each side.
#
# Colors: the room's canon palette only (3d-assets/living-room/SCENE-CANON.md: sofa blue, bone, warm oak,
# coral, rug-trim red, cool silver, remote black, lamp amber, floor brown), plus the lot's own dark greens
# (the dumpster's) for the bushes and the lot's fence charcoal for the roof. No new hues.
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp'
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(1014)

def W(x, y, z): return Vector((x, -z, y))

CANON = {
    'sofa_blue': '#5B84DD', 'bone': '#D1C7B8', 'oak': '#E59964', 'coral': '#F15E57', 'rug_trim': '#9B4C49',
    'silver': '#BDD2D6', 'remote_black': '#0D0D0D', 'lamp': '#FFE996', 'floor_brown': '#735238',
    'concrete': '#8E8A84', 'fence': '#3A3530', 'bush_dark': '#24372B', 'bush': '#2F4A3A',
}
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
_mats = {}
def mat(name, key, rough=0.8, metal=0.0, emit=None, emit_s=1.0, alpha=1.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*lin(CANON[key]), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(CANON[emit]), 1); b.inputs['Emission Strength'].default_value = emit_s
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: m.blend_method = 'BLEND'
    _mats[name] = m; return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear()

class Part:
    """One named mesh object built from pieces (boxes, prisms, spheres) in world coordinates."""
    def __init__(self, name, origin=(0, 0, 0)):
        self.name, self.bm, self.origin, self.mats = name, bmesh.new(), W(*origin), []
    def _mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def _faces(self, verts, faces, m, smooth=False):
        vs = [self.bm.verts.new(v - self.origin) for v in verts]
        for f in faces:
            try: face = self.bm.faces.new([vs[i] for i in f]); face.material_index = self._mi(m); face.smooth = smooth
            except ValueError: pass
        return vs
    def box(self, mn, mx, m, bevel=0.0):
        x0, y0, z0 = mn; x1, y1, z1 = mx
        P = [W(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        # index = xi*4 + yi*2 + zi
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        vs = self._faces(P, F, m)
        if bevel > 0:
            edges = list({e for v in vs for e in v.link_edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect='EDGES')
    def quads(self, verts, faces, m, smooth=False):
        return self._faces([W(*v) for v in verts], faces, m, smooth)
    def cyl(self, c, r, h, m, axis='y', seg=16, cap=True, r2=None):
        r2 = r if r2 is None else r2
        ring = lambda rr, t: [self._axis(c, axis, rr * math.cos(a), rr * math.sin(a), t) for a in [2 * math.pi * i / seg for i in range(seg)]]
        A, B = ring(r, -h / 2), ring(r2, h / 2)
        F = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
        if cap: F += [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
        return self._faces([W(*p) for p in A + B], F, m, smooth=True)
    @staticmethod
    def _axis(c, axis, u, v, t):
        x, y, z = c
        return (x + t, y + u, z + v) if axis == 'x' else (x + u, y + t, z + v) if axis == 'y' else (x + u, y + v, z + t)
    def blob(self, c, r, m, sub=3, rough=0.18, sy=1.0, seed=0.0, freq=3.2, sx=1.0, sz=1.0):
        g = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0)
        for v in g['verts']:
            n = v.co.normalized()
            d = 1 + rough * noise.noise(n * freq + Vector((seed, seed * 1.7, seed * 0.3))) + rough * 0.45 * noise.noise(n * freq * 3.1 + Vector((seed,) * 3))
            p = (c[0] + n.x * r * d * sx, c[1] + n.z * r * d * sy, c[2] + n.y * r * d * sz)   # icosphere z-up -> world y-up
            v.co = W(*p) - self.origin
        fs = {f for v in g['verts'] for f in v.link_faces}
        for f in fs: f.material_index = self._mi(m); f.smooth = True
    def done(self, parent=None):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces); self.bm.normal_update(); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me); ob.location = self.origin
        bpy.context.scene.collection.objects.link(ob)
        if parent: ob.parent = parent; ob.location = self.origin - parent.location
        return ob

def lap_siding(p, x0, x1, y0, y1, z, holes, m, board=0.17, keep_x=None):
    """Lap siding: wedge boards (thick at the bottom edge, thin at the top) on the wall face z, skipping holes
    [(hx0, hx1, hy0, hy1)]. keep_x(y) -> (xmin, xmax) clips each row (for the gable's sloped edges)."""
    y = y0
    while y < y1 - 1e-4:
        yt = min(y + board, y1)
        xa, xb = (x0, x1) if keep_x is None else keep_x(y + (yt - y) * 0.5)
        if xb - xa > 0.02:
            cuts = sorted([(h[0], h[1]) for h in holes if not (yt <= h[2] or y >= h[3])])
            spans, cur = [], xa
            for a, b in cuts:
                if a > cur: spans.append((cur, min(a, xb)))
                cur = max(cur, b)
            if cur < xb: spans.append((cur, xb))
            for a, b in spans:
                if b - a < 0.01: continue
                t0, t1 = 0.026, 0.008          # bottom and top thickness of the board
                V = [(a, y, z), (b, y, z), (b, yt, z), (a, yt, z), (a, y, z + t0), (b, y, z + t0), (b, yt, z + t1), (a, yt, z + t1)]
                p.quads(V, [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], m)
        if yt >= y1 - 1e-4: break
        y = yt - 0.012                         # boards overlap like real lap siding

# =====================================================================================================
reset()
M = dict(
    siding=mat('SidingMat', 'sofa_blue', 0.7), wall_in=mat('WallMat_Front', 'bone', 0.9), trim=mat('TrimMat', 'bone', 0.6),
    door=mat('DoorMat', 'coral', 0.45), oak=mat('OakMat', 'oak', 0.55), metal=mat('MetalMat', 'silver', 0.35, 0.8),
    black=mat('BlackMat', 'remote_black', 0.45, 0.3), lamp=mat('PorchLampMat', 'lamp', 0.3, 0, 'lamp', 6.0),
    glass=mat('WindowGlassMat', 'silver', 0.05, 0.0, None, 1.0, 0.18), roof=mat('RoofMat', 'fence', 0.9),
    concrete=mat('FoundationMat', 'concrete', 0.95), mulch=mat('MulchMat', 'floor_brown', 1.0),
    bush=mat('BushMat', 'bush', 0.85), bush2=mat('BushDarkMat', 'bush_dark', 0.9), pot=mat('PotMat', 'rug_trim', 0.8),
    curtain=mat('CurtainMat', 'coral', 0.95), mat_=mat('DoormatMat', 'rug_trim', 1.0), mat2=mat('DoormatEdgeMat', 'remote_black', 1.0),
)
Z0, Z1, ZS = 3.0, 3.16, 3.16       # wall inner face, outer face, siding face
DOOR = (0.45, 1.45, 0.0, 2.1)
WIN_L = (-2.6, -1.3, 0.95, 2.1)
WIN_R = (2.0, 3.1, 0.95, 2.1)
H, PEAK, XW = 3.0, 4.45, 3.58

# --- wall cores: interior bone face, split so every piece is its own collider box (the door stays open) ---
def wall_piece(name, x0, x1, holes):
    p = Part(name)
    xs = sorted({x0, x1, *[c for h in holes for c in (h[0], h[1]) if x0 < c < x1]})
    for a, b in zip(xs, xs[1:]):
        h = next((h for h in holes if h[0] <= a and b <= h[1]), None)
        if not h: p.box((a, 0, Z0), (b, H, Z1), M['wall_in'])
        else:
            if h[2] > 0: p.box((a, 0, Z0), (b, h[2], Z1), M['wall_in'])
            p.box((a, h[3], Z0), (b, H, Z1), M['wall_in'])
    return p.done()
wall_piece('front_wall_L', -XW, DOOR[0], [WIN_L])
wall_piece('front_wall_R', DOOR[1], XW, [WIN_R])
hdr = Part('front_wall_header'); hdr.box((DOOR[0], DOOR[3], Z0), (DOOR[1], H, Z1), M['wall_in']); hdr.done()

# gable end above the ceiling line: a solid triangle (the attic), then siding on it
gab = Part('gable')
half = lambda y: XW * (PEAK - y) / (PEAK - H)
gab.quads([(-XW, H, Z0), (XW, H, Z0), (0, PEAK, Z0), (-XW, H, Z1), (XW, H, Z1), (0, PEAK, Z1)],
          [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], M['wall_in'])
lap_siding(gab, -XW, XW, H, PEAK - 0.12, ZS, [], M['siding'], keep_x=lambda y: (-half(y) + 0.05, half(y) - 0.05))
# gable vent (louvered, oak) near the peak
for i in range(5):
    gab.box((-0.32, 3.62 + i * 0.075, ZS + 0.02), (0.32, 3.66 + i * 0.075, ZS + 0.06), M['trim'])
gab.box((-0.38, 3.55, ZS + 0.01), (0.38, 3.58, ZS + 0.07), M['trim']); gab.box((-0.38, 4.0, ZS + 0.01), (0.38, 4.03, ZS + 0.07), M['trim'])
gab.done()

# --- lap siding on the wall face ---
sid = Part('front_siding')
lap_siding(sid, -XW, XW, 0.26, H, ZS, [(DOOR[0] - 0.1, DOOR[1] + 0.1, 0, DOOR[3] + 0.12), (WIN_L[0] - 0.1, WIN_L[1] + 0.1, WIN_L[2] - 0.1, WIN_L[3] + 0.12),
                                         (WIN_R[0] - 0.1, WIN_R[1] + 0.1, WIN_R[2] - 0.1, WIN_R[3] + 0.12)], M['siding'])
# corner boards and a frieze board under the eave
for x in (-XW - 0.02, XW - 0.12):
    sid.box((x, 0.2, ZS - 0.01), (x + 0.14, H, ZS + 0.045), M['trim'])
sid.box((-XW - 0.02, H - 0.16, ZS), (XW + 0.02, H + 0.02, ZS + 0.045), M['trim'])
sid.done()

# foundation skirt
fnd = Part('foundation'); fnd.box((-XW - 0.03, 0, Z1), (XW + 0.03, 0.26, Z1 + 0.06), M['concrete']); fnd.done()

# --- roof: two pitched planes from the ridge, overhanging front and sides, with rake boards and fascia ---
roof = Part('roof')
OH, ZB, ZF = 0.32, -3.25, Z1 + 0.42
slope = (PEAK - H) / XW
def roof_plane(sgn):
    xe = sgn * (XW + OH); ye = H - OH * slope
    t = 0.09
    V = [(0, PEAK + 0.06, ZF), (xe, ye, ZF), (xe, ye, ZB), (0, PEAK + 0.06, ZB),
         (0, PEAK + 0.06 + t, ZF), (xe, ye + t, ZF), (xe, ye + t, ZB), (0, PEAK + 0.06 + t, ZB)]
    F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    if sgn < 0: F = [f[::-1] for f in F]
    roof.quads(V, F, M['roof'])
    # shingle courses: thin steps across the slope
    n = 14
    for i in range(1, n):
        f = i / n; x = xe * f; y = PEAK + 0.06 + t + (ye - PEAK - 0.06) * f
        roof.quads([(x, y, ZF + 0.005), (x + sgn * 0.02, y - 0.03 * slope + 0.012, ZF + 0.005), (x + sgn * 0.02, y - 0.03 * slope + 0.012, ZB), (x, y, ZB)],
                   [(0, 1, 2, 3) if sgn > 0 else (3, 2, 1, 0)], M['roof'])
    # rake board along the gable edge (front), bone trim
    rb = 0.16
    roof.quads([(0, PEAK + 0.06, ZF + 0.03), (xe, ye, ZF + 0.03), (xe, ye - rb, ZF + 0.03), (0, PEAK + 0.06 - rb, ZF + 0.03),
                (0, PEAK + 0.06, ZF - 0.03), (xe, ye, ZF - 0.03), (xe, ye - rb, ZF - 0.03), (0, PEAK + 0.06 - rb, ZF - 0.03)],
               [(0, 1, 2, 3) if sgn < 0 else (3, 2, 1, 0), (4, 7, 6, 5) if sgn < 0 else (5, 6, 7, 4), (0, 4, 5, 1), (2, 6, 7, 3)], M['trim'])
    # fascia + gutter + downspout on this side
    roof.box((xe - sgn * 0.0 - 0.03, ye - 0.18, ZB), (xe + 0.03, ye + 0.02, ZF), M['trim'])
    roof.cyl((xe + sgn * 0.07, ye - 0.08, (ZF + ZB) / 2), 0.065, ZF - ZB, M['metal'], axis='z', seg=10)
    dx = sgn * (XW + 0.12)
    roof.cyl((dx, (ye - 0.1) / 2, Z1 + 0.12), 0.04, ye - 0.1, M['metal'], axis='y', seg=10)
    roof.box((dx - 0.05, 0.02, Z1 + 0.12), (dx + 0.05, 0.05, Z1 + 0.42), M['concrete'])     # splash block
roof_plane(-1); roof_plane(1)
# soffit under the front overhang
roof.box((-XW - OH, H - 0.02, Z1), (XW + OH, H, ZF), M['trim'])
roof.done()

# --- door frame, threshold, the door (its own node, hinged on the inside right so it swings into the room) ---
frm = Part('door_frame')
x0, x1, _, yt = DOOR
frm.box((x0 - 0.12, 0, ZS - 0.005), (x0, yt + 0.12, ZS + 0.04), M['trim']); frm.box((x1, 0, ZS - 0.005), (x1 + 0.12, yt + 0.12, ZS + 0.04), M['trim'])
frm.box((x0 - 0.16, yt + 0.12, ZS - 0.005), (x1 + 0.16, yt + 0.22, ZS + 0.06), M['trim'])        # head casing
frm.box((x0 - 0.18, yt + 0.22, ZS - 0.005), (x1 + 0.18, yt + 0.25, ZS + 0.09), M['trim'])        # drip cap
frm.box((x0, 0, Z0), (x0 + 0.03, yt, Z1), M['trim']); frm.box((x1 - 0.03, 0, Z0), (x1, yt, Z1), M['trim']); frm.box((x0, yt - 0.03, Z0), (x1, yt, Z1), M['trim'])
frm.box((x0 - 0.04, 0, Z0 - 0.02), (x1 + 0.04, 0.015, Z1 + 0.05), M['oak'])                       # threshold
frm.done()

hinge = (x1 - 0.03, 0.0, Z0 + 0.06)
dr = Part('front_door', origin=hinge)
dw, dh, dt_ = 0.94, 2.06, 0.045
L, R = hinge[0] - dw, hinge[0]
zf, zb = hinge[2] + dt_ / 2, hinge[2] - dt_ / 2
dr.box((L, 0.02, zb), (R, dh, zf), M['door'], bevel=0.004)
for zz, s in ((zf, 1), (zb, -1)):                       # raised panels both faces: 2 tall, 2 short, a 3-lite window up top
    for (a, b, c, d) in [(L + 0.1, L + 0.43, 0.15, 1.05), (R - 0.43, R - 0.1, 0.15, 1.05), (L + 0.1, L + 0.43, 1.17, 1.5), (R - 0.43, R - 0.1, 1.17, 1.5)]:
        z0_, z1_ = (zz, zz + 0.012) if s > 0 else (zz - 0.012, zz)
        dr.box((a, c, z0_), (b, d, z1_), M['door'], bevel=0.003)
    zo = (zz, zz + 0.016) if s > 0 else (zz - 0.016, zz)
    for i in range(4): dr.box((L + 0.1 + i * 0.237, 1.62, zo[0]), (L + 0.13 + i * 0.237, 1.95, zo[1]), M['trim'])
    dr.box((L + 0.1, 1.62, zo[0]), (R - 0.1, 1.65, zo[1]), M['trim']); dr.box((L + 0.1, 1.92, zo[0]), (R - 0.1, 1.95, zo[1]), M['trim'])
dr.box((L + 0.13, 1.65, zb + 0.01), (R - 0.13, 1.92, zf - 0.01), M['glass'])
for s in (1, -1):                                       # knob + rosette + deadbolt both sides, kick plate outside
    zz = zf + 0.03 if s > 0 else zb - 0.03
    dr.cyl((L + 0.08, 0.98, zz), 0.028, 0.05, M['metal'], axis='z', seg=14)
    dr.cyl((L + 0.08, 0.98, zf + 0.006 if s > 0 else zb - 0.006), 0.035, 0.012, M['metal'], axis='z', seg=14)
    dr.cyl((L + 0.08, 1.16, zf + 0.006 if s > 0 else zb - 0.006), 0.022, 0.014, M['metal'], axis='z', seg=12)
dr.box((L + 0.04, 0.03, zf), (R - 0.04, 0.22, zf + 0.004), M['metal'])
dr.cyl((L + dw / 2, 1.5, zf + 0.004), 0.008, 0.01, M['metal'], axis='z', seg=8)                   # peephole
dr_ob = dr.done()

# --- windows: casing, sill, sash with a 2x2 grid, glass, coral curtains inside ---
def window(tag, wx0, wx1, wy0, wy1):
    p = Part('window_' + tag)
    p.box((wx0 - 0.11, wy0 - 0.04, ZS - 0.005), (wx0, wy1 + 0.11, ZS + 0.035), M['trim']); p.box((wx1, wy0 - 0.04, ZS - 0.005), (wx1 + 0.11, wy1 + 0.11, ZS + 0.035), M['trim'])
    p.box((wx0 - 0.14, wy1 + 0.11, ZS - 0.005), (wx1 + 0.14, wy1 + 0.2, ZS + 0.05), M['trim'])
    p.box((wx0 - 0.16, wy0 - 0.07, Z0 + 0.02), (wx1 + 0.16, wy0, ZS + 0.12), M['trim'])          # sill, sloped out
    p.box((wx0 - 0.1, wy0 - 0.14, ZS), (wx1 + 0.1, wy0 - 0.07, ZS + 0.03), M['trim'])          # apron
    zc = Z0 + 0.08
    p.box((wx0, wy0, Z0), (wx0 + 0.02, wy1, Z1), M['trim']); p.box((wx1 - 0.02, wy0, Z0), (wx1, wy1, Z1), M['trim']); p.box((wx0, wy1 - 0.02, Z0), (wx1, wy1, Z1), M['trim'])
    fr = 0.05
    p.box((wx0, wy0, zc - 0.02), (wx0 + fr, wy1, zc + 0.02), M['trim']); p.box((wx1 - fr, wy0, zc - 0.02), (wx1, wy1, zc + 0.02), M['trim'])
    p.box((wx0, wy0, zc - 0.02), (wx1, wy0 + fr, zc + 0.02), M['trim']); p.box((wx0, wy1 - fr, zc - 0.02), (wx1, wy1, zc + 0.02), M['trim'])
    ym = (wy0 + wy1) / 2; xm = (wx0 + wx1) / 2
    p.box((wx0, ym - 0.025, zc - 0.025), (wx1, ym + 0.025, zc + 0.025), M['trim'])          # meeting rail
    for y_a, y_b in ((wy0 + fr, ym - 0.025), (ym + 0.025, wy1 - fr)):
        p.box((xm - 0.012, y_a, zc - 0.012), (xm + 0.012, y_b, zc + 0.012), M['trim'])
    p.box((wx0 + fr, wy0 + fr, zc - 0.003), (wx1 - fr, wy1 - fr, zc + 0.003), M['glass'])
    # curtains: two coral panels gathered to the sides, with real folds
    for side in (0, 1):
        xa, xb = (wx0 - 0.08, wx0 + 0.26) if side == 0 else (wx1 - 0.26, wx1 + 0.08)
        nx, ny = 18, 2; V, F = [], []
        for j in range(ny + 1):
            for i in range(nx + 1):
                u = i / nx; x = xa + (xb - xa) * u; y = wy0 - 0.12 + (wy1 + 0.18 - wy0 + 0.12) * j / ny
                V.append((x, y, Z0 - 0.06 - 0.035 * (0.5 + 0.5 * math.sin(u * math.pi * 7))))
        for j in range(ny):
            for i in range(nx): a_ = j * (nx + 1) + i; F.append((a_, a_ + 1, a_ + nx + 2, a_ + nx + 1))
        p.quads(V, F, M['curtain'], smooth=True); p.quads(V, [f[::-1] for f in F], M['curtain'], smooth=True)
    p.cyl(((wx0 + wx1) / 2, wy1 + 0.2, Z0 - 0.06), 0.012, wx1 - wx0 + 0.3, M['metal'], axis='x', seg=8)   # curtain rod
    p.done()
window('L', *WIN_L); window('R', *WIN_R)

# --- porch lanterns either side of the door (the runtime adds a warm point light at each lamp) ---
for tag, x in (('L', DOOR[0] - 0.36), ('R', DOOR[1] + 0.36)):
    p = Part('porch_light_' + tag)
    y = 1.78; z = ZS + 0.04
    p.box((x - 0.07, y - 0.15, ZS + 0.005), (x + 0.07, y + 0.15, z), M['black'], bevel=0.006)
    p.box((x - 0.025, y - 0.02, z), (x + 0.025, y + 0.02, z + 0.07), M['black'])
    zc = z + 0.13; s = 0.075
    for dx in (-s, s):
        for dz in (-s, s): p.box((x + dx - 0.008, y - 0.13, zc + dz - 0.008), (x + dx + 0.008, y + 0.11, zc + dz + 0.008), M['black'])
    p.box((x - s, y - 0.15, zc - s), (x + s, y - 0.12, zc + s), M['black'])
    p.quads([(x - s - 0.02, y + 0.11, zc - s - 0.02), (x + s + 0.02, y + 0.11, zc - s - 0.02), (x + s + 0.02, y + 0.11, zc + s + 0.02), (x - s - 0.02, y + 0.11, zc + s + 0.02), (x, y + 0.2, zc)],
            [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], M['black'])
    p.box((x - s + 0.006, y - 0.12, zc - s + 0.006), (x + s - 0.006, y + 0.105, zc + s - 0.006), M['lamp'])   # frosted glass, lit
    p.done()

# --- planters, doormat, mailbox, meter, beds and bushes ---
yard = Part('yard')
yard.box((DOOR[0] + 0.12, 0.0, Z1 + 0.14), (DOOR[1] - 0.12, 0.014, Z1 + 0.62), M['mat2'])
yard.box((DOOR[0] + 0.15, 0.0, Z1 + 0.17), (DOOR[1] - 0.15, 0.016, Z1 + 0.59), M['mat_'])
for i in range(9):                                       # woven ridges
    zz = Z1 + 0.2 + i * 0.045; yard.box((DOOR[0] + 0.17, 0.016, zz), (DOOR[1] - 0.17, 0.02, zz + 0.012), M['mat2'])
yard.done()                                              # (was missing: the doormat never reached the GLB; check_house now asks for it)
mb = Part('mailbox')
mbx = DOOR[0] - 0.36; mb.box((mbx - 0.17, 1.2, ZS + 0.005), (mbx + 0.17, 1.46, ZS + 0.11), M['black'], bevel=0.008)
mb.box((mbx - 0.18, 1.46, ZS + 0.0), (mbx + 0.18, 1.49, ZS + 0.13), M['black'])
mb.box((mbx - 0.12, 1.34, ZS + 0.11), (mbx + 0.12, 1.35, ZS + 0.115), M['metal'])
mb.done()
mt = Part('electric_meter'); mx = XW - 0.55
mt.box((mx - 0.13, 1.15, ZS + 0.005), (mx + 0.13, 1.55, ZS + 0.06), M['metal']); mt.cyl((mx, 1.38, ZS + 0.1), 0.085, 0.08, M['glass'], axis='z', seg=20)
mt.cyl((mx, 0.55, ZS + 0.035), 0.02, 0.6, M['metal'], axis='y', seg=8); mt.done()
for tag, x in (('L', DOOR[0] - 0.22), ('R', DOOR[1] + 0.22)):
    p = Part('planter_' + tag); zc = Z1 + 0.2
    p.cyl((x, 0.17, zc), 0.13, 0.34, M['pot'], axis='y', seg=20, r2=0.16)
    p.cyl((x, 0.335, zc), 0.165, 0.03, M['pot'], axis='y', seg=20)
    p.blob((x, 0.52, zc), 0.17, M['bush'], sub=3, rough=0.12, seed=x * 3)
    p.done()
for tag, (xa, xb) in (('L', (-XW + 0.1, DOOR[0] - 0.55)), ('R', (DOOR[1] + 0.55, XW - 0.1))):
    bed = Part('bed_' + tag)
    bed.box((xa, 0, Z1 + 0.06), (xb, 0.05, Z1 + 0.78), M['mulch'])
    for zz in (Z1 + 0.06, Z1 + 0.75): bed.box((xa, 0, zz), (xb, 0.09, zz + 0.03), M['concrete'])
    bed.done()
    n = max(2, int((xb - xa) / 0.85))
    for k in range(n):
        p = Part(f'bush_{tag}{k}')
        cx = xa + (xb - xa) * (k + 0.5) / n; cz = Z1 + 0.42; r = 0.34 + 0.06 * rnd.random()
        for j in range(5):
            a = j * 2.1 + rnd.random(); off = 0 if j == 0 else 0.16
            p.blob((cx + math.cos(a) * off, r * (0.95 if j == 0 else 0.7), cz + math.sin(a) * off * 0.6), r * (1.0 if j == 0 else 0.75),
                   M['bush'] if j % 2 == 0 else M['bush2'], sub=3, rough=0.2, sy=0.85, seed=cx * 7 + j * 3.1, freq=4.0)
        p.done()

for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'house-front.glb'), export_format='GLB', export_yup=True, export_apply=True,
                          export_lights=False, export_cameras=False, use_selection=False)
print('HOUSE FRONT', len(bpy.data.objects), 'objects')

# =====================================================================================================
# Interior decor, inside the canon room, placed around the canon furniture where the stage GLB actually has it
# (measured from stages/cape-house/living-room.glb, world coords): sofa x -2.9..-1.78, z 0.19..0.60, back on the low-z side
# (z 0.19..0.28, top 0.40), seat top 0.23, facing +z; coffee table (x -0.66..0, z -0.7..-0.3, top 0.23, table lamp at x -0.35..-0.23, z -0.52..-0.4);
# TV on its stand against the back wall (x -1.14..-0.66, z -2.78..-2.12) facing +x; bookcase on the left wall
# (x -2.95..-2.55, z 1.55..1.8); recliner, rug and side table by the right-wall window; floor lamp (3.0, z -2.6).
reset()
M = dict(oak=mat('OakMat', 'oak', 0.55), bone=mat('BoneMat', 'bone', 0.9), coral=mat('CoralFabricMat', 'coral', 0.95),
         blue=mat('BlueFabricMat', 'sofa_blue', 0.95), trim=mat('RugTrimMat', 'rug_trim', 0.95), black=mat('BlackMat', 'remote_black', 0.5),
         metal=mat('MetalMat', 'silver', 0.35, 0.8), lamp=mat('ShadeMat', 'lamp', 0.6, 0, 'lamp', 2.5), brown=mat('BrownMat', 'floor_brown', 0.9),
         glass=mat('FrameGlassMat', 'silver', 0.05, 0, None, 1, 0.2))
XL = -3.42                                          # left wall inner face
# framed prints over the sofa (oak frames, canon-colored prints: a blue moon over a coral skyline, a coral sun)
pr = Part('decor_prints')
for (zc, w, h, y, art) in ((0.2, 0.5, 0.62, 1.55, 'skyline'), (1.0, 0.42, 0.42, 1.62, 'sun')):
    pr.box((XL, y - h / 2, zc - w / 2), (XL + 0.03, y + h / 2, zc + w / 2), M['oak'])
    pr.box((XL + 0.03, y - h / 2 + 0.04, zc - w / 2 + 0.04), (XL + 0.034, y + h / 2 - 0.04, zc + w / 2 - 0.04), M['bone'])
    if art == 'skyline':
        for i, hh in enumerate((0.16, 0.26, 0.12, 0.3, 0.2)):
            z0 = zc - w / 2 + 0.07 + i * 0.07; pr.box((XL + 0.034, y - h / 2 + 0.08, z0), (XL + 0.038, y - h / 2 + 0.08 + hh, z0 + 0.06), M['coral'])
        pr.cyl((XL + 0.036, y + 0.14, zc + 0.08), 0.06, 0.006, M['blue'], axis='x', seg=20)
    else:
        pr.cyl((XL + 0.036, y, zc), 0.12, 0.006, M['coral'], axis='x', seg=24)
        pr.box((XL + 0.034, y - 0.16, zc - 0.15), (XL + 0.038, y - 0.13, zc + 0.15), M['blue'])
pr.done()
# wall clock over the bookcase
ck = Part('decor_clock'); y, zc = 1.95, 1.8
ck.cyl((XL + 0.03, y, zc), 0.17, 0.05, M['oak'], axis='x', seg=32); ck.cyl((XL + 0.056, y, zc), 0.145, 0.006, M['bone'], axis='x', seg=32)
for i in range(12):
    a = i * math.pi / 6; ck.box((XL + 0.058, y + math.cos(a) * 0.12 - 0.006, zc + math.sin(a) * 0.12 - 0.006), (XL + 0.062, y + math.cos(a) * 0.12 + 0.006, zc + math.sin(a) * 0.12 + 0.006), M['black'])
ck.quads([(XL + 0.064, y, zc - 0.006), (XL + 0.064, y + 0.09, zc), (XL + 0.064, y, zc + 0.006)], [(0, 1, 2), (2, 1, 0)], M['black'])
ck.quads([(XL + 0.066, y, zc - 0.005), (XL + 0.066, y + 0.02, zc + 0.11), (XL + 0.066, y + 0.005, zc + 0.004)], [(0, 1, 2), (2, 1, 0)], M['black'])
ck.done()
# throw pillows leaning on the sofa back (back on the low-z side, seat top 0.23) + a folded blanket at the seat front
# (first pass put them on the seat's front edge from the doc's facing; re-measured from the GLB's height profile)
sp = Part('decor_sofa_soft')
for xc, mm in ((-2.68, M['coral']), (-2.0, M['coral']), (-2.34, M['trim'])):
    sp.blob((xc, 0.345, 0.33), 0.12, mm, sub=4, rough=0.04, sx=1.0, sy=0.95, sz=0.38, seed=xc * 9, freq=1.6)
sp.box((-2.6, 0.228, 0.4), (-2.28, 0.262, 0.58), M['blue'], bevel=0.012)
sp.done()
# coffee table: a pizza box, a stack of comics, a soda can (clear of the table lamp and where the remote sits)
ct = Part('decor_coffee_table')
ct.box((-0.64, 0.23, -0.69), (-0.38, 0.265, -0.43), M['bone'], bevel=0.002); ct.box((-0.62, 0.265, -0.67), (-0.4, 0.267, -0.45), M['coral'])
for i, mm in enumerate((M['blue'], M['coral'], M['bone'], M['trim'])):
    ct.box((-0.18 + i * 0.004, 0.23 + i * 0.008, -0.68 + i * 0.003), (-0.05 + i * 0.004, 0.238 + i * 0.008, -0.52 + i * 0.003), mm)
ct.cyl((-0.1, 0.275, -0.38), 0.022, 0.09, M['coral'], axis='y', seg=16); ct.cyl((-0.1, 0.321, -0.38), 0.018, 0.004, M['metal'], axis='y', seg=16)
ct.done()
# coat rack + shoe tray by the front door (inside right of the door, clear of the door's swing)
cr = Part('decor_coat_rack'); x, z = 2.55, 2.7
cr.cyl((x, 0.9, z), 0.022, 1.8, M['oak'], axis='y', seg=12)
for a in range(4):
    t = a * math.pi / 2 + 0.4
    cr.quads([(x, 0.02, z), (x + math.cos(t) * 0.25, 0.0, z + math.sin(t) * 0.25), (x + math.cos(t) * 0.25, 0.03, z + math.sin(t) * 0.25), (x, 0.08, z)], [(0, 1, 2, 3), (3, 2, 1, 0)], M['oak'])
    cr.cyl((x + math.cos(t) * 0.09, 1.68, z + math.sin(t) * 0.09), 0.01, 0.18, M['oak'], axis='y', seg=6)
cr.blob((x + 0.1, 1.38, z), 0.13, M['blue'], sub=3, rough=0.08, sx=0.75, sy=2.2, sz=0.45, seed=2, freq=2.5)   # hoodie hanging on a hook
cr.blob((x + 0.1, 1.66, z), 0.07, M['blue'], sub=3, rough=0.05, sx=0.9, sy=0.8, sz=0.6, seed=3)                  # its hood
cr.box((x + 0.03, 1.0, z - 0.06), (x + 0.05, 1.5, z + 0.06), M['coral'])                                         # scarf
cr.cyl((x - 0.07, 1.74, z), 0.1, 0.07, M['trim'], axis='y', seg=18)                    # cap on top
cr.done()
sh = Part('decor_shoes'); sh.box((1.85, 0, 2.55), (2.35, 0.03, 2.9), M['black'])
for i, mm in enumerate((M['coral'], M['bone'])):
    for k in (0, 1):
        x0 = 1.9 + i * 0.22 + k * 0.1; sh.box((x0, 0.03, 2.6), (x0 + 0.08, 0.075, 2.85), mm, bevel=0.012)
sh.done()
# entry rug inside the door, and a ceiling light dome over the room light
er = Part('decor_entry_rug'); er.box((0.35, 0.0, 2.0), (1.55, 0.012, 2.9), M['trim']); er.box((0.42, 0.0, 2.07), (1.48, 0.014, 2.83), M['blue']); er.done()
cl = Part('decor_ceiling_light')
cl.cyl((0, 2.985, 0), 0.2, 0.03, M['metal'], axis='y', seg=28)
g = cl.blob((0, 2.95, 0), 0.19, M['lamp'], sub=3, rough=0.0, sy=0.3)   # dome hangs under the ceiling, not through it
cl.done()
# a game console and two controllers on the floor in front of the TV stand (the screen faces +x), and a floor
# cushion where he'd sit to play
gc = Part('decor_games'); gc.box((-0.6, 0.0, -2.55), (-0.32, 0.06, -2.33), M['black'], bevel=0.01)
gc.box((-0.25, 0.0, -2.2), (-0.17, 0.03, -2.12), M['black'], bevel=0.008); gc.box((-0.22, 0.0, -2.05), (-0.14, 0.03, -1.97), M['black'], bevel=0.008)
gc.blob((0.15, 0.07, -2.35), 0.25, M['coral'], sub=3, rough=0.03, sy=0.28, seed=5)
gc.done()
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'room-decor.glb'), export_format='GLB', export_yup=True, export_apply=True,
                          export_lights=False, export_cameras=False, use_selection=False)
print('ROOM DECOR', len(bpy.data.objects), 'objects')
