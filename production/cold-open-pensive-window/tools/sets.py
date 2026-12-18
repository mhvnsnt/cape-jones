"""Backgrounds for the cold open, drawn as 2D vector plates (cairo), world size 3840x2160.

INTERIOR follows the owner's canonical room (cape-jones-rig/canonical-room-20261101.jpg and the
empty plate canonical-room-3d-2d-20261101/canonical-room-2d-from-3d-20261101.png): purple-pink
walls, pink neon tube, wood 4-pane window, pink wingback chair right beside the window, small
blue side table with a mug, thin floor lamp. Night version for the party.
EXTERIOR follows docs/environments/HOUSE-DESIGN.md: plain single-story ranch, beige siding,
brown shingle roof, patchy lawn, one sad bush, slightly crooked mailbox, cracked driveway.
"""
import math, random
import cairo

INK = (0.07, 0.05, 0.09)
WORLD = (3840, 2160)


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def ink(c, fill, lw=7):
    if fill is not None:
        if isinstance(fill, cairo.Pattern):
            c.set_source(fill)
        else:
            c.set_source_rgb(*fill)
        c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(lw)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *col) if len(col) == 4 else g.add_color_stop_rgb(o, *col)
    return g


# ---------------- interior ----------------
INT = dict(window=(1330, 560, 2150, 1230), floor_y=1480, chair_cx=2720,
           seat_top=1400, seat_sink=50)  # seat base top edge; how far a sitter sinks into the cushion


def night_panes(c, x0, y0, x1, y1, t=0.0):
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.set_source(lin(0, y0, 0, y1, [(0, rgb('#0d0f2e')), (0.7, rgb('#232a5c')), (1, rgb('#3d2a5e'))]))
    c.fill()
    rnd = random.Random(2)
    for _ in range(40):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y0 + (y1 - y0) * 0.7)
        c.arc(x, y, rnd.uniform(1.5, 3.5), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 0.9, 0.5 + 0.5 * math.sin(t * 2 + x)); c.fill()
    # moon
    mx, my = x0 + (x1 - x0) * 0.7, y0 + (y1 - y0) * 0.28
    c.arc(mx, my, 70, 0, 2 * math.pi); c.set_source_rgb(*rgb('#f4ecc8')); c.fill()
    c.arc(mx + 30, my - 18, 62, 0, 2 * math.pi); c.set_source_rgb(*rgb('#1a1d45')); c.fill()
    # neighbour rooftops
    c.move_to(x0, y1); c.line_to(x0, y1 - 150); c.line_to(x0 + 220, y1 - 250); c.line_to(x0 + 440, y1 - 150)
    c.line_to(x0 + 520, y1 - 150); c.line_to(x0 + 520, y1 - 110); c.line_to(x1, y1 - 110); c.line_to(x1, y1); c.close_path()
    c.set_source_rgb(*rgb('#120d24')); c.fill()
    c.rectangle(x0 + 120, y1 - 140, 40, 34); c.set_source_rgb(*rgb('#f2c46a')); c.fill()


def window_frame(c, x0, y0, x1, y1, lw=8, wood='#8a5a34', wood_dark='#5d3a1f'):
    fw = 34
    c.rectangle(x0 - fw, y0 - fw, x1 - x0 + 2 * fw, y1 - y0 + 2 * fw)
    c.rectangle(x1, y0, -(x1 - x0), y1 - y0)
    ink(c, rgb(wood), lw)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    c.rectangle(mx - 12, y0, 24, y1 - y0); ink(c, rgb(wood), lw)
    c.rectangle(x0, my - 12, x1 - x0, 24); ink(c, rgb(wood), lw)
    # sill
    c.rectangle(x0 - fw - 30, y1 + fw - 6, x1 - x0 + 2 * fw + 60, 40); ink(c, rgb(wood_dark), lw)
    # glass glints
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(10)
    for gx, gy in ((x0 + 40, y0 + 120), (mx + 40, my + 110)):
        c.move_to(gx, gy); c.line_to(gx + 90, gy - 90); c.stroke()


