"""Gate for the rigged Tripo Cape Jones GLB. Fails (exit 1) if the model regresses below Marq's standard.

Run:  python gate_tripo_rig.py <model.glb> <result.json>   (python = a Python with the bpy module, Blender 4.2+)
Checks the exported GLB itself, the same file Savi and the world build load.
"""
import bpy, sys, json, math, os, itertools
import numpy as np
glb, out = sys.argv[-2], sys.argv[-1]
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thresholds.json')))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
meshes = {o.name: o for o in sc.objects if o.type == 'MESH'}
fails, res = [], {}
def need(ok, msg):
    if not ok: fails.append(msg)
    return ok
bones = set(b.name for b in arm.data.bones)
need(not [b for b in T['required_bones'] if b not in bones], 'missing bones: %s' % [b for b in T['required_bones'] if b not in bones])
ncape = len([b for b in bones if b.startswith('cape_')]); res['cape_bones'] = ncape
need(ncape >= T['min_cape_bones'], 'cape has %d bones (< %d): not a real cloth cape' % (ncape, T['min_cape_bones']))
need(not [m for m in T['required_meshes'] if m not in meshes], 'missing meshes: %s' % [m for m in T['required_meshes'] if m not in meshes])
acts = {a.name: a for a in bpy.data.actions}
need(not [c for c in T['required_clips'] if c not in acts], 'missing clips: %s' % [c for c in T['required_clips'] if c not in acts])
def use(name):
    a = acts[name]; arm.animation_data.action = a
    if a.slots: arm.animation_data.action_slot = a.slots[0]
    return int(a.frame_range[0]), int(a.frame_range[1])
def qang(q1, q2):
    return math.degrees(2 * math.acos(min(1.0, abs(sum(a * b for a, b in zip(q1, q2))))))
def local_range(bn, frames):
    qs = []
    for f in frames:
        sc.frame_set(f); qs.append(tuple(arm.pose.bones[bn].matrix_basis.to_quaternion()))
    return max(qang(a, b) for a, b in itertools.combinations(qs, 2))
