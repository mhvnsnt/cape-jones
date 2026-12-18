"""Render the cold open "The Pensive Window" (2D only) from the beat sheet in SCENE.md.

    python3 tools/render_cold_open.py            # full cut, 1920x1080 24 fps -> cold-open-pensive-window.mp4
    python3 tools/render_cold_open.py --animatic # same timeline, 960x540, shot labels -> animatic/
    python3 tools/render_cold_open.py --frames 300,420  # single proof frames -> proof/

Cape Jones = the locked 3/4 sitting 2D rig posed by tools/cj_sit_rig.py (read-only rig).
Dancers = tools/dancers.py. Sets = tools/sets.py. Sound = tools/sound.py. No 3D file is loaded.
"""
import argparse, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
import cj_sit_rig as R
import sets as S
from dancers import Dancer, dance_pose

FPS, NF = 24, 720
BPM = 120.0
BEAT = FPS * 60.0 / BPM  # 12 frames

# beat sheet frames (SCENE.md)
SH = dict(ext_wide=(0, 96), ext_window=(96, 192), through=(192, 264), push=(264, 408), insert=(408, 456),
          scratch=(456, 492), silence=(492, 528), resume=(528, 576), pullback=(576, 720))
SCRATCH_F, MUSIC_BACK_F = 462, 528


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp2(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


# ---------------- rig placement ----------------
RIG_K = 0.9
RIG_PELVIS = np.array([674.0, 740.5])
RIG_PELVIS_BOTTOM = 830.0  # lowest point of the pelvis piece in the steeple pose (rig px)
# seat contact: the bottom of his pelvis sits in the cushion (seat top + sink), not below it
RIG_WORLD_PELVIS = np.array([S.INT['chair_cx'] + 20.0,
                             S.INT['seat_top'] + S.INT['seat_sink'] - RIG_K * (RIG_PELVIS_BOTTOM - 740.5)])


def rig_to_world():
    M = np.eye(3)
    M[0, 0] = M[1, 1] = RIG_K
    M[:2, 2] = RIG_WORLD_PELVIS - RIG_K * RIG_PELVIS
    return M


_RIG = None


def get_rig():
    global _RIG
    if _RIG is None:
        _RIG = R.steeple_rig()
        R.steeple_solution(_RIG)
    return _RIG


def cj_pose(f):
    """Acting: still as a statue. Breathing, one fingertip tap now and then, tiny head settle."""
    rig = get_rig()
    rot, sc, sh, _ = R.steeple_solution(rig)
    rot, sc, sh = dict(rot), dict(sc), {k: tuple(v) for k, v in sh.items()}
    t = f / FPS
    br = math.sin(t * 2 * math.pi / 3.6)
    rot['torso'] = rot.get('torso', 0) + 0.5 * br
    sh['torso'] = (0, -2.5 * (br + 1))
    rot['head'] = rot.get('head', 0) + 0.8 * math.sin(t * 0.7)
    # fingertip taps: index tips part and meet (counted on the beat, during the party only)
    tap = 0.0
    for start in (300, 336, 372, 556, 600):
        x = (f - start) / 6.0
        if 0 <= x <= 2:
            tap = max(tap, math.sin(x * math.pi / 2) if x < 1 else math.sin((2 - x) * math.pi / 2))
    rot['handL'] = rot.get('handL', 0) - 4 * tap
    rot['handR'] = rot.get('handR', 0) + 4 * tap
    # grunt: little head dip with the sound
    g = 0.0
    if 440 <= f < 470:
        g = math.sin((f - 440) / 30 * math.pi)
    rot['head'] += 3 * g
    return rig.pose(rot=rot, scale=sc, shift=sh)


def face_state(f):
    st = dict(blink=0.0, grimace=0.0, lid=0.0)
    for b0 in (250, 505, 650):
        if b0 <= f < b0 + 5:
            st['blink'] = [0.5, 1, 1, 0.5, 0.1][f - b0]
    if 456 <= f < 520:
        st['lid'] = 0.25 + (0.25 if f < 470 and (f // 2) % 2 == 0 else 0)  # eye still twitchy after the insert
    if 436 <= f < 492:
        st['grimace'] = min(1.0, (f - 436) / 4) * (1 if f < 480 else max(0, (492 - f) / 12))
    return st


SKIN = (232 / 255, 170 / 255, 131 / 255)
COWL = (89 / 255, 37 / 255, 108 / 255)
LINE = (0.18, 0.02, 0.0)


def draw_face(c, st):
    """Vector face pass in head-piece pixels (head_cowl 130x196), in the head's own ink line."""
    # left eye white slit approx x14-42 y80-92, right x66-99 y80-92
    for (x0, x1), lidk in (((13, 43), st['lid'] + st['blink']), ((65, 100), st['blink'])):
        k = min(1.0, lidk)
        if k > 0.02:
            yt, yb = 78, 94
            yl = yt + (yb - yt) * k
            c.move_to(x0, yt); c.line_to(x1, yt); c.line_to(x1, yl); c.curve_to(x1 - 8, yl + 2, x0 + 8, yl + 2, x0, yl)
            c.close_path(); c.set_source_rgb(*COWL); c.fill()
            c.move_to(x0 + 1, yl); c.curve_to(x0 + 8, yl + 2, x1 - 8, yl + 2, x1 - 1, yl)
            c.set_source_rgb(0.05, 0.02, 0.06); c.set_line_width(2.2); c.stroke()
    g = st['grimace']
    if g > 0.02:
        c.rectangle(26, 134, 60, 14); c.set_source_rgb(*SKIN); c.fill()
        # tight, down-turned mouth line with a little twist
        c.move_to(30, 140 + 3 * g); c.curve_to(42, 137 - 1 * g, 64, 137 + 1 * g, 82, 141 + 4 * g)
        c.set_source_rgb(*LINE); c.set_line_width(2.6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(40, 127); c.line_to(46, 129 + 2 * g); c.move_to(74, 127); c.line_to(68, 129 + 2 * g)
        c.set_line_width(1.6); c.stroke()


# ---------------- dancers ----------------
DANCERS = None


def dancers():
    global DANCERS
    if DANCERS is None:
        DANCERS = {k: Dancer(k) for k in ('velvet', 'roxie', 'sable')}
    return DANCERS


def music_on(f):
    return f < SCRATCH_F or f >= MUSIC_BACK_F


def beats(f):
    return f / BEAT


FREEZE_POSES = {}


def dancer_pose(key, f, phase, style, toward=1.0):
    if SCRATCH_F <= f < MUSIC_BACK_F:
        p = dance_pose(beats(SCRATCH_F - 1), phase, style)
        # heads snap round to look at him on the scratch
        k_turn = ease((f - SCRATCH_F) / 5)
        p.update(look=toward * k_turn, turn=0.75 * toward * k_turn, head=p.get('head', 0) * (1 - k_turn) + 10 * toward * k_turn,
                 smile=0.15, hair_swing=0, blink=1.0 if 510 <= f < 513 else 0.0)
        # shrug at the end of the silence, then back to it
        if f >= 518:
            k = math.sin((f - 518) / 10 * math.pi)
            p['uaL'] = lerp(p['uaL'], -30, k); p['uaR'] = lerp(p['uaR'], 30, k)
            p['faL'] = lerp(p['faL'], 80, k); p['faR'] = lerp(p['faR'], -80, k)
        return p
    energy = 1.0 if f < 560 else 1.0
    if MUSIC_BACK_F <= f < MUSIC_BACK_F + 8:
        energy = (f - MUSIC_BACK_F) / 8
    return dance_pose(beats(f), phase, style, energy)


def interior_dancer_layout(f):
    """(key, x, y, scale, flip, phase, style) in interior world coords."""
    a = ease((f - 270) / 110)  # dancing toward him during the push
    b = ease((f - 600) / 80)   # drifting back on the pull back
    k = a * (1 - b)
    sway = math.sin(f / BEAT * math.pi / 4)
    vel = ('velvet', lerp(1520, 1880, k) + 40 * sway, lerp(1790, 1860, k), 1.22, k > 0.5, 0.0, 0)
    rox = ('roxie', lerp(1980, 2230, k) - 30 * sway, lerp(1760, 2000, k), lerp(1.2, 1.3, k), k > 0.3, 0.5, 1)
    sab = ('sable', lerp(820, 3330, k), lerp(1900, 1830, k), lerp(1.26, 1.2, k), k > 0.5, 1.0, 2)
    return [vel, rox, sab]


# ---------------- frame rendering ----------------
W, H = 1920, 1080


def cam_matrix(cx, cy, zoom, w=W, h=H):
    s = 0.5 * zoom * w / 1920.0
    hw, hh = w / 2 / s, h / 2 / s  # keep the camera inside the painted world
    cx = min(max(cx, hw), S.WORLD[0] - hw) if hw < S.WORLD[0] / 2 else S.WORLD[0] / 2
    cy = min(max(cy, hh), S.WORLD[1] - hh) if hh < S.WORLD[1] / 2 else S.WORLD[1] / 2
    M = np.array([[s, 0, w / 2 - s * cx], [0, s, h / 2 - s * cy], [0, 0, 1]], float)
    return M


def cairo_from_mat(c, M):
    c.set_matrix(cairo.Matrix(M[0, 0], M[1, 0], M[0, 1], M[1, 1], M[0, 2], M[1, 2]))


def surf_to_np(surf):
    w, h = surf.get_width(), surf.get_height()
    a = np.ndarray((h, w, 4), np.uint8, surf.get_data(), strides=(surf.get_stride(), 4, 1)).astype(np.float32) / 255.0
    return a[..., [2, 1, 0, 3]].copy()  # BGRA premul -> RGBA premul


def ext_camera(f):
    win = ((S.EXT['window'][0] + S.EXT['window'][2]) / 2, (S.EXT['window'][1] + S.EXT['window'][3]) / 2)
    if f < 96:
        t = ease(f / 96)
        return lerp(1950, 2050, t), lerp(1150, 1180, t), lerp(1.0, 1.35, t)
    if f < 220:
        t = ease((f - 96) / 112)
        return lerp(2050, win[0], t), lerp(1180, win[1], t), lerp(1.35, 6.4, t)
    # pull back (f >= 620)
    t = ease((f - 624) / 72)
    return lerp(win[0], 1950, t), lerp(win[1], 1150, t), lerp(6.4, 1.0, t)


def int_camera(f):
    rw = rig_to_world()
    head = (rw @ np.array([700, 330, 1.0]))[:2]
    mcu = (head[0] - 10, head[1] + 70, 3.0)
    if f < 264:
        t = ease((f - 192) / 72)
        return lerp(2050, 2200, t), lerp(1100, 1180, t), lerp(1.45, 1.12, t)
    if f < 408:
        t = ease((f - 270) / 130)
        return lerp(2200, mcu[0], t), lerp(1180, mcu[1], t), lerp(1.12, mcu[2], t)
    if f < 576:
        # scratch: snap a touch wider to see the frozen dancers looking at him, then creep in during the silence
        t = (f - 456) / 120
        return 2600 + 20 * t, 1290 - 20 * t, 1.42 + 0.16 * t
    t = ease((f - 576) / 60)
    return lerp(2620, 1900, t), lerp(1270, 1050, t), lerp(1.58, 1.0, t)


def render_ext(f, w=W, h=H):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf)
    cx, cy, z = ext_camera(f)
    cairo_from_mat(c, cam_matrix(cx, cy, z, w, h))
    t = f / FPS
    party = 1.0 if music_on(f) else 0.3
    S.exterior(c, t)
    S.ext_window_glow(c, t, party)
    x0, y0, x1, y1 = S.EXT['window']
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    D = dancers()
    sil = (0.24, 0.05, 0.28, 0.9)
    # two seen in full in the panes, the third only partly at the right edge
    for key, x, ph, st in (('velvet', 2335, 0.0, 0), ('roxie', 2615, 0.5, 1), ('sable', 2790, 1.0, 2)):
        D[key].draw(c, x, 1580, 0.36, dancer_pose(key, f, ph, st), mode='silhouette', sil=sil, flip=key == 'roxie')
    c.restore()
    S.ext_window_front(c)
    return surf_to_np(surf)


def render_int(f, w=W, h=H, label=None):
    cam = cam_matrix(*int_camera(f), w, h)
    t = f / FPS
    party = 1.0 if music_on(f) else 0.25
    D = dancers()
    lay = interior_dancer_layout(f)
    back = [d for d in lay if d[2] < 1950]
    front = [d for d in lay if d[2] >= 1950]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf)
    cairo_from_mat(c, cam)
    S.interior(c, t, party, lights_frozen_at=(SCRATCH_F / FPS) if not music_on(f) else None)
    cjx = S.INT['chair_cx']
    for key, x, y, sc, flip, ph, st in sorted(back, key=lambda d: d[2]):
        tw = (1.0 if cjx > x else -1.0) * (-1.0 if flip else 1.0)
        D[key].draw(c, x, y, sc, dancer_pose(key, f, ph, st, tw), flip=flip)
    S.chair(c, S.INT['chair_cx'], 'back')
    canvas = surf_to_np(surf)
    # Cape Jones, 2D rig
    mats = cj_pose(f)
    rig = get_rig()
    R.draw_rig(canvas, rig, mats, cam @ rig_to_world(), order=R.STEEPLE_ORDER)
    # face pass + front dancers
    surf2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c2 = cairo.Context(surf2)
    c2.save(); cairo_from_mat(c2, cam @ rig_to_world() @ mats['head']); draw_face(c2, face_state(f)); c2.restore()
    cairo_from_mat(c2, cam)
    for key, x, y, sc, flip, ph, st in sorted(front, key=lambda d: d[2]):
        tw = (1.0 if cjx > x else -1.0) * (-1.0 if flip else 1.0)
        D[key].draw(c2, x, y, sc, dancer_pose(key, f, ph, st, tw), flip=flip)
    R.over(canvas, surf_to_np(surf2))
    return canvas


_EYE = None


def _smooth_closed(pts, sigma=5.0, step=1.0):
    """Clean vector curve from a traced contour: periodic Gaussian smoothing of the points, then an
    even resample, so the line has no pixel stair-steps or wobble (even ink weight when stroked)."""
    n = len(pts)
    if n < 8:
        return pts
    r = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    ext = np.concatenate([pts[-r:], pts, pts[:r]])
    sm = np.stack([np.convolve(ext[:, i], k, mode='same')[r:r + n] for i in (0, 1)], 1)
    seg = np.hypot(*np.diff(np.vstack([sm, sm[:1]]), axis=0).T)
    t = np.concatenate([[0], np.cumsum(seg)])
    m = max(16, int(t[-1] / step))
    u = np.linspace(0, t[-1], m, endpoint=False)
    loop = np.vstack([sm, sm[:1]])
    return np.stack([np.interp(u, t, loop[:, 0]), np.interp(u, t, loop[:, 1])], 1)


_FACE = None


def face_contours():
    """His whole mask, traced from the rig's own head piece (head_cowl.png) into smooth vector shapes,
    in head-piece pixels (100x151). Regions: silhouette, cowl, cowl light, skin, both eye whites, inner ink."""
    global _FACE
    if _FACE is None:
        import cv2
        from PIL import Image
        S = 8
        im = Image.open(f"{R.P34}/head_cowl.png").convert('RGBA')
        W0, H0 = im.size
        a = np.array(im.resize((W0 * S, H0 * S), Image.LANCZOS)).astype(np.float32)
        rgb, al = a[..., :3], a[..., 3]
        rr, gg, bb = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        inside = cv2.erode((al > 128).astype(np.uint8), np.ones((4 * S, 4 * S), np.uint8)) > 0
        skin0 = (al > 128) & (rr > 150) & (rr - bb > 40) & (gg > 90)
        near_skin = cv2.dilate(skin0.astype(np.uint8), np.ones((3 * S, 3 * S), np.uint8)) > 0
        masks = dict(
            head=al > 128,
            inner=cv2.erode((al > 128).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(3.4 * S), int(3.4 * S)))) > 0,
            cowl=(cv2.dilate(((al > 128) & (bb > rr * 0.9) & (bb > gg + 12) & (rgb.max(-1) > 60) & (rgb.min(-1) < 190)).astype(np.uint8),
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(1.6 * S), int(1.6 * S)))) > 0) & (al > 128),
            light=(al > 128) & (bb > gg + 12) & (rr > 105) & (rgb.min(-1) < 190),
            skin=(cv2.dilate(skin0.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5 * S, 5 * S))) > 0) & (al > 128)
                 & ~((bb > gg + 12) & (rgb.max(-1) > 60) & (al > 128)),
            white=(al > 200) & (rgb.min(-1) > 200),
            ink=inside & near_skin & (rgb.max(-1) < 80))
        out = {}
        for k, m in masks.items():
            m2 = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3) > 0.5
            cs, _ = cv2.findContours(m2.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cs = [c for c in cs if cv2.contourArea(c) > (40 if k == 'ink' else 200)]
            cs = sorted(cs, key=cv2.contourArea, reverse=True)[:(12 if k == 'ink' else 3)]
            sig = 2.0 if k in ('ink', 'white') else (8.0 if k in ('head', 'inner') else 4.0)
            out[k] = [_smooth_closed(c[:, 0, :].astype(float) / S, sigma=sig * 8 / S * 2, step=0.35) for c in cs]
        out['eyes'] = sorted(out['white'][:2], key=lambda c: c[:, 0].mean())
        out['size'] = (W0, H0)
        _FACE = out
    return _FACE


def eye_contours():
    """Both of his eyes (screen-left first), traced from his own head piece. Kept for the gate."""
    F = face_contours()
    return dict(eye=F['eyes'][0], eyes=F['eyes'], skin=F['skin'], white=F['eyes'])


def _poly(c, pts):
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()


INSERT_TWITCHES = (14, 30)   # frames into the insert where both eyes twitch (sound ticks line up)


def insert_lid(k):
    """Lid closure 0..1 for BOTH eyes at insert frame k: a held squint, two twitches, a full blink."""
    lid, shake = 0.12, 0.0
    for t0 in INSERT_TWITCHES:
        if t0 <= k < t0 + 6:
            lid = [0.55, 0.25, 0.7, 0.2, 0.5, 0.15][k - t0]
            shake = [0.25, -0.2, 0.15, -0.1, 0.05, 0][k - t0]
    if 4 <= k < 9:   # a full slow blink before the twitches
        lid = [0.5, 0.95, 1.0, 0.7, 0.3][k - 4]
    return lid, shake


def render_insert(f, w=W, h=H):
    """Face close-up: his whole mask with BOTH eyes, traced from his own rig head piece into clean
    vector shapes. Both eyes blink together and twitch together; the grunt tightens the mouth."""
    F = face_contours()
    ink = (0.05, 0.02, 0.06)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf)
    # room behind him: dim interior with a magenta party wash
    c.set_source_rgb(0.12, 0.06, 0.12); c.paint()
    k = f - 408
    lid, shake = insert_lid(k)
    W0, H0 = F['size']
    push = 1 + 0.12 * ease(k / 48)          # slow creep in toward the eyes
    sc = h / (H0 * 1.08) * push
    c.translate(w / 2, h * 0.5); c.scale(sc, sc)
    c.translate(-W0 / 2 - shake, -(H0 * 0.5) + 40 * (push - 1))
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    # silhouette = outer ink line (even weight: the fill sits slightly inside it)
    for hd in F['head'][:1]:       # outer ink: the head silhouette, then an evenly inset fill
        _poly(c, hd); c.set_source_rgb(*ink); c.fill()
    c.save()
    for inn in F['inner'][:1]:
        _poly(c, inn); c.set_source_rgb(*COWL); c.fill_preserve(); c.clip()
    for sk in F['skin'][:1]:
        _poly(c, sk); c.set_source_rgb(*SKIN); c.fill()
        g = cairo.LinearGradient(0, H0 * 0.6, 0, H0)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.35, 0.12, 0.08, 0.25)
        _poly(c, sk); c.set_source(g); c.fill()
    for cw in F['cowl'][:1]:
        _poly(c, cw); c.set_source_rgb(*COWL); c.fill()
        g = cairo.LinearGradient(0, 0, W0, H0 * 0.7)
        g.add_color_stop_rgba(0, 0.62, 0.42, 0.75, 0.28); g.add_color_stop_rgba(0.55, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0.05, 0, 0.1, 0.35)
        _poly(c, cw); c.set_source(g); c.fill()
    for lt in F['light'][:2]:
        _poly(c, lt); c.set_source_rgba(0.50, 0.30, 0.58, 0.55); c.fill()
    # inner ink lines (mask edge, nose wedge, mouth, cheek and chin lines) as clean filled shapes
    for ln in F['ink']:
        _poly(c, ln); c.set_source_rgb(*ink); c.fill_preserve(); c.set_line_width(0.6); c.stroke()
    c.restore()
    for hd in F['head'][:1]:       # crisp even outer line over the inset band
        _poly(c, hd); c.set_source_rgb(0.05, 0.02, 0.06); c.set_line_width(1.6); c.stroke()
    # both eyes: white slits, lids come down together
    for ex in F['eyes']:
        exl, exr = ex[:, 0].min(), ex[:, 0].max()
        top, bot = ex[:, 1].min(), ex[:, 1].max()
        _poly(c, ex); c.set_source_rgb(0.99, 0.99, 0.98); c.fill()
        c.save(); _poly(c, ex); c.clip()
        yl = top + (bot - top) * lid * 1.15
        c.rectangle(exl - 2, top - 2, exr - exl + 4, yl - top + 2); c.set_source_rgb(*COWL); c.fill()
        c.move_to(exl - 2, yl); c.curve_to(exl + 4, yl + 0.6, exr - 4, yl + 0.6, exr + 2, yl)
        c.set_source_rgb(*ink); c.set_line_width(0.7); c.stroke()
        c.restore()
        _poly(c, ex); c.set_source_rgb(*ink); c.set_line_width(0.9); c.stroke()
        if lid > 0.3 and lid < 0.9:   # twitch accent ticks beside each eye
            cx = exl - 3 if ex[:, 0].mean() < W0 / 2 else exr + 3
            d = -1 if ex[:, 0].mean() < W0 / 2 else 1
            c.set_line_width(0.45); c.set_source_rgba(*ink, 0.85)
            for dy in (-2.5, 0, 2.5):
                c.move_to(cx, (top + bot) / 2 + dy); c.line_to(cx + 2.4 * d, (top + bot) / 2 + dy * 1.5); c.stroke()
    # party light spill from the left, moving
    c.identity_matrix()
    cx = w * (0.15 + 0.1 * math.sin(f / 7))
    rg = cairo.RadialGradient(cx, h * 0.3, 0, cx, h * 0.3, w * 0.5)
    rg.add_color_stop_rgba(0, 1, 0.35, 0.8, 0.22); rg.add_color_stop_rgba(1, 1, 0.35, 0.8, 0)
    c.set_source(rg); c.paint()
    return surf_to_np(surf)