def chair(c, cx, part='all'):
    """Pink wingback, three-quarter, facing screen-left. 'back' = behind the sitter, 'front' = cushion lip."""
    pink, pdark, wood = rgb('#d9668f'), rgb('#a84470'), rgb('#7a4a2a')
    s = 1.0
    if part in ('all', 'back'):
        # legs
        for lx in (-300, 250):
            c.rectangle(cx + lx, 1720, 40, 110); ink(c, wood, 7)
        # back + wings
        c.move_to(cx - 330, 1350)
        c.curve_to(cx - 360, 1000, cx - 320, 760, cx - 220, 700)
        c.curve_to(cx - 120, 600, cx + 230, 590, cx + 330, 690)
        c.curve_to(cx + 400, 760, cx + 380, 1050, cx + 360, 1360)
        c.close_path(); ink(c, pink, 8)
        c.move_to(cx - 220, 720); c.curve_to(cx - 150, 900, cx - 160, 1150, cx - 200, 1340)
        c.move_to(cx + 260, 700); c.curve_to(cx + 200, 900, cx + 210, 1150, cx + 240, 1350)
        c.set_source_rgb(*pdark); c.set_line_width(7); c.stroke()
        # inner back shade
        c.move_to(cx - 190, 760); c.curve_to(cx - 80, 690, cx + 160, 690, cx + 240, 760)
        c.line_to(cx + 220, 1340); c.line_to(cx - 180, 1340); c.close_path()
        c.set_source_rgba(*pdark, 0.45); c.fill()
        # seat base
        c.move_to(cx - 360, 1400); c.line_to(cx + 380, 1400); c.line_to(cx + 360, 1730); c.line_to(cx - 340, 1730); c.close_path()
        ink(c, pdark, 8)
        # arms (scroll wood fronts), both behind the sitter
        for ax, d in ((cx - 380, 1), (cx + 330, -1)):
            c.move_to(ax, 1200); c.curve_to(ax - 10 * d, 1160, ax + 90, 1140, ax + 110, 1190)
            c.line_to(ax + 100, 1720); c.line_to(ax + 5, 1720); c.close_path(); ink(c, pink, 8)
            c.rectangle(ax + 10, 1240, 70, 460); ink(c, wood, 6)
            c.arc(ax + 45, 1300, 26, 0, 2 * math.pi); ink(c, wood, 5)
            c.arc(ax + 45, 1300, 11, 0, 2 * math.pi); ink(c, rgb('#5a341b'), 4)
    if part in ('all', 'front'):
        c.move_to(cx - 300, 1450); c.curve_to(cx - 100, 1430, cx + 150, 1430, cx + 320, 1450)
        c.line_to(cx + 320, 1520); c.curve_to(cx + 150, 1500, cx - 100, 1500, cx - 300, 1520); c.close_path()
        ink(c, pink, 7)