body = meshes.get('CapeJones_Body')
dg = bpy.context.evaluated_depsgraph_get()
me = body.data; E = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
def coords():
    ev = body.evaluated_get(dg); m = ev.to_mesh(); c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); ev.to_mesh_clear(); return c.reshape(-1, 3)
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); rest = coords(); L0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1) + 1e-7
res['clips'] = {}
cape_obj = meshes.get('CapeJones_Cape')
back_idx = np.where((rest[:, :] @ np.array(body.matrix_world.to_3x3()).T + np.array(body.matrix_world.translation))[:, 2] > 1.0)[0]
rw = rest @ np.array(body.matrix_world.to_3x3()).T + np.array(body.matrix_world.translation)
back_idx = np.where((rw[:, 2] > 1.0) & (rw[:, 2] < 1.42) & (rw[:, 1] < -0.04) & (np.abs(rw[:, 0]) < 0.16))[0]
for c in T['required_clips']:
    if c not in acts: continue
    f0, f1 = use(c); frames = list(np.linspace(f0, f1, 16).astype(int)); r = {}
    r['clavicle'] = min(local_range('LeftShoulder', frames), local_range('RightShoulder', frames))
    r['upper_arm'] = min(local_range('LeftArm', frames), local_range('RightArm', frames))
    r['spine_total'] = sum(local_range(b, frames) for b in ('Spine', 'Spine1', 'Spine2'))
    r['hips'] = local_range('Hips', frames)
    r['jaw'] = local_range('Jaw', frames)
    if c in T['moving_clips']:
        for k, v in T['min_rotation_deg'].items():
            need(r[k] >= v, '%s: %s rotates %.1f deg (< %.1f): stiff' % (c, k, r[k], v))
    if c == 'talk_gesture': need(r['jaw'] >= T['min_jaw_deg_talk'], 'talk: jaw moves %.1f deg (< %.1f)' % (r['jaw'], T['min_jaw_deg_talk']))
    if c in T['cape_clips']:   # hem motion in the upper-back frame
        hem = sorted([b for b in bones if b.startswith('cape_')])
        rows = max(int(b.split('_')[2]) for b in hem); hem = [b for b in hem if int(b.split('_')[2]) == rows]
        P = []
        for f in frames:
            sc.frame_set(f); M = (arm.matrix_world @ arm.pose.bones['Spine2'].matrix).inverted()
            P.append([np.array(M @ (arm.matrix_world @ arm.pose.bones[b].tail)) for b in hem])
        P = np.array(P); r['cape_hem_m'] = float(np.max(np.linalg.norm(P - P.mean(0), axis=2)) * 2)
        need(r['cape_hem_m'] >= T['cape_clips'][c], '%s: cape hem moves %.3f m (< %.3f): frozen cape' % (c, r['cape_hem_m'], T['cape_clips'][c]))
    bad = 0.0; worst = 0.0
    for f in np.linspace(f0, f1, T['tear']['frames_per_clip']).astype(int):
        sc.frame_set(int(f)); dg.update(); p = coords(); L = np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1)
        torn = (L / L0 > T['tear']['stretch_ratio']) & (L - L0 > T['tear']['min_gap_m'])
        bad = max(bad, float(np.mean(torn))); worst = max(worst, float((L - L0).max()))
    r['tear_gap_edge_fraction'] = bad; r['tear_worst_open_m'] = worst
    need(bad <= T['tear']['max_gap_edge_fraction'], '%s: %.3f%% of body edges tear open (> %.1fx and > %.1f cm)' % (c, bad * 100, T['tear']['stretch_ratio'], T['tear']['min_gap_m'] * 100))
    # cape poke-through: upper-back body points that end up behind (outside) the cape at the same spot
    if cape_obj is not None:
        worstp = 0.0
        for f in np.linspace(f0, f1, 4).astype(int):
            sc.frame_set(int(f)); dg.update(); M = np.array((arm.matrix_world @ arm.pose.bones['Spine2'].matrix).inverted())
            bp = coords()[back_idx] @ np.array(body.matrix_world.to_3x3()).T + np.array(body.matrix_world.translation)
            ev = cape_obj.evaluated_get(dg); m = ev.to_mesh(); cc = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', cc); ev.to_mesh_clear()
            cp = cc.reshape(-1, 3) @ np.array(cape_obj.matrix_world.to_3x3()).T + np.array(cape_obj.matrix_world.translation)
            bl = bp @ M[:3, :3].T + M[:3, 3]; cl = cp @ M[:3, :3].T + M[:3, 3]   # Spine2 space
            ax = int(np.argmax(np.abs((np.array([0, -1.0, 0]) @ np.array(arm.matrix_world.to_3x3()).T @ M[:3, :3].T))))  # 'back' axis
            sgn = np.sign((np.array([0, -1.0, 0]) @ np.array(arm.matrix_world.to_3x3()).T @ M[:3, :3].T)[ax])
            other = [i for i in range(3) if i != ax]
            grid = {}
            for k, q in enumerate(np.floor(cl[:, other] / 0.03).astype(int)):
                key = (q[0], q[1]); grid[key] = max(grid.get(key, -9), sgn * cl[k, ax])
            poke = 0; tot = 0
            for k, q in enumerate(np.floor(bl[:, other] / 0.03).astype(int)):
                cv = grid.get((q[0], q[1]))
                if cv is None: continue
                tot += 1; poke += sgn * bl[k, ax] > cv + 0.005
            worstp = max(worstp, poke / max(tot, 1))
        r['cape_poke_fraction'] = worstp
        need(worstp <= T['cape_poke_max_fraction'], '%s: %.1f%% of the upper back pokes through the cape' % (c, worstp * 100))
    res['clips'][c] = {k: round(v, 4) for k, v in r.items()}
