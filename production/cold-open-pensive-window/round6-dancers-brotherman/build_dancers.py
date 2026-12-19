#!/usr/bin/env python3
"""Round 6 lane E dancers: concept sheets + layered rig parts + dance videos.
Uses the repo's own rig (source/dancers.py, from cape-jones
production/cold-open-pensive-window/tools/dancers.py) - existing material first,
no redraw, no credits spent. Sheets are CONCEPT V1 for Marq approval."""
import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.pylibs'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'source'))
import cairo
from PIL import Image, ImageDraw, ImageFont
from dancers import Dancer, DESIGNS, dance_pose, INK

ROOT = os.path.dirname(os.path.abspath(__file__))
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BG = (0.93, 0.91, 0.94)          # plain light gray-lavender sheet bg
CLUB = (0.16, 0.05, 0.24)

def surf(w, h, bg=None):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    if bg:
        c.set_source_rgb(*bg); c.paint()
    return s, c

def to_pil(s):
    w, h = s.get_width(), s.get_height()
    return Image.frombuffer('RGBA', (w, h), s.get_data(), 'raw', 'BGRA', s.get_stride(), 1).copy()

def label(img, text, xy, size=34, color=(20, 12, 28), anchor='la'):
    d = ImageDraw.Draw(img)
    d.text(xy, text, font=ImageFont.truetype(FB, size), fill=color, anchor=anchor)
    return img

NEUTRAL = dict(uaL=-18, faL=-6, uaR=18, faR=6, thL=5, shLk=-2, thR=-5, shRk=2, smile=0.7)
ARMS_UP = dict(uaL=-155, faL=-20, uaR=155, faR=20, thL=8, shLk=-6, thR=-8, shRk=6,
               hip_x=18, lean=-4, head=6, hair_swing=14, smile=0.9)
HIP_SWAY = dict(uaL=-40, faL=105, uaR=120, faR=35, thL=12, shLk=-16, thR=-4, shRk=4,
                hip_x=-30, lean=6, head=-8, hair_swing=-18, smile=0.9)

def render_dancer(key, pose, w=620, h=1080, bg=BG, scale=0.80):
    s, c = surf(w, h, bg)
    Dancer(key).draw(c, w / 2, h - 70, scale, pose)
    return to_pil(s).convert('RGB')

def concept_sheet(key):
    d = DESIGNS[key]
    panels = [('FRONT (rig source)', NEUTRAL), ('ARMS UP', ARMS_UP), ('HIP SWAY', HIP_SWAY)]
    W, H = 620 * 4 + 50, 1080 + 200
    sheet = Image.new('RGB', (W, H), (237, 232, 240))
    for i, (name, pose) in enumerate(panels):
        sheet.paste(render_dancer(key, pose), (10 + i * 630, 130))
        label(sheet, name, (20 + i * 630, H - 58), 30)
    big = render_dancer(key, dict(NEUTRAL, smile=0.9), w=900, h=1500, scale=1.18)
    head = big.crop((250, 30, 650, 430)).resize((560, 560))
    hx = 10 + 3 * 630
    sheet.paste(head, (hx + 30, 190))
    dr = ImageDraw.Draw(sheet); dr.rectangle([hx + 30, 190, hx + 590, 750], outline=(20, 12, 28), width=4)
    label(sheet, 'HEAD CLOSE-UP', (hx + 20, H - 58), 30)
    title = f"{d['label'].upper()}  -  CONCEPT V1 (existing dancers.py rig, for Marq approval)"
    label(sheet, title, (20, 26), 42)
    sub = (f"skin {d['skin']}  hair {d['hair']} ({d['hair_style']})  outfit {d['outfit']} "
           f"{d['print']} {d['suit']}  lips {d['lips']}  height {d['height']}  hips {d['hip_w']}"
           f"  eyes {'hidden by bangs' if d['eyes_hidden'] else 'visible'}")
    d2 = ImageDraw.Draw(sheet)
    d2.text((20, 78), sub, font=ImageFont.truetype(FR, 27), fill=(70, 55, 85))
    out = f'{ROOT}/concept/{key}-concept-v1.png'
    sheet.save(out); print(out, sheet.size)

