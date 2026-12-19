"""The three dancers: original 2D cutout rigs, drawn as vector pieces (cairo).

One base design, reskinned three ways (skin, hair, print, height, build), the way a
TV cartoon builds a trio. Each rig is a joint hierarchy (hip root -> spine -> chest ->
neck -> head; shoulders -> upper arm -> forearm -> hand; hips -> thigh -> shin -> foot)
with pieces drawn back to front. Modes: 'color' for the room, 'silhouette' for the
window shade. Non-explicit by design: covering costumes (one-piece, bandeau set, strappy two-piece), party dancing.

Design sheet: docs/DANCERS.md in this folder.
"""
import math, random
import numpy as np
import cairo

INK = (0.07, 0.05, 0.09)


def _hex(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def make_print(kind, base, dark, seed, scale=1.0):
    """Tileable animal print as a cairo pattern (drawn once, reused every frame)."""
    T = int(220 * scale)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, T, T)
    c = cairo.Context(surf)
    c.set_source_rgb(*base)
    c.paint()
    rnd = random.Random(seed)
    if kind == 'cheetah':
        for _ in range(55):
            x, y, r = rnd.uniform(0, T), rnd.uniform(0, T), rnd.uniform(5, 10) * scale
            for dx in (-T, 0, T):
                for dy in (-T, 0, T):
                    c.save(); c.translate(x + dx, y + dy); c.rotate(rnd.uniform(0, 3)); c.scale(1, rnd.uniform(0.6, 0.95))
                    c.new_sub_path(); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(*dark); c.fill()
    elif kind == 'tiger':
        c.set_source_rgb(*dark)
        for i in range(9):
            y0 = (i + 0.3) * T / 9 + rnd.uniform(-4, 4)
            for dy in (-T, 0, T):
                y = y0 + dy
                xa = rnd.uniform(-10, T * 0.3)
                xb = xa + rnd.uniform(T * 0.35, T * 0.7)
                c.move_to(xa, y)
                c.curve_to(xa + (xb - xa) * 0.3, y - 9 * scale, xa + (xb - xa) * 0.7, y + 9 * scale, xb, y + 2 * scale)
                c.curve_to(xa + (xb - xa) * 0.7, y + 5 * scale, xa + (xb - xa) * 0.3, y - 2 * scale, xa, y + 4 * scale)
                c.close_path(); c.fill()
                for off in (T * 0.5,):
                    c.move_to(xa + off, y + 12 * scale)
                    c.curve_to(xa + off + 20 * scale, y + 6 * scale, xa + off + 40 * scale, y + 16 * scale, xa + off + 55 * scale, y + 12 * scale)
                    c.curve_to(xa + off + 40 * scale, y + 19 * scale, xa + off + 20 * scale, y + 12 * scale, xa + off, y + 16 * scale)
                    c.close_path(); c.fill()
    elif kind == 'snow':
        for _ in range(26):
            x, y, r = rnd.uniform(0, T), rnd.uniform(0, T), rnd.uniform(9, 15) * scale
            for dx in (-T, 0, T):
                for dy in (-T, 0, T):
                    c.save(); c.translate(x + dx, y + dy)
                    for k in range(5):
                        a = k * 2 * math.pi / 5 + rnd.uniform(-0.3, 0.3)
                        c.new_sub_path()
                        c.save(); c.translate(r * math.cos(a), r * math.sin(a)); c.rotate(a); c.scale(0.5, 1)
                        c.arc(0, 0, r * 0.42, 0, 2 * math.pi); c.restore()
                    c.restore()
            c.set_source_rgb(*dark); c.fill()
    pat = cairo.SurfacePattern(surf)
    pat.set_extend(cairo.EXTEND_REPEAT)
    return pat, surf


DESIGNS = {
    # Dancer names are working labels for the cast sheet, not final names.
    'velvet': dict(label='Velvet', skin='#6b3f2a', skin_shade='#4f2c1d', hair='#2a1a14', hair_hi='#4a3226',
                   hair_style='curls', lips='#8e2f3a', height=1.00, hip_w=1.0, bust_w=1.0, print='cheetah',
                   suit='#e3ae3a', suit_dark='#3a2410', eyes_hidden=True, seed=3,
                   outfit='onepiece', trim='#2a1408', hardware='#d8b25a'),
    'roxie': dict(label='Roxie', skin='#f3d3c0', skin_shade='#d9ad97', hair='#c4321f', hair_hi='#e8583a',
                  hair_style='long_bangs', lips='#d0142a', height=1.07, hip_w=0.94, bust_w=0.95, print='tiger',
                  suit='#ef7d22', suit_dark='#231207', eyes_hidden=True, seed=7,
                  outfit='bandeau', trim='#1a0a04', hardware='#e8c27a'),
    'sable': dict(label='Sable', skin='#c08a5e', skin_shade='#9c6b45', hair='#5a3520', hair_hi='#7d5133',
                  hair_style='waves', lips='#a8484a', height=0.94, hip_w=1.06, bust_w=1.02, print='snow',
                  suit='#e9e6ec', suit_dark='#6d6873', eyes_hidden=False, seed=11,
                  outfit='strappy', trim='#141018', hardware='#c9ccd6'),
}


