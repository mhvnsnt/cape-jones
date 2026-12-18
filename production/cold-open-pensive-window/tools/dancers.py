"""The three dancers: original 2D cutout rigs, drawn as vector pieces (cairo).

One base design, reskinned three ways (skin, hair, print, height, build), the way a
TV cartoon builds a trio. Each rig is a joint hierarchy (hip root -> spine -> chest ->
neck -> head; shoulders -> upper arm -> forearm -> hand; hips -> thigh -> shin -> foot)
with pieces drawn back to front. Modes: 'color' for the room, 'silhouette' for the
window shade. Non-explicit by design: full one-piece costumes, party dancing.

Design sheet: docs/DANCERS.md in this folder.
"""
import math, random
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
                   suit='#e3ae3a', suit_dark='#3a2410', eyes_hidden=False, seed=3),
    'roxie': dict(label='Roxie', skin='#f3d3c0', skin_shade='#d9ad97', hair='#c4321f', hair_hi='#e8583a',
                  hair_style='long_bangs', lips='#d0142a', height=1.07, hip_w=0.94, bust_w=0.95, print='tiger',
                  suit='#ef7d22', suit_dark='#231207', eyes_hidden=True, seed=7),
    'sable': dict(label='Sable', skin='#c08a5e', skin_shade='#9c6b45', hair='#5a3520', hair_hi='#7d5133',
                  hair_style='waves', lips='#a8484a', height=0.94, hip_w=1.06, bust_w=1.02, print='snow',
                  suit='#e9e6ec', suit_dark='#6d6873', eyes_hidden=False, seed=11),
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
        hw = 0.085 * H * self.d['hip_w']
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
            else:
                for k, x in enumerate((-0.75, -0.35, 0.05, 0.45, 0.8)):
                    c.new_sub_path(); c.arc(x * r, -r * 0.82 - 0.08 * r * (k % 2), r * 0.33, 0, 2 * math.pi)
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
        if not self.d['eyes_hidden']:
            for s in (-1, 1):
                ex, ey = s * r * 0.38, -r * 0.05
                c.save(); c.translate(ex, ey); c.scale(1, max(0.08, 1 - blink))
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
        self._fill_ink(c, self.hair, lw, mode, sil)
        self._arm(c, J, H, 'L', lw, mode, sil)
        self._leg(c, J, H, 'L', lw, mode, sil)
        self._leg(c, J, H, 'R', lw, mode, sil)
        self._torso(c, J, H, lw, mode, sil)
        # neck + head
        self._seg(c, J['chest'], J['neck'], 0.024 * H, 0.024 * H, skin, lw, mode, sil)
        hx, hy = J['head']
        c.save(); c.translate(hx, hy); c.rotate(J['head_ang']); c.scale(0.9, 1.08)
        c.arc(0, 0, 0.065 * H, 0, 2 * math.pi); c.restore()
        self._fill_ink(c, skin, lw, mode, sil)
        if mode == 'color':
            self._face(c, J, H, p, lw)
        self._hair_path(c, J, H, True, swing)
        self._fill_ink(c, self.hair, lw, mode, sil)
        self._arm(c, J, H, 'R', lw, mode, sil)
        c.restore()
        return J

    def _arm(self, c, J, H, side, lw, mode, sil):
        sh, el, wr = J['sh' + side], J['el' + side], J['wr' + side]
        self._seg(c, sh, el, 0.028 * H, 0.021 * H, self.skin, lw, mode, sil)
        a = J['fa_ang' + side]
        hx, hy = wr[0] + math.sin(a) * 0.028 * H, wr[1] + math.cos(a) * 0.028 * H
        self._seg(c, el, (hx, hy), 0.02 * H, 0.016 * H, self.skin, lw, mode, sil)
        c.save(); c.translate(hx, hy); c.rotate(-a); c.scale(0.7, 1.1)
        c.arc(0, 0, 0.026 * H, 0, 2 * math.pi); c.restore()
        self._fill_ink(c, self.skin, lw * 0.8, mode, sil)

    def _leg(self, c, J, H, side, lw, mode, sil):
        hp, kn, an = J['hp' + side], J['kn' + side], J['an' + side]
        self._seg(c, hp, kn, 0.05 * H, 0.03 * H, self.skin, lw, mode, sil)
        self._seg(c, kn, an, 0.03 * H, 0.017 * H, self.skin, lw, mode, sil)
        s = 1 if side == 'R' else -1
        c.move_to(an[0] - s * 0.018 * H, an[1] - 0.02 * H)
        c.curve_to(an[0] + s * 0.03 * H, an[1] - 0.01 * H, an[0] + s * 0.07 * H, an[1] + 0.02 * H, an[0] + s * 0.075 * H, an[1] + 0.04 * H)
        c.line_to(an[0] + s * 0.01 * H, an[1] + 0.035 * H)
        c.line_to(an[0] - s * 0.02 * H, an[1] + 0.04 * H)
        c.line_to(an[0] - s * 0.025 * H, an[1] + 0.0 * H)
        c.close_path()
        self._fill_ink(c, (0.86, 0.12, 0.38), lw * 0.8, mode, sil)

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
        # skin: neck-to-shoulder yoke
        c.move_to(sl[0], sl[1] - 0.012 * H)
        c.curve_to(sl[0] + 0.03 * H, sl[1] - 0.03 * H, sr[0] - 0.03 * H, sr[1] - 0.03 * H, sr[0], sr[1] - 0.012 * H)
        c.line_to(sr[0] - 0.01 * H * cs, sr[1] + 0.05 * H)
        c.line_to(sl[0] + 0.01 * H * cs, sl[1] + 0.05 * H)
        c.close_path()
        self._fill_ink(c, self.skin, lw, mode, sil)
        # one-piece: straps, scoop neckline, hourglass, modest leg line
        c.move_to(sl[0] + 0.035 * H * cs, sl[1] + 0.0 * H)
        c.curve_to(bx - bw * cs, by - bw * sn - 0.02 * H, bx - bw * 1.05 * cs, by + 0.03 * H, mx - ww * cs, my - ww * sn)
        c.curve_to(mx - ww * 1.1 * cs, my + 0.06 * H, hp[0] - hw * cs, hp[1] - hw * sn - 0.03 * H, hp[0] - hw * 0.95 * cs, hp[1] - hw * sn + 0.035 * H)
        c.curve_to(hp[0] - hw * 0.5 * cs, hp[1] + 0.03 * H, hp[0] - 0.03 * H, hp[1] + 0.085 * H, hp[0], hp[1] + 0.09 * H)
        c.curve_to(hp[0] + 0.03 * H, hp[1] + 0.085 * H, hp[0] + hw * 0.5 * cs, hp[1] + 0.03 * H, hp[0] + hw * 0.95 * cs, hp[1] + hw * sn + 0.035 * H)
        c.curve_to(hp[0] + hw * cs, hp[1] + hw * sn - 0.03 * H, mx + ww * 1.1 * cs, my + 0.06 * H, mx + ww * cs, my + ww * sn)
        c.curve_to(bx + bw * 1.05 * cs, by + 0.03 * H, bx + bw * cs, by + bw * sn - 0.02 * H, sr[0] - 0.035 * H * cs, sr[1])
        c.curve_to(sr[0] - 0.05 * H, sr[1] + 0.05 * H, sl[0] + 0.05 * H, sl[1] + 0.05 * H, sl[0] + 0.035 * H * cs, sl[1])
        c.close_path()
        self._fill_ink(c, self.pat if mode == 'color' else None, lw, mode, sil)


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