def layered_parts(key):
    """True layered part PNGs: each rig layer rendered alone on transparency,
    same canvas/pivot space (feet at (310,1034), scale 0.92)."""
    outdir = f'{ROOT}/rigs/{key}'
    os.makedirs(outdir, exist_ok=True)
    dn = Dancer(key)
    pose = NEUTRAL
    J, H = dn.skeleton(pose)
    W, HH, SC, FX, FY = 620, 1080, 0.92, 310, 1034
    lw = 4.5
    def layer(name, fn):
        s, c = surf(W, HH)
        c.translate(FX, FY); c.scale(SC, SC)
        fn(c)
        to_pil(s).save(f'{outdir}/{name}.png')
    layer('01_hair_back', lambda c: (dn._hair_path(c, J, H, False, 0), dn._hair_fill(c, lw, 'color', None)))
    layer('02_arm_L', lambda c: dn._arm(c, J, H, 'L', lw, 'color', None))
    layer('03_arm_R', lambda c: dn._arm(c, J, H, 'R', lw, 'color', None))
    layer('04_leg_L', lambda c: dn._leg(c, J, H, 'L', lw, 'color', None))
    layer('05_leg_R', lambda c: dn._leg(c, J, H, 'R', lw, 'color', None))
    layer('06_torso_outfit', lambda c: dn._torso(c, J, H, lw, 'color', None))
    def head_layer(c):
        dn._limb(c, [J['chest'], J['neck'], J['head']], [(0, 0.026), (1.0, 0.023), (2.0, 0.02)], H, lw, 'color', None)
        hx, hy = J['head']; r = 0.065 * H
        c.save(); c.translate(hx, hy); c.rotate(J['head_ang'])
        c.move_to(-r * 0.92, -r * 0.1)
        c.curve_to(-r * 0.95, -r * 1.25, r * 0.95, -r * 1.25, r * 0.92, -r * 0.1)
        c.curve_to(r * 0.9, r * 0.45, r * 0.45, r * 0.95, 0, r * 1.02)
        c.curve_to(-r * 0.45, r * 0.95, -r * 0.9, r * 0.45, -r * 0.92, -r * 0.1)
        c.close_path(); c.restore()
        dn._fill_ink(c, dn.skin, lw, 'color', None)
        dn._face(c, J, H, pose, lw)
        dn._hair_path(c, J, H, True, 0); dn._hair_fill(c, lw, 'color', None)
        if dn.d['hair_style'] == 'curls':
            dn._curl_marks(c, J, H, lw)
    layer('07_head_hair_front', head_layer)
    joints = {k: [round(float(v[0]), 1), round(float(v[1]), 1)] for k, v in J.items()
              if isinstance(v, tuple)}
    rig = dict(character=DESIGNS[key]['label'], source='cape-jones production/cold-open-pensive-window/tools/dancers.py',
               canvas=[W, HH], feet_px=[FX, FY], scale=SC, height_units=H,
               design=DESIGNS[key], neutral_pose=pose, joints_neutral=joints,
               layers=['01_hair_back', '02_arm_L', '03_arm_R', '04_leg_L', '05_leg_R',
                       '06_torso_outfit', '07_head_hair_front'],
               dance='dance_pose(t_beats, phase, style 0/1/2, energy, freeze) in dancers.py',
               note='Layer PNGs are the neutral-pose render of each rig layer in shared pivot space; '
                    'animation is joint-pose driven (uaL/faL/uaR/faR/thL/shLk/thR/shRk/hip_x/bounce/lean/head/hair_swing).')
    json.dump(rig, open(f'{outdir}/rig.json', 'w'), indent=1)
    print(outdir, 'layers+rig.json')

def group_lineup():
    W, H = 1920, 1180
    s, c = surf(W, H, BG)
    for key, x in (('velvet', 400), ('roxie', 960), ('sable', 1520)):
        Dancer(key).draw(c, x, H - 110, 0.84, NEUTRAL)
    img = to_pil(s).convert('RGB')
    for name, x in (('VELVET', 400), ('ROXIE (tallest)', 960), ('SABLE', 1520)):
        label(img, name, (x, H - 88), 36, anchor='ma')
    label(img, 'VELVET / ROXIE / SABLE - CONCEPT V1 LINEUP (existing rig, for Marq approval)', (W // 2, 24), 40, anchor='ma')
    img.save(f'{ROOT}/concept/group-lineup-v1.png'); print('group lineup')

def club_bg(c, W, H, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.10, 0.03, 0.18); g.add_color_stop_rgb(0.75, 0.24, 0.07, 0.34)
    g.add_color_stop_rgb(1, 0.08, 0.02, 0.12)
    c.set_source(g); c.paint()
    # light beams sweeping
    for i, col in enumerate([(1, 0.25, 0.6), (0.2, 0.8, 1), (1, 0.8, 0.2)]):
        bx = W * (0.2 + 0.3 * i) + math.sin(t * 1.7 + i * 2.1) * 160
        c.set_source_rgba(*col, 0.13)
        c.move_to(W * (0.2 + 0.3 * i), 0); c.line_to(bx - 190, H - 90); c.line_to(bx + 190, H - 90)
        c.close_path(); c.fill()
    c.set_source_rgb(0.13, 0.05, 0.20); c.rectangle(0, H - 90, W, 90); c.fill()
    c.set_source_rgba(1, 0.4, 0.8, 0.8); c.set_line_width(4)
    c.move_to(0, H - 90); c.line_to(W, H - 90); c.stroke()

def dance_video():
    W, H, FPS, SEC = 1280, 720, 12, 8  # drawings on twos, encoded 24fps
    os.makedirs(f'{ROOT}/frames/dance', exist_ok=True)
    cast = [('velvet', 300, 0, 0.0), ('roxie', 640, 1, 0.5), ('sable', 980, 2, 1.0)]
    dancers = {k: Dancer(k) for k, *_ in cast}
    for f in range(FPS * SEC):
        t = f / FPS * 2.0  # 2 beats/sec, 16 beats, loops
        s, c = surf(W, H)
        club_bg(c, W, H, t)
        for key, x, style, phase in cast:
            pose = dance_pose(t, phase=phase, style=style, energy=1.0)
            if 14.0 <= t < 15.0:  # record-scratch freeze beat
                pose = dance_pose(t, freeze=dance_pose(14.0, phase=phase, style=style))
            dancers[key].draw(c, x, H - 78, 0.52, pose)
        img = to_pil(s).convert('RGB')
        for key, x, *_ in cast:
            label(img, key.upper(), (x, H - 62), 30, color=(255, 220, 245), anchor='ma')
        label(img, 'VELVET  ROXIE  SABLE - dance loop v1', (W // 2, 16), 32,
              color=(255, 240, 255), anchor='ma')
        img.save(f'{ROOT}/frames/dance/f{f:04d}.png')
    print('dance frames', FPS * SEC)

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('sheets', 'all'):
        for k in DESIGNS: concept_sheet(k)
        group_lineup()
    if what in ('rigs', 'all'):
        for k in DESIGNS: layered_parts(k)
    if what in ('video', 'all'):
        dance_video()