class Dancer:
    def __init__(self, key):
        d = DESIGNS[key]
        self.key, self.d = key, d
        self.skin, self.shade = _hex(d['skin']), _hex(d['skin_shade'])
        self.hair, self.hair_hi = _hex(d['hair']), _hex(d['hair_hi'])
        self.lips = _hex(d['lips'])
        self.pat, self._pat_surf = make_print(d['print'], _hex(d['suit']), _hex(d['suit_dark']), d['seed'])

    # ---------- skeleton ----------
    def skeleton(self, p):
        """p: pose dict. Units: total height H = 1000 * height (feet at y=0, up is -y)."""
        H = 1000 * self.d['height']
        hipx = p.get('hip_x', 0.0)
        hipy = -0.52 * H + p.get('bounce', 0.0)
        spine = math.radians(p.get('lean', 0.0))
        J = {}
        J['hip'] = (hipx, hipy)
        torso_len = 0.30 * H
        J['chest'] = (hipx + math.sin(spine) * torso_len, hipy - math.cos(spine) * torso_len)
        hd = spine + math.radians(p.get('head', 0.0))
        J['neck'] = (J['chest'][0] + math.sin(spine) * 0.04 * H, J['chest'][1] - math.cos(spine) * 0.04 * H)
        J['head'] = (J['neck'][0] + math.sin(hd) * 0.075 * H, J['neck'][1] - math.cos(hd) * 0.075 * H)
        J['head_ang'] = hd
        J['spine'] = spine
        sw = 0.105 * H * self.d['bust_w']
        hw = 0.07 * H * self.d['hip_w']  # hip joints sit inside the body line so the thigh tops hide
        cs, sn = math.cos(spine), math.sin(spine)
        for side, s in (('L', -1), ('R', 1)):
            sh = (J['chest'][0] + s * sw * cs, J['chest'][1] + s * sw * sn + 0.02 * H)
            J['sh' + side] = sh
            a1 = math.radians(p.get('ua' + side, 10 * s))
            el = (sh[0] + math.sin(a1) * 0.165 * H, sh[1] + math.cos(a1) * 0.165 * H)
            a2 = a1 + math.radians(p.get('fa' + side, 0))
            wr = (el[0] + math.sin(a2) * 0.15 * H, el[1] + math.cos(a2) * 0.15 * H)
            J['el' + side], J['wr' + side], J['fa_ang' + side] = el, wr, a2
            hp = (hipx + s * hw * cs, hipy + s * hw * sn)
            J['hp' + side] = hp
            t1 = math.radians(p.get('th' + side, 0))
            kn = (hp[0] + math.sin(t1) * 0.25 * H, hp[1] + math.cos(t1) * 0.25 * H)
            t2 = t1 + math.radians(p.get('sh' + side + 'k', 0))
            an = (kn[0] + math.sin(t2) * 0.25 * H, kn[1] + math.cos(t2) * 0.25 * H)
            J['kn' + side], J['an' + side], J['shin_ang' + side] = kn, an, t2
        return J, H

    # ---------- drawing helpers ----------
    def _seg(self, c, a, b, ra, rb, fill, lw, mode, sil):
        """Tapered limb drawn ink-first then colour, so joints overlap cleanly like cutout pieces."""
        pts = [(a, ra), (((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (ra + rb) / 2), (b, rb)]
        passes = [(INK, lw)] if mode == 'color' else []
        passes.append((None, 0))
        for col, extra in passes:
            for (p0, r0), (p1, r1) in zip(pts[:-1], pts[1:]):
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.set_line_width(2 * (r0 + r1) / 2 + 2 * extra)
                c.move_to(*p0); c.line_to(*p1)
                if col is not None:
                    c.set_source_rgb(*col)
                elif mode == 'color':
                    c.set_source_rgb(*fill)
                else:
                    c.set_source_rgba(*sil)
                c.stroke()

    def _fill_ink(self, c, fill, lw, mode, sil):
        if mode == 'silhouette':
            c.set_source_rgba(*sil)
            c.fill()
            return
        if isinstance(fill, cairo.Pattern):
            c.set_source(fill)
        else:
            c.set_source_rgb(*fill)
        c.fill_preserve()
        c.set_source_rgb(*INK)
        c.set_line_width(lw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()

    def _hair_fill(self, c, lw, mode, sil):
        """Outer outline only (no ink inside a mass of curls), then a soft shine."""
        if mode == 'silhouette':
            c.set_source_rgba(*sil); c.fill(); return
        path = c.copy_path()
        c.set_source_rgb(*INK); c.set_line_width(lw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.append_path(path); c.set_source_rgb(*self.hair); c.fill_preserve()
        c.save(); c.clip()
        x0, y0, x1, y1 = c.clip_extents()
        g = cairo.LinearGradient(x0, y0, x1, y1)
        g.add_color_stop_rgba(0, *self.hair_hi, 0.9); g.add_color_stop_rgba(0.4, *self.hair_hi, 0.0)
        g.add_color_stop_rgba(0.75, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
        c.set_source(g); c.paint(); c.restore(); c.new_path()

    def _hair_path(self, c, J, H, front, swing):
        hx, hy = J['head']
        r = 0.065 * H
        st = self.d['hair_style']
        c.save(); c.translate(hx, hy); c.rotate(J['head_ang'])
        if st == 'curls':
            if not front:
                rnd = random.Random(5)
                for k in range(22):
                    a = k / 22 * 2 * math.pi
                    rr = r * (1.55 + 0.12 * math.sin(k * 2.3))
                    x, y = math.cos(a) * rr * 1.05 + swing * 0.3, math.sin(a) * rr * 0.95 - r * 0.25
                    c.new_sub_path(); c.arc(x, y, r * (0.55 + 0.1 * rnd.random()), 0, 2 * math.pi)
                c.new_sub_path(); c.arc(swing * 0.2, -r * 0.25, r * 1.5, 0, 2 * math.pi)
            else:  # curly bangs (Marq, Dec 18): a fringe of curls that falls over both eyes
                for k, x in enumerate((-0.75, -0.35, 0.05, 0.45, 0.8)):
                    c.new_sub_path(); c.arc(x * r, -r * 0.82 - 0.08 * r * (k % 2), r * 0.33, 0, 2 * math.pi)
                c.new_sub_path(); c.arc(0, -r * 0.62, r * 0.92, 0, 2 * math.pi)  # raised bang (Marq 21:26)
                for k, x in enumerate((-0.82, -0.48, -0.15, 0.17, 0.5, 0.84)):
                    y = r * (-0.20 + 0.06 * (k % 2)) + swing * 0.0  # lowest curl row above nose
                    c.new_sub_path(); c.arc(x * r, y, r * (0.27 if 0 < k < 5 else 0.24), 0, 2 * math.pi)
                for k, x in enumerate((-0.6, -0.28, 0.02, 0.32, 0.64)):
                    c.new_sub_path(); c.arc(x * r, -r * 0.42, r * 0.3, 0, 2 * math.pi)
        elif st == 'long_bangs':
            if not front:
                c.move_to(-r * 1.15, -r * 0.4)
                c.curve_to(-r * 1.5, r * 1.5, -r * 1.3 + swing, r * 3.2, -r * 0.9 + swing * 1.4, r * 4.4)
                c.line_to(r * 0.9 + swing * 1.4, r * 4.4)
                c.curve_to(r * 1.3 + swing, r * 3.2, r * 1.5, r * 1.5, r * 1.15, -r * 0.4)
                c.curve_to(r * 1.2, -r * 1.6, -r * 1.2, -r * 1.6, -r * 1.15, -r * 0.4)
                c.close_path()
            else:  # heavy bangs that fall over both eyes
                c.move_to(-r * 1.08, -r * 0.2)
                c.curve_to(-r * 1.15, -r * 1.35, r * 1.15, -r * 1.35, r * 1.08, -r * 0.2)
                c.curve_to(r * 0.95, r * 0.15, r * 0.6, r * 0.32, r * 0.35, r * 0.18)
                c.curve_to(r * 0.15, r * 0.32, -r * 0.15, r * 0.30, -r * 0.35, r * 0.2)
                c.curve_to(-r * 0.6, r * 0.34, -r * 0.95, r * 0.15, -r * 1.08, -r * 0.2)
                c.close_path()
        else:  # waves, shoulder-to-back length
            if not front:
                c.move_to(-r * 1.15, -r * 0.3)
                for i in range(5):
                    yy = r * (0.2 + i * 0.55)
                    c.curve_to(-r * 1.45 + swing * i * 0.2, yy, -r * 1.05 + swing * i * 0.2, yy + r * 0.3, -r * 1.35 + swing * (i + 1) * 0.2, yy + r * 0.55)
                c.line_to(r * 1.35 + swing, r * 3.0)
                for i in range(5, 0, -1):
                    yy = r * (0.2 + i * 0.55)
                    c.curve_to(r * 1.05 + swing * i * 0.2, yy, r * 1.45 + swing * i * 0.2, yy - r * 0.3, r * 1.15 + swing * (i - 1) * 0.2, yy - r * 0.55)
                c.curve_to(r * 1.2, -r * 1.6, -r * 1.2, -r * 1.6, -r * 1.15, -r * 0.3)
                c.close_path()
            else:
                c.move_to(-r * 1.05, -r * 0.15)
                c.curve_to(-r * 1.05, -r * 1.3, r * 1.05, -r * 1.35, r * 1.05, -r * 0.1)
                c.curve_to(r * 0.6, -r * 0.85, r * 0.1, -r * 0.6, -r * 0.2, -r * 0.95)
                c.curve_to(-r * 0.5, -r * 0.6, -r * 0.8, -r * 0.55, -r * 1.05, -r * 0.15)
                c.close_path()
        c.restore()

    def _face(self, c, J, H, p, lw):
        hx, hy = J['head']
        r = 0.065 * H
        c.save(); c.translate(hx, hy); c.rotate(J['head_ang'])
        look = p.get('look', 0.0) * r * 0.12
        blink = p.get('blink', 0.0)
        tn = p.get('turn', 0.0)
        c.translate(tn * r * 0.32, 0)
        if not self.d['eyes_hidden']:
            for s in (-1, 1):
                ex, ey = s * r * 0.38 * (1 - 0.25 * abs(tn)), -r * 0.05
                far = 1 - 0.45 * max(0, -s * tn)
                c.save(); c.translate(ex, ey); c.scale(far, max(0.08, 1 - blink))
                c.arc(0, 0, r * 0.2, 0, 2 * math.pi); c.restore()
                c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.7); c.stroke()
                if blink < 0.6:
                    c.arc(ex + look, ey + r * 0.03, r * 0.09, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
                c.set_line_width(lw * 0.9)
                c.move_to(ex - s * r * 0.05, ey - r * 0.2); c.line_to(ex + s * r * 0.28, ey - r * 0.27); c.stroke()
        # nose
        c.set_source_rgb(*self.shade); c.set_line_width(lw * 0.6)
        c.move_to(r * 0.02, r * 0.22); c.curve_to(r * 0.12, r * 0.34, r * 0.02, r * 0.38, -r * 0.05, r * 0.38); c.stroke()
        # lips
        sm = p.get('smile', 0.6)
        c.move_to(-r * 0.24, r * 0.56)
        c.curve_to(-r * 0.1, r * (0.5 - 0.05 * sm), r * 0.1, r * (0.5 - 0.05 * sm), r * 0.24, r * 0.56)
        c.curve_to(r * 0.1, r * (0.66 + 0.06 * sm), -r * 0.1, r * (0.66 + 0.06 * sm), -r * 0.24, r * 0.56)
        c.close_path(); c.set_source_rgb(*self.lips); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw * 0.5); c.stroke()
        c.restore()

    # ---------- draw ----------
    def draw(self, c, x, y, scale, p, mode='color', sil=(0.12, 0.03, 0.16, 1.0), flip=False):
        """Draw at feet position (x, y) in the current cairo space. scale: px per unit."""
        J, H = self.skeleton(p)
        c.save(); c.translate(x, y); c.scale(-scale if flip else scale, scale)
        lw = 4.5
        skin = self.skin
        # back arm, back leg (L is the far side)
        swing = p.get('hair_swing', 0.0)
        self._hair_path(c, J, H, False, swing)
        self._hair_fill(c, lw, mode, sil)
        self._arm(c, J, H, 'L', lw, mode, sil)
        self._arm(c, J, H, 'R', lw, mode, sil)
        self._leg(c, J, H, 'L', lw, mode, sil)
        self._leg(c, J, H, 'R', lw, mode, sil)
        self._torso(c, J, H, lw, mode, sil)
        # neck + head
        self._limb(c, [J['chest'], J['neck'], J['head']], [(0, 0.031), (0.55, 0.022), (1.0, 0.021), (2.0, 0.02)], H, lw, mode, sil)
        hx, hy = J['head']
        r = 0.065 * H
        tn = p.get('turn', 0.0)
        c.save(); c.translate(hx, hy); c.rotate(J['head_ang'])
        c.move_to(-r * 0.92, -r * 0.1)
        c.curve_to(-r * 0.95, -r * 1.25, r * 0.95, -r * 1.25, r * 0.92, -r * 0.1)
        c.curve_to(r * 0.9, r * 0.45, r * (0.45 + 0.15 * tn), r * 0.95, r * 0.12 * tn, r * 1.02)
        c.curve_to(-r * (0.45 - 0.15 * tn), r * 0.95, -r * 0.9, r * 0.45, -r * 0.92, -r * 0.1)
        c.close_path(); c.restore()
        self._fill_ink(c, skin, lw, mode, sil)
        if mode == 'color':  # cheek/jaw shade on the far side
            c.save(); c.translate(hx, hy); c.rotate(J['head_ang'])
            sd = -1 if tn > 0.1 else 1
            c.move_to(sd * r * 0.92, -r * 0.1); c.curve_to(sd * r * 0.9, r * 0.45, sd * r * 0.45, r * 0.95, r * 0.12 * tn, r * 1.02)
            c.curve_to(sd * r * 0.5, r * 0.6, sd * r * 0.7, r * 0.2, sd * r * 0.72, -r * 0.3); c.close_path()
            c.set_source_rgba(*self.shade, 0.55); c.fill(); c.restore()
        if mode == 'color':
            self._face(c, J, H, p, lw)
        self._hair_path(c, J, H, True, swing)
        self._hair_fill(c, lw, mode, sil)
        if mode == 'color' and self.d['hair_style'] == 'curls':
            self._curl_marks(c, J, H, lw)
        c.restore()
        return J

    def _curl_marks(self, c, J, H, lw):
        """Curl swirls inside the bangs so they read as curls, not a solid cap."""
        hx, hy = J['head']; r = 0.065 * H
        c.save(); c.translate(hx, hy); c.rotate(J['head_ang'])
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        spots = [(-0.82, -0.20), (-0.48, -0.14), (-0.15, -0.20), (0.17, -0.14), (0.5, -0.20), (0.84, -0.14),
                 (-0.6, -0.42), (-0.28, -0.42), (0.02, -0.42), (0.32, -0.42), (0.64, -0.42),
                 (-0.75, -0.82), (-0.35, -0.9), (0.05, -0.82), (0.45, -0.9), (0.8, -0.82)]
        for i, (x, y) in enumerate(spots):
            cr = r * 0.13
            a0 = 0.6 + i * 0.9
            c.new_path(); c.arc(x * r, y * r + r * 0.03, cr, a0, a0 + 4.2)
            c.set_source_rgba(*self.hair_hi, 0.95); c.set_line_width(lw * 0.55); c.stroke()
            c.new_path(); c.arc(x * r, y * r + r * 0.1, cr * 1.6, 0.35 * math.pi, 0.75 * math.pi)
            c.set_source_rgba(*INK, 0.85); c.set_line_width(lw * 0.5); c.stroke()
        c.restore()

    # ---------- anatomy limbs (one continuous outline per limb, cel shade, single ink pass) ----------
    @staticmethod
    def _centerline(pts, n=28):
        """Catmull-Rom through the joints -> dense centre line (list of (x, y, u)), u = joint index."""
        P = [pts[0]] + list(pts) + [pts[-1]]
        out = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for k in range(n):
                t = k / n
                t2, t3 = t * t, t * t * t
                x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                out.append((x, y, i - 1 + t))
        out.append((pts[-1][0], pts[-1][1], len(pts) - 1.0))
        return out

    def _limb(self, c, pts, profile, H, lw, mode, sil, fill=None, shade=None):
        """profile: list of (u, radius_fraction_of_H); u runs over joint indices."""
        fill = fill or self.skin
        shade = shade or self.shade
        cl = self._centerline(pts)
        us = [q[0] for q in profile]
        rs = [q[1] * H for q in profile]
        L, R, N = [], [], []
        for i, (x, y, u) in enumerate(cl):
            j0, j1 = max(0, i - 1), min(len(cl) - 1, i + 1)
            dx, dy = cl[j1][0] - cl[j0][0], cl[j1][1] - cl[j0][1]
            d = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / d, dx / d
            r = float(np.interp(u, us, rs))
            L.append((x + nx * r, y + ny * r)); R.append((x - nx * r, y - ny * r)); N.append((nx, ny, r))
        def outline():
            c.move_to(*L[0])
            for q in L[1:]:
                c.line_to(*q)
            # round end cap
            x, y, _ = cl[-1]; nx, ny, r = N[-1]
            a0 = math.atan2(ny, nx)
            c.arc_negative(x, y, r, a0, a0 - math.pi)
            for q in reversed(R[:-1]):
                c.line_to(*q)
            x, y, _ = cl[0]; nx, ny, r = N[0]
            a0 = math.atan2(-ny, -nx)
            c.arc_negative(x, y, r, a0, a0 - math.pi)
            c.close_path()
        outline()
        if mode == 'silhouette':
            c.set_source_rgba(*sil); c.fill(); return
        c.set_source_rgb(*fill); c.fill()
        # cel shade on the side away from the light (light from upper left of screen)
        side = 1 if sum(n[0] for n in N) > 0 else -1
        c.save(); outline(); c.clip()
        c.move_to(*(L[0] if side > 0 else R[0]))
        E = L if side > 0 else R
        for (x, y, _), (nx, ny, r) in zip(cl, N):
            pass
        for q in E[1:]:
            c.line_to(*q)
        for (x, y, _), (nx, ny, r) in reversed(list(zip(cl, N))):
            c.line_to(x + side * nx * r * 0.35, y + side * ny * r * 0.35)
        c.close_path(); c.set_source_rgba(*shade, 0.85); c.fill()
        c.restore()
        outline(); c.set_source_rgb(*INK); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        return cl

    def _arm(self, c, J, H, side, lw, mode, sil):
        sh, el, wr = J['sh' + side], J['el' + side], J['wr' + side]
        prof = [(0, 0.023), (0.2, 0.027), (0.55, 0.022), (0.92, 0.0165), (1.05, 0.0165), (1.3, 0.0185), (1.85, 0.012), (2.0, 0.0115)]
        self._limb(c, [sh, el, wr], prof, H, lw, mode, sil)
        a = J['fa_ang' + side]
        # hand: palm, fingers held together with two finger lines, thumb lobe on the inside, nails
        c.save(); c.translate(wr[0], wr[1]); c.rotate(-a)
        hl, hw = 0.082 * H, 0.021 * H   # round 6: hand about 3/4 of the face length
        th = 1 if side == 'R' else -1   # thumb toward the body
        # round 6: a palm plus four separate fingers (slight fan, middle longest) and a thumb, so the
        # hand reads as a hand and not a mitten; one outer ink pass, then fills
        FING = [(-0.66, 0.86, -0.10), (-0.22, 1.0, -0.03), (0.22, 0.97, 0.03), (0.64, 0.8, 0.10)]
        fr = hw * 0.23
        def palm():
            c.move_to(-hw * 0.85, -hl * 0.04)
            c.curve_to(-hw * 1.0, hl * 0.2, -hw * 0.98, hl * 0.45, -hw * 0.82, hl * 0.52)
            c.line_to(hw * 0.82, hl * 0.52)
            c.curve_to(hw * 0.98, hl * 0.45, hw * 1.0, hl * 0.2, hw * 0.85, -hl * 0.04)
            c.close_path()
        def finger(k):
            fx, ln, a = FING[k]
            x0, y0 = fx * hw, hl * 0.44
            x1, y1 = x0 + math.sin(a) * hl * 0.62 * ln, y0 + math.cos(a) * hl * 0.62 * ln
            d = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d * fr, (x1 - x0) / d * fr
            c.new_sub_path()
            c.move_to(x0 + nx, y0 + ny); c.line_to(x1 + nx, y1 + ny)
            c.arc(x1, y1, fr, math.atan2(ny, nx), math.atan2(ny, nx) + math.pi)
            c.line_to(x0 - nx, y0 - ny); c.close_path()
        def hand():
            palm()
            for k in range(4):
                finger(k)
        def thumb():
            c.new_sub_path()
            c.move_to(th * hw * 0.7, hl * 0.08)
            c.curve_to(th * hw * 1.55, hl * 0.18, th * hw * 1.75, hl * 0.42, th * hw * 1.4, hl * 0.58)
            c.curve_to(th * hw * 1.18, hl * 0.66, th * hw * 0.9, hl * 0.48, th * hw * 0.75, hl * 0.4)
            c.close_path()
        if mode == 'silhouette':
            hand(); c.set_source_rgba(*sil); c.fill(); thumb(); c.fill()
        else:
            for f_ in (thumb, hand):
                f_(); c.set_source_rgb(*INK); c.set_line_width(lw * 1.4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
            for f_ in (thumb, hand):
                f_(); c.set_source_rgb(*self.skin); c.fill()
            c.save(); hand(); c.clip()
            g = cairo.LinearGradient(-hw, 0, hw, 0)
            g.add_color_stop_rgba(0, *self.shade, 0.0); g.add_color_stop_rgba(0.6, *self.shade, 0.0); g.add_color_stop_rgba(1, *self.shade, 0.6)
            c.set_source(g); c.paint(); c.restore()
            c.set_source_rgba(*INK, 0.7); c.set_line_width(lw * 0.4)
            for k in range(3):   # finger splits
                xs = (FING[k][0] + FING[k + 1][0]) / 2 * hw
                c.move_to(xs, hl * 0.5); c.line_to(xs + (FING[k][2] + FING[k + 1][2]) * hl * 0.25, hl * 0.86); c.stroke()
            c.set_source_rgb(*self.lips)   # nails
            for fx, ln, a in FING:
                x1, y1 = fx * hw + math.sin(a) * hl * 0.62 * ln, hl * 0.44 + math.cos(a) * hl * 0.62 * ln
                c.arc(x1, y1 - fr * 0.1, fr * 0.6, 0, 2 * math.pi); c.fill()
        c.restore()

    def _leg(self, c, J, H, side, lw, mode, sil):
        hp, kn, an = J['hp' + side], J['kn' + side], J['an' + side]
        prof = [(0, 0.03), (0.12, 0.05), (0.3, 0.054), (0.85, 0.033), (1.0, 0.029), (1.25, 0.034), (1.55, 0.027), (2.0, 0.0145)]
        self._limb(c, [hp, kn, an], prof, H, lw, mode, sil)
        if mode == 'color':
            # knee mark
            c.save(); c.translate(*kn); c.rotate(-J['shin_ang' + side])
            c.move_to(-0.012 * H, -0.004 * H); c.curve_to(-0.004 * H, 0.006 * H, 0.006 * H, 0.006 * H, 0.012 * H, -0.004 * H)
            c.set_source_rgb(*self.shade); c.set_line_width(lw * 0.5); c.stroke(); c.restore()
        s = 1 if side == 'R' else -1
        # heeled pump
        c.move_to(an[0] - s * 0.02 * H, an[1] - 0.025 * H)
        c.curve_to(an[0] + s * 0.03 * H, an[1] - 0.012 * H, an[0] + s * 0.07 * H, an[1] + 0.02 * H, an[0] + s * 0.078 * H, an[1] + 0.04 * H)
        c.line_to(an[0] + s * 0.01 * H, an[1] + 0.036 * H)
        c.line_to(an[0] - s * 0.012 * H, an[1] + 0.012 * H)
        c.line_to(an[0] - s * 0.016 * H, an[1] + 0.045 * H)
        c.line_to(an[0] - s * 0.026 * H, an[1] + 0.045 * H)
        c.line_to(an[0] - s * 0.026 * H, an[1] - 0.005 * H)
        c.close_path()
        self._fill_ink(c, (0.86, 0.12, 0.38), lw * 0.8, mode, sil)
        if mode == 'color':
            c.move_to(an[0] - s * 0.005 * H, an[1] - 0.012 * H); c.line_to(an[0] + s * 0.04 * H, an[1] + 0.012 * H)
            c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(lw * 0.5); c.stroke()

    def _torso(self, c, J, H, lw, mode, sil):
        ch, hp = J['chest'], J['hip']
        sl, sr = J['shL'], J['shR']
        hl, hr = J['hpL'], J['hpR']
        sp = J['spine']
        cs, sn = math.cos(sp), math.sin(sp)
        mx, my = ch[0] * 0.45 + hp[0] * 0.55, ch[1] * 0.45 + hp[1] * 0.55
        ww = 0.062 * H
        bw = 0.095 * H * self.d['bust_w']
        bx, by = ch[0] * 0.8 + hp[0] * 0.2, ch[1] * 0.8 + hp[1] * 0.2
        hw = 0.105 * H * self.d['hip_w']
        # shoulder girdle: rounded deltoids over the arm roots (the arm joints are hidden, like the
        # rig's own shoulder caps), joined by the upper chest; one outer ink line
        dr = 0.025 * H
        def girdle():
            # round deltoid caps + an upper chest that tapers into the armpits with curves (no boxy
            # corners under the arms); the top edge dips a little toward the neck like a trapezius
            c.new_sub_path(); c.arc(sl[0], sl[1], dr, 0, 2 * math.pi)
            c.new_sub_path(); c.arc(sr[0], sr[1], dr, 0, 2 * math.pi)
            c.new_sub_path()
            c.move_to(sl[0], sl[1] - dr * 0.95)
            c.curve_to(sl[0] + 0.05 * H, sl[1] - dr * 0.75, sr[0] - 0.05 * H, sr[1] - dr * 0.75, sr[0], sr[1] - dr * 0.95)
            c.curve_to(sr[0] + dr * 0.6 * cs, sr[1] + dr * 0.3, sr[0] + dr * 0.1 * cs, sr[1] + 0.045 * H, sr[0] - 0.03 * H * cs, sr[1] + 0.075 * H)
            c.line_to(sl[0] + 0.03 * H * cs, sl[1] + 0.075 * H)
            c.curve_to(sl[0] - dr * 0.1 * cs, sl[1] + 0.045 * H, sl[0] - dr * 0.6 * cs, sl[1] + dr * 0.3, sl[0], sl[1] - dr * 0.95)
            c.close_path()
        if mode == 'color':
            girdle(); c.set_source_rgb(*INK); c.set_line_width(lw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
            girdle(); c.set_fill_rule(cairo.FILL_RULE_WINDING); c.set_source_rgb(*self.skin); c.fill()
            # deltoid shade on the far side of each cap
            for sp_ in (sl, sr):
                c.save(); c.new_sub_path(); c.arc(sp_[0], sp_[1], dr, 0, 2 * math.pi); c.clip()
                g = cairo.RadialGradient(sp_[0] - dr * 0.4, sp_[1] - dr * 0.4, dr * 0.2, sp_[0], sp_[1], dr * 1.1)
                g.add_color_stop_rgba(0, *self.skin, 0); g.add_color_stop_rgba(0.7, *self.skin, 0); g.add_color_stop_rgba(1, *self.shade, 0.45)
                c.set_source(g); c.paint(); c.restore()
        else:
            girdle(); c.set_source_rgba(*sil); c.fill()
        # body silhouette (chest to the leg line); the costume pieces are cut from it
        def suit_path():
            c.move_to(sl[0] + 0.035 * H * cs, sl[1] + 0.0 * H)
            c.curve_to(bx - bw * cs, by - bw * sn - 0.02 * H, bx - bw * 1.05 * cs, by + 0.03 * H, mx - ww * cs, my - ww * sn)
            c.curve_to(mx - ww * 1.1 * cs, my + 0.06 * H, hp[0] - hw * cs, hp[1] - hw * sn - 0.03 * H, hp[0] - hw * 0.95 * cs, hp[1] - hw * sn + 0.035 * H)
            c.curve_to(hp[0] - hw * 0.5 * cs, hp[1] + 0.03 * H, hp[0] - 0.03 * H, hp[1] + 0.085 * H, hp[0], hp[1] + 0.09 * H)
            c.curve_to(hp[0] + 0.03 * H, hp[1] + 0.085 * H, hp[0] + hw * 0.5 * cs, hp[1] + 0.03 * H, hp[0] + hw * 0.95 * cs, hp[1] + hw * sn + 0.035 * H)
            c.curve_to(hp[0] + hw * cs, hp[1] + hw * sn - 0.03 * H, mx + ww * 1.1 * cs, my + 0.06 * H, mx + ww * cs, my + ww * sn)
            c.curve_to(bx + bw * 1.05 * cs, by + 0.03 * H, bx + bw * cs, by + bw * sn - 0.02 * H, sr[0] - 0.035 * H * cs, sr[1])
            c.curve_to(sr[0] - 0.05 * H, sr[1] + 0.05 * H, sl[0] + 0.05 * H, sl[1] + 0.05 * H, sl[0] + 0.035 * H * cs, sl[1])
            c.close_path()

        outfit = self.d.get('outfit', 'onepiece')
        trim, hw_col = _hex(self.d['trim']), _hex(self.d['hardware'])
        if mode != 'color':
            suit_path(); self._fill_ink(c, None, lw, mode, sil)
            return
        # torso-local frame: origin at the hip joint, +y down the spine axis (so bands stay level
        # with the body when she leans)
        def local():
            c.translate(hp[0], hp[1]); c.rotate(sp)
        lb_y = -0.24 * H  # bust line in local units
        if outfit == 'onepiece':
            suit_path(); self._fill_ink(c, self.pat, lw, mode, sil)
            pieces = [suit_path]
        else:
            # skin midriff under the pieces, with a soft side shade and a navel mark
            suit_path(); self._fill_ink(c, self.skin, lw, mode, sil)
            c.save(); suit_path(); c.clip(); local()
            g = cairo.LinearGradient(-hw, 0, hw, 0)
            g.add_color_stop_rgba(0, *self.shade, 0.0); g.add_color_stop_rgba(0.62, *self.shade, 0.0); g.add_color_stop_rgba(1, *self.shade, 0.7)
            c.set_source(g); c.paint()
            c.move_to(-0.004 * H, -0.075 * H); c.curve_to(-0.006 * H, -0.065 * H, 0.004 * H, -0.062 * H, 0.004 * H, -0.072 * H)
            c.set_source_rgba(*INK, 0.55); c.set_line_width(lw * 0.5); c.stroke()
            c.restore()
            if outfit == 'bandeau':
                def top():  # tube top: a level band across the bust, no straps
                    c.save(); local()
                    c.move_to(-hw * 1.6, lb_y - 0.042 * H)
                    c.curve_to(-0.4 * hw, lb_y - 0.052 * H, 0.4 * hw, lb_y - 0.052 * H, hw * 1.6, lb_y - 0.042 * H)
                    c.line_to(hw * 1.6, lb_y + 0.05 * H)
                    c.curve_to(0.4 * hw, lb_y + 0.058 * H, -0.4 * hw, lb_y + 0.058 * H, -hw * 1.6, lb_y + 0.05 * H)
                    c.close_path(); c.restore()

                def bottom():  # bikini bottom, sits on the hip bones, side ties
                    c.save(); local()
                    c.move_to(-hw * 1.6, -0.03 * H)
                    c.curve_to(-0.4 * hw, -0.012 * H, 0.4 * hw, -0.012 * H, hw * 1.6, -0.03 * H)
                    c.line_to(hw * 1.6, 0.2 * H); c.line_to(-hw * 1.6, 0.2 * H); c.close_path(); c.restore()
            else:  # strappy villain two-piece: halter cups, crossed straps, high-cut bottom, rings
                def top():
                    c.save(); local()
                    for sd in (-1, 1):
                        cx0 = sd * bw * 0.48
                        c.move_to(cx0 - sd * bw * 0.05, lb_y - 0.055 * H)
                        c.curve_to(cx0 + sd * bw * 0.45, lb_y - 0.02 * H, cx0 + sd * bw * 0.6, lb_y + 0.03 * H, cx0 + sd * bw * 0.5, lb_y + 0.05 * H)
                        c.line_to(cx0 - sd * bw * 0.5, lb_y + 0.05 * H)
                        c.curve_to(cx0 - sd * bw * 0.55, lb_y + 0.01 * H, cx0 - sd * bw * 0.35, lb_y - 0.03 * H, cx0 - sd * bw * 0.05, lb_y - 0.055 * H)
                        c.close_path()
                    c.restore()

                def bottom():  # high-cut: rises to a point at the hips
                    c.save(); local()
                    c.move_to(-hw * 1.6, -0.055 * H)
                    c.line_to(-hw * 0.55, -0.02 * H)
                    c.curve_to(-0.2 * hw, -0.012 * H, 0.2 * hw, -0.012 * H, hw * 0.55, -0.02 * H)
                    c.line_to(hw * 1.6, -0.055 * H)
                    c.line_to(hw * 1.6, 0.2 * H); c.line_to(-hw * 1.6, 0.2 * H); c.close_path(); c.restore()
            pieces = [top, bottom]
            for pc in pieces:
                c.save(); suit_path(); c.clip(); pc(); c.set_source(self.pat); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(lw * 1.6); c.stroke(); c.restore()
            if outfit == 'strappy':
                # halter straps to the neck, an under-bust band and crossed straps to the hips (dark trim)
                c.save(); local()
                ny = -0.335 * H
                strap = lambda w: (c.set_line_width(w), c.set_line_cap(cairo.LINE_CAP_ROUND))
                segs = [((-bw * 0.5, lb_y - 0.052 * H), (-0.018 * H, ny)), ((bw * 0.5, lb_y - 0.052 * H), (0.018 * H, ny)),
                        ((-bw * 0.62, lb_y + 0.058 * H), (hw * 0.55, -0.026 * H)), ((bw * 0.62, lb_y + 0.058 * H), (-hw * 0.55, -0.026 * H))]
                for (p0, p1) in segs:
                    c.move_to(*p0); c.line_to(*p1); c.set_source_rgb(*INK); strap(0.016 * H); c.stroke()
                    c.move_to(*p0); c.line_to(*p1); c.set_source_rgb(*trim); strap(0.009 * H); c.stroke()
                c.move_to(-bw * 1.0, lb_y + 0.058 * H); c.line_to(bw * 1.0, lb_y + 0.058 * H)
                c.set_source_rgb(*INK); strap(0.014 * H); c.stroke()
                c.move_to(-bw * 1.0, lb_y + 0.058 * H); c.line_to(bw * 1.0, lb_y + 0.058 * H)
                c.set_source_rgb(*trim); strap(0.007 * H); c.stroke()
                # double side straps over the hips
                for sd in (-1, 1):
                    for k, yy in enumerate((-0.062 * H, -0.08 * H)):
                        c.move_to(sd * hw * 0.62, -0.03 * H - k * 0.012 * H); c.line_to(sd * hw * 1.15, yy)
                        c.set_source_rgb(*INK); strap(0.012 * H); c.stroke()
                        c.move_to(sd * hw * 0.62, -0.03 * H - k * 0.012 * H); c.line_to(sd * hw * 1.15, yy)
                        c.set_source_rgb(*trim); strap(0.006 * H); c.stroke()
                # metal rings where the straps meet
                for (rx, ry) in ((0, ny + 0.004 * H), (-hw * 0.55, -0.026 * H), (hw * 0.55, -0.026 * H), (0, lb_y + 0.058 * H)):
                    c.arc(rx, ry, 0.011 * H, 0, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(0.012 * H); c.stroke_preserve()
                    c.set_source_rgb(*hw_col); c.set_line_width(0.006 * H); c.stroke()
                c.restore()
            elif outfit == 'bandeau':
                # side ties on the bottom and a gathered knot at the front of the band
                c.save(); local()
                for sd in (-1, 1):
                    kx = sd * hw * 0.98
                    for dx, dy in ((0.02, 0.03), (0.012, 0.045)):
                        c.move_to(kx, -0.02 * H); c.curve_to(kx + sd * dx * H, -0.01 * H, kx + sd * dx * H, dy * H * 0.5, kx + sd * dx * 0.6 * H, dy * H)
                        c.set_source_rgb(*INK); c.set_line_width(0.012 * H); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve()
                        c.set_source_rgb(*trim); c.set_line_width(0.006 * H); c.stroke()
                c.move_to(0, lb_y - 0.045 * H); c.curve_to(-0.01 * H, lb_y, 0.01 * H, lb_y + 0.02 * H, 0, lb_y + 0.055 * H)
                c.set_source_rgba(*INK, 0.7); c.set_line_width(lw * 0.8); c.stroke()
                c.arc(0, lb_y + 0.005 * H, 0.014 * H, 0, 2 * math.pi); c.set_source_rgb(*hw_col); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(lw * 0.8); c.stroke()
                c.restore()
            # collarbones on the open neckline
            c.save(); local()
            for sd in (-1, 1):
                c.move_to(sd * 0.012 * H, -0.31 * H); c.curve_to(sd * 0.03 * H, -0.305 * H, sd * 0.05 * H, -0.31 * H, sd * 0.07 * H, -0.305 * H)
            c.set_source_rgba(*INK, 0.45); c.set_line_width(lw * 0.55); c.stroke(); c.restore()
        # cel shade + sheen on the costume pieces so they read as shaped, like the rig's shading
        for pc in pieces:
            c.save(); suit_path(); c.clip(); pc(); c.clip()
            g = cairo.LinearGradient(hp[0] - hw, 0, hp[0] + hw, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.16); g.add_color_stop_rgba(0.45, 0, 0, 0, 0)
            g.add_color_stop_rgba(0.62, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0.05, 0.0, 0.1, 0.38)
            c.set_source(g); c.paint()
            if outfit == 'onepiece':
                c.move_to(bx - bw * 0.85 * cs, by + 0.045 * H); c.curve_to(bx - bw * 0.3, by + 0.07 * H, bx + bw * 0.3, by + 0.07 * H, bx + bw * 0.85 * cs, by + 0.045 * H)
                c.set_source_rgba(0.05, 0, 0.1, 0.35); c.set_line_width(lw * 1.4); c.stroke()
            c.restore()
        if outfit == 'onepiece':
            # neckline trim and a gold side-ring at the hip cut
            c.save(); suit_path(); c.clip()
            c.move_to(sl[0] + 0.035 * H * cs, sl[1]); c.curve_to(sl[0] + 0.05 * H, sl[1] + 0.05 * H, sr[0] - 0.05 * H, sr[1] + 0.05 * H, sr[0] - 0.035 * H * cs, sr[1])
            c.set_source_rgb(*trim); c.set_line_width(0.014 * H); c.stroke(); c.restore()
            rx, ry = hp[0] + hw * 0.8 * cs, hp[1] + hw * sn - 0.01 * H
            c.arc(rx, ry, 0.012 * H, 0, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(0.012 * H); c.stroke_preserve()
            c.set_source_rgb(*hw_col); c.set_line_width(0.006 * H); c.stroke()
        # one outer ink line around the whole figure's torso, heavier than inner detail
        suit_path(); c.set_source_rgb(*INK); c.set_line_width(lw * 1.6); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

    def coverage_points(self, J, H):
        """Points (figure space) that the costume must cover: both bust points and the hip centre."""
        hp, sp = J['hip'], J['spine']
        bw = 0.095 * H * self.d['bust_w']
        out = []
        for lx, ly in ((-bw * 0.48, -0.23 * H), (bw * 0.48, -0.23 * H), (0, 0.04 * H), (0, 0.0)):
            out.append((hp[0] + lx * math.cos(sp) - ly * math.sin(sp), hp[1] + lx * math.sin(sp) + ly * math.cos(sp)))
        return out


def dance_pose(t, phase=0.0, style=0, energy=1.0, freeze=None):
    """Beat-driven party dance. t in beats. style 0: hip sway arms up; 1: one hand on hip,
    shoulder shimmy; 2: bounce with arm waves. freeze: a pose dict to hold instead."""
    if freeze is not None:
        return dict(freeze)
    b = (t + phase) * math.pi
    sway = math.sin(b) * 34 * energy
    bounce = (abs(math.sin(b)) * -18 + 9) * energy
    p = dict(hip_x=sway, bounce=bounce, lean=-math.sin(b) * 5 * energy, head=math.sin(b + 0.6) * 8,
             hair_swing=math.sin(b - 0.8) * 22 * energy, smile=0.8)
    if style == 0:
        p.update(uaL=-150 + math.sin(b) * 15, faL=-25, uaR=150 + math.sin(b) * 15, faR=25)
    elif style == 1:
        p.update(uaL=-35, faL=110, uaR=165 + math.sin(b * 2) * 10, faR=20 + math.sin(b * 2) * 25)
    else:
        p.update(uaL=-80 + math.sin(b * 2) * 40, faL=-40, uaR=80 + math.sin(b * 2 + 1) * 40, faR=40)
    p.update(thL=8 + math.sin(b) * 6, shLk=-4 - max(0, math.sin(b)) * 14,
             thR=-6 + math.sin(b) * 6, shRk=6 + max(0, -math.sin(b)) * 14)
    return p