def shot_name(f):
    for k, (a, b) in SH.items():
        if a <= f < b:
            return k
    return 'end'


def render_frame(f, w=W, h=H):
    if f < 192:
        img = render_ext(f, w, h)
    elif f < 216:
        a = ease((f - 192) / 24)
        img = render_ext(f, w, h) * (1 - a) + render_int(f, w, h) * a
    elif f < 408:
        img = render_int(f, w, h)
    elif f < 456:
        img = render_insert(f, w, h)
    elif f < 624:
        img = render_int(f, w, h)
    elif f < 648:
        a = ease((f - 624) / 24)
        img = render_int(f, w, h) * (1 - a) + render_ext(f, w, h) * a
    else:
        img = render_ext(f, w, h)
    rgb = img[..., :3] + (1 - img[..., 3:4]) * 0.0
    if f >= 696:
        rgb = rgb * (1 - ease((f - 696) / 24))
    return (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)


def label(arr, f):
    from PIL import Image, ImageDraw
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    txt = f"{shot_name(f).upper()}  f{f:03d}  {f / FPS:05.2f}s"
    d.rectangle((0, 0, 8 * len(txt) + 16, 22), fill=(0, 0, 0))
    d.text((8, 5), txt, fill=(255, 255, 255))
    return np.array(im)