def interior(c, t=0.0, party=1.0, lights_frozen_at=None):
    W, H = WORLD
    fy = INT['floor_y']
    # wall
    c.rectangle(0, 0, W, fy)
    c.set_source(lin(0, 0, 0, fy, [(0, rgb('#6f3f8f')), (0.25, rgb('#b06fc2')), (1, rgb('#c27fc8'))])); c.fill()
    # corner line + side wall hint at left
    c.move_to(0, 0); c.line_to(420, 230); c.line_to(420, fy - 120); c.line_to(0, fy + 120); c.close_path()
    c.set_source(lin(0, 0, 420, 0, [(0, rgb('#7a4a95')), (1, rgb('#a565b8'))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.move_to(420, 230); c.line_to(W, 230); c.set_line_width(5); c.stroke()
    c.rectangle(420, 0, W - 420, 230); c.set_source(lin(0, 0, 0, 230, [(0, rgb('#4e2a69')), (1, rgb('#6d3d8a'))])); c.fill()
    # floor
    c.move_to(0, fy + 120); c.line_to(420, fy - 120); c.line_to(W, fy - 120); c.line_to(W, H); c.line_to(0, H); c.close_path()
    c.set_source(lin(0, fy - 120, 0, H, [(0, rgb('#a2508f')), (1, rgb('#c86aa6'))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # neon tube (pink) with glow
    for w_, a_ in ((60, 0.10), (34, 0.2), (16, 0.45)):
        c.set_line_width(w_); c.set_source_rgba(1, 0.4, 0.9, a_); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(1250, 330); c.line_to(3700, 330); c.stroke()
    c.set_line_width(10); c.set_source_rgb(1, 0.85, 1); c.move_to(1250, 330); c.line_to(3700, 330); c.stroke()
    # party lights: moving coloured spots on the wall
    tt = lights_frozen_at if lights_frozen_at is not None else t
    for i, col in enumerate(((1, .25, .7), (.35, .6, 1), (1, .8, .3), (.6, 1, .6))):
        x = 1900 + 1500 * math.sin(tt * 0.9 + i * 1.7)
        y = 750 + 380 * math.sin(tt * 1.3 + i * 2.3)
        g = cairo.RadialGradient(x, y, 0, x, y, 300)
        g.add_color_stop_rgba(0, *col, 0.33 * party); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.arc(x, y, 300, 0, 2 * math.pi); c.fill()
    # poster (original art: a lazy cat)
    c.rectangle(560, 520, 330, 430); ink(c, rgb('#e89ac4'), 6)
    c.save(); c.translate(725, 800); c.scale(1.6, 0.8); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); ink(c, rgb('#b57fa9'), 5)
    c.arc(650, 760, 42, 0, 2 * math.pi); ink(c, rgb('#b57fa9'), 5)
    # window
    x0, y0, x1, y1 = INT['window']
    night_panes(c, x0, y0, x1, y1, t)
    window_frame(c, x0, y0, x1, y1)
    # floor lamp (corner, left of window)
    c.rectangle(1110, 900, 10, 560); c.set_source_rgb(*INK); c.fill()
    c.move_to(1060, 900); c.line_to(1170, 900); c.line_to(1145, 800); c.line_to(1085, 800); c.close_path(); ink(c, rgb('#e6b7a6'), 5)
    c.save(); c.translate(1115, 1470); c.scale(1, 0.25); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); ink(c, rgb('#2b2233'), 5)
    # side table with mug, between window and chair
    tx = 2240
    c.save(); c.translate(tx, 1250); c.scale(1, 0.3); c.arc(0, 0, 120, 0, 2 * math.pi); c.restore(); ink(c, rgb('#5b6fd0'), 6)
    for lx in (-80, -10, 60):
        c.rectangle(tx + lx, 1270, 22, 330); ink(c, rgb('#4a5cb8'), 5)
    c.rectangle(tx - 30, 1160, 60, 70); ink(c, rgb('#f0eef2'), 5)
    c.arc(tx + 40, 1195, 22, -1.2, 1.2); c.set_line_width(7); c.stroke()


# ---------------- exterior ----------------
EXT = dict(window=(2180, 1000, 2800, 1430))


def exterior(c, t=0.0):
    W, H = WORLD
    c.rectangle(0, 0, W, H)
    c.set_source(lin(0, 0, 0, H, [(0, rgb('#090a24')), (0.55, rgb('#1f2050')), (1, rgb('#2a2152'))])); c.fill()
    rnd = random.Random(9)
    for _ in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 900)
        c.arc(x, y, rnd.uniform(1.5, 4), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, .9, .35 + .4 * (0.5 + 0.5 * math.sin(t * 3 + x))); c.fill()
    c.arc(3300, 330, 110, 0, 2 * math.pi); c.set_source_rgb(*rgb('#f4ecc8')); c.fill()
    # far palm trees (two streets over)
    for px in (300, 3550):
        c.set_source_rgb(*rgb('#120f2a')); c.set_line_width(26); c.move_to(px, 1500); c.curve_to(px + 30, 1200, px + 10, 1000, px + 60, 820); c.stroke()
        for a in range(7):
            ang = -math.pi / 2 + (a - 3) * 0.45
            c.move_to(px + 60, 820); c.curve_to(px + 60 + 180 * math.cos(ang), 820 + 180 * math.sin(ang) - 60,
                                                   px + 60 + 300 * math.cos(ang), 820 + 300 * math.sin(ang) + 40,
                                                   px + 60 + 320 * math.cos(ang), 820 + 330 * math.sin(ang) + 120)
            c.set_line_width(22); c.stroke()
    # lawn
    c.rectangle(0, 1620, W, H - 1620); c.set_source(lin(0, 1620, 0, H, [(0, rgb('#24402e')), (1, rgb('#1a2c22'))])); c.fill()
    for _ in range(25):
        x, y = rnd.uniform(0, W), rnd.uniform(1680, H)
        c.save(); c.translate(x, y); c.scale(1, 0.3); c.arc(0, 0, rnd.uniform(40, 110), 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*rgb('#3b3a2a'), 0.6); c.fill()
    # house body (ranch, beige siding)
    hx0, hx1, hy0, hy1 = 700, 3300, 820, 1640
    c.rectangle(hx0, hy0, hx1 - hx0, hy1 - hy0); ink(c, rgb('#8f8262'), 9)
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(4)
    for y in range(hy0 + 40, hy1, 44):
        c.move_to(hx0, y); c.line_to(hx1, y); c.stroke()
    # roof
    c.move_to(560, 860); c.line_to(1000, 560); c.line_to(3000, 560); c.line_to(3440, 860); c.close_path()
    ink(c, rgb('#4b3326'), 9)
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4)
    for y in range(600, 860, 40):
        f = (y - 560) / 300
        c.move_to(1000 - 440 * f, y); c.line_to(3000 + 440 * f, y); c.stroke()
    # door
    c.rectangle(1500, 1150, 260, 470); ink(c, rgb('#6b4a35'), 8)
    c.arc(1720, 1400, 14, 0, 2 * math.pi); ink(c, rgb('#d8b45a'), 4)
    c.rectangle(1420, 1620, 420, 40); ink(c, rgb('#6e6a63'), 6)
    # dark bedroom window (left)
    c.rectangle(880, 1040, 420, 340); ink(c, rgb('#151634'), 8)
    window_frame(c, 880, 1040, 1300, 1380, lw=8, wood='#e8dfc9', wood_dark='#bfb39a')
    # the living room window: frame drawn by caller after the shade/silhouettes
    # bush
    for bx, by, br in ((2050, 1600, 90), (2140, 1570, 110), (2240, 1610, 80)):
        c.arc(bx, by, br, 0, 2 * math.pi); ink(c, rgb('#2f5a34'), 7)
    # driveway (cracked)
    c.move_to(3300, 1640); c.line_to(3600, 1640); c.line_to(3840, H); c.line_to(3150, H); c.close_path(); ink(c, rgb('#5e5c58'), 7)
    c.set_source_rgb(*INK); c.set_line_width(4)
    c.move_to(3420, 1760); c.line_to(3470, 1850); c.line_to(3440, 1930); c.line_to(3520, 2060); c.stroke()
    # crooked mailbox
    c.save(); c.translate(500, 1900); c.rotate(math.radians(-7))
    c.rectangle(-12, -300, 24, 300); ink(c, rgb('#6b4a35'), 5)
    c.move_to(-90, -300); c.line_to(90, -300); c.line_to(90, -380); c.curve_to(90, -430, -90, -430, -90, -380); c.close_path()
    ink(c, rgb('#9aa0a8'), 6)
    c.rectangle(70, -420, 14, 70); ink(c, rgb('#c8343a'), 4)
    c.restore()


def ext_window_glow(c, t, party=1.0):
    x0, y0, x1, y1 = EXT['window']
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.set_source(lin(0, y0, 0, y1, [(0, rgb('#f0a6e6')), (1, rgb('#d277d4'))])); c.fill()
    # party light flicker on the shade
    for i, col in enumerate(((1, .3, .7), (.4, .6, 1), (1, .85, .3))):
        x = (x0 + x1) / 2 + (x1 - x0) * 0.45 * math.sin(t * 1.1 + i * 2)
        g = cairo.RadialGradient(x, (y0 + y1) / 2, 0, x, (y0 + y1) / 2, 300)
        g.add_color_stop_rgba(0, *col, 0.35 * party); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.fill()


def ext_window_front(c):
    x0, y0, x1, y1 = EXT['window']
    window_frame(c, x0, y0, x1, y1, lw=8, wood='#e8dfc9', wood_dark='#bfb39a')
    # glow spill on siding + lawn
    g = cairo.RadialGradient((x0 + x1) / 2, (y0 + y1) / 2, 100, (x0 + x1) / 2, (y0 + y1) / 2, 900)
    g.add_color_stop_rgba(0, 1, 0.5, 0.9, 0.25); g.add_color_stop_rgba(1, 1, 0.5, 0.9, 0)
    c.set_source(g); c.paint()