# shoulder/chest squash at high arm raises (Dec 18): skin within radius of each shoulder joint, on frames where that
# upper arm points more than min_elev above horizontal. Fails if too many triangles collapse or the region loses area.
SH = T['shoulder']; me.calc_loop_triangles()
TRI = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', TRI); TRI = TRI.reshape(-1, 3)
BW = np.array(body.matrix_world)
def tri_area(c): return 0.5 * np.linalg.norm(np.cross(c[TRI[:, 1]] - c[TRI[:, 0]], c[TRI[:, 2]] - c[TRI[:, 0]]), axis=1)
def world(c): return c @ BW[:3, :3].T + BW[:3, 3]
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); cw0 = world(coords()); A0 = tri_area(cw0) + 1e-12; cen0 = cw0[TRI].mean(1)
REG = {s: np.linalg.norm(cen0 - np.array(arm.matrix_world @ arm.data.bones[s + 'Arm'].head_local), axis=1) < SH['radius_m'] for s in ('Left', 'Right')}
res['shoulder'] = {}
for c in T['required_clips']:
    if c not in acts: continue
    f0, f1 = use(c); fr_, ls_, n_ = 0.0, 0.0, 0
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); hit = []
        for s in ('Left', 'Right'):
            pb = arm.pose.bones[s + 'Arm']; d = np.array(arm.matrix_world @ pb.tail) - np.array(arm.matrix_world @ pb.head)
            if math.degrees(math.asin(d[2] / np.linalg.norm(d))) > SH['min_elev_deg']: hit.append(s)
        if not hit: continue
        dg.update(); A = tri_area(world(coords())); n_ += 1
        for s in hit:
            m = REG[s]; fr_ = max(fr_, float(np.mean(A[m] / A0[m] < SH['collapse_ratio']))); ls_ = max(ls_, float(1 - A[m].sum() / A0[m].sum()))
    res['shoulder'][c] = {'raised_frames': n_, 'collapse_fraction': round(fr_, 4), 'area_loss': round(ls_, 4)}
    need(fr_ <= SH['max_collapse_fraction'], '%s: %.1f%% of shoulder triangles collapse on high arm raises (> %.1f%%)' % (c, fr_ * 100, SH['max_collapse_fraction'] * 100))
    need(ls_ <= SH['max_area_loss'], '%s: shoulder/chest skin loses %.0f%% of its area on high arm raises (> %.0f%%): squash' % (c, ls_ * 100, SH['max_area_loss'] * 100))
eyes = meshes.get('CapeJones_Eyes')
if need(eyes is not None and eyes.data.shape_keys is not None, 'eyes have no shape keys'):
    kb = eyes.data.shape_keys.key_blocks
    if need('blink_L' in kb and 'blink_R' in kb, 'blink_L/blink_R shape keys missing'):
        R = np.array(eyes.matrix_world.to_3x3())   # world space: glTF import rotates Y-up meshes
        base = np.array([v.co for v in kb['Basis'].data]) @ R.T; res['blink'] = {}
        for k in ('blink_L', 'blink_R'):
            d = np.array([v.co for v in kb[k].data]) @ R.T; moved = np.linalg.norm(d - base, axis=1) > 1e-5
            sq = 1 - np.ptp(d[moved][:, 2]) / max(np.ptp(base[moved][:, 2]), 1e-6) if moved.any() else 0
            res['blink'][k] = round(float(sq), 3)
            need(sq >= T['min_blink_squash'], '%s closes only %.0f%%' % (k, sq * 100))
mc = meshes.get('CapeJones_MouthCavity')
if mc: need('Jaw' in [g.name for g in mc.vertex_groups], 'mouth cavity is not skinned to the jaw')
imgs = [i for i in bpy.data.images if i.size[0] > 0]; res['textures'] = {i.name: list(i.size) for i in imgs}
need(any(i.size[0] >= T['min_base_color_px'] and 'Color' in i.name for i in imgs), 'no base colour texture >= %dpx' % T['min_base_color_px'])
res['pass'] = not fails; res['fails'] = fails
json.dump(res, open(out, 'w'), indent=1)
print('GATE', 'PASS' if not fails else 'FAIL'); [print(' -', f) for f in fails]
sys.exit(0 if not fails else 1)
