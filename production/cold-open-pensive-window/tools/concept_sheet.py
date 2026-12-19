"""Vector concept sheets for the three dancers + the group, in the show's comic style
(bold black outlines, flat bright colours, halftone pop background).

These are hand-built vector concepts from the dancer rig (tools/dancers.py). They are NOT the
AI-generated concepts in concepts/PROMPTS.md; those wait on a GPU route. Output: concepts/sheets/.
    python3 tools/concept_sheet.py
"""
import math, os, sys
import cairo
sys.path.insert(0, os.path.dirname(__file__))
import dancers as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/concepts/sheets"
W, H = 1920, 1080
INK = (0.07, 0.05, 0.09)
BG = {'velvet': ('#f2b33d', '#c2571f'), 'roxie': ('#ff8a3d', '#b3203a'), 'sable': ('#c9d4ea', '#5d5a8a')}
NOTES = {
    'velvet': ["Cheetah full one-piece, gold side ring", "Big dark curls, curly bangs over her eyes"],
    'roxie': ["Tiger bandeau top + high-waist bikini", "Long red hair, red bangs over her eyes, red lipstick"],
    'sable': ["Snow-leopard strappy two-piece, villain edge", "Brown waves, silver rings, harness straps"],
}


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def pop_bg(c, a, b):
    g = cairo.RadialGradient(W * 0.38, H * 0.5, 50, W * 0.38, H * 0.5, W * 0.8)
    g.add_color_stop_rgb(0, *rgb(a)); g.add_color_stop_rgb(1, *rgb(b)); c.set_source(g); c.paint()
    c.save(); c.translate(W * 0.38, H * 0.52)
    for k in range(24):   # starburst rays
        a0 = k / 24 * 2 * math.pi
        c.move_to(0, 0); c.line_to(2000 * math.cos(a0), 2000 * math.sin(a0)); c.line_to(2000 * math.cos(a0 + 0.12), 2000 * math.sin(a0 + 0.12))
        c.close_path(); c.set_source_rgba(1, 1, 1, 0.10); c.fill()
    c.restore()
    for y in range(0, H, 22):   # halftone dots, fading toward the centre
        for x in range(0, W, 22):
            d = math.hypot(x - W * 0.38, y - H * 0.5) / (W * 0.7)
            r = 6 * max(0, min(1, d - 0.15))
            if r > 0.4:
                c.arc(x + (11 if (y // 22) % 2 else 0), y, r, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.13); c.fill()


def title(c, text, x, y, size=72):
    c.select_font_face('Sans', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    c.move_to(x, y); c.text_path(text)
    c.set_source_rgb(*INK); c.set_line_width(14); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(1, 1, 1); c.fill()


def label(c, text, x, y, size=30):
    c.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    c.move_to(x, y); c.set_source_rgb(*INK); c.show_text(text)


def panel(c, x, y, w, h):
    c.rectangle(x + 10, y + 10, w, h); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
    c.rectangle(x, y, w, h); c.set_source_rgb(1, 0.97, 0.92); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()


def figure(c, d, x, y, sc, pose, clip=None):
    c.save()
    if clip: c.rectangle(*clip); c.clip()
    d.draw(c, x, y, sc, pose)
    c.restore()


def sheet(key):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    a, b = BG[key]; pop_bg(c, a, b)
    d = D.Dancer(key)
    figure(c, d, 680, 1065, 0.86, D.dance_pose(0.55, phase=0.2, style=0, energy=0.8))   # hero, big
    title(c, d.d['label'].upper(), 60, 120, 110)
    # side panels: three dance beats
    for i, (t, st) in enumerate(((0.1, 0), (0.35, 1), (0.8, 2))):
        px, py, pw, ph = 1290 + (i % 2) * 300, 70 + (i // 2) * 470 if i < 2 else 540, 280, 440
        if i == 2: px, py = 1290, 540
        panel(c, px, py, pw, ph)
        figure(c, d, px + pw / 2, py + ph - 14, 0.34, D.dance_pose(t, phase=i * 0.4, style=st), clip=(px, py, pw, ph))
    # palette + notes
    panel(c, 1590, 540, 280, 440)
    sw = [d.d['skin'], d.d['hair'], d.d['suit'], d.d['suit_dark'], d.d['lips'], d.d['hardware']]
    for i, col in enumerate(sw):
        cx, cy = 1640 + (i % 3) * 90, 600 + (i // 3) * 95
        c.arc(cx, cy, 34, 0, 2 * math.pi); c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(19)
    y = 790
    for line in NOTES[key]:
        words, cur = line.split(), ''
        for w_ in words:
            if c.text_extents(cur + ' ' + w_).width > 245: label(c, cur.strip(), 1605, y, 19); y += 28; cur = ''
            cur += ' ' + w_
        label(c, cur.strip(), 1605, y, 19); y += 40
    label(c, 'Vector concept (rig), not AI art', 60, 1050, 22)
    return s


def group():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    pop_bg(c, '#e88ad8', '#4b1f6e')
    for key, x, st, ph in (('sable', 1450, 2, 1.0), ('velvet', 520, 0, 0.0), ('roxie', 960, 1, 0.5)):
        figure(c, D.Dancer(key), x, 1060, 0.80, D.dance_pose(0.4, phase=ph, style=st, energy=0.9))
    title(c, 'VELVET  ROXIE  SABLE', 60, 120, 96)
    label(c, 'Vector concept (rig), not AI art', 60, 1050, 22)
    return s


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in ('velvet', 'roxie', 'sable'):
        sheet(k).write_to_png(f"{OUT}/{k}-concept-sheet.png")
    group().write_to_png(f"{OUT}/group-concept.png")
    print('wrote', sorted(os.listdir(OUT)))