def _job(args):
    f, w, h, out, lab = args
    from PIL import Image
    arr = render_frame(f, w, h)
    if lab:
        arr = label(arr, f)
    Image.fromarray(arr).save(f"{out}/f{f:04d}.png")
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--animatic', action='store_true')
    ap.add_argument('--frames', default=None)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--tmp', default='/tmp/cold_open_frames')
    a = ap.parse_args()
    if a.frames:
        from PIL import Image
        os.makedirs(f"{ROOT}/proof", exist_ok=True)
        for f in [int(x) for x in a.frames.split(',')]:
            Image.fromarray(render_frame(f)).save(f"{ROOT}/proof/frame_{f:04d}.png")
        return
    w, h = (960, 540) if a.animatic else (W, H)
    out = a.tmp + ('_animatic' if a.animatic else '')
    os.makedirs(out, exist_ok=True)
    with Pool(a.workers) as p:
        for f in p.imap_unordered(_job, [(f, w, h, out, a.animatic) for f in range(NF)], chunksize=4):
            if f % 60 == 0:
                print('frame', f, flush=True)
    import sound
    wav = f"{out}/audio.wav"
    sound.write_mix(wav)
    dst = f"{ROOT}/animatic/cold-open-animatic.mp4" if a.animatic else f"{ROOT}/cold-open-pensive-window.mp4"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f"{out}/f%04d.png", '-i', wav,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20' if not a.animatic else '26',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', dst], check=True)
    print('wrote', dst)


if __name__ == '__main__':
    main()
