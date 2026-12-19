import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
from dancers import Dancer, dance_pose
W,H,FPS,SEC=1280,720,24,8
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','proof','dancers-dance-frames'); os.makedirs(out,exist_ok=True)
dancers=[Dancer(k) for k in ('velvet','roxie','sable')]
for f in range(FPS*SEC):
    t=f/FPS
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
    # purple lot night: sky gradient, lot, horizon glow
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.10,0.06,0.22); g.add_color_stop_rgb(0.62,0.23,0.13,0.38); g.add_color_stop_rgb(0.63,0.16,0.10,0.28); g.add_color_stop_rgb(1,0.08,0.05,0.16)
    c.set_source(g); c.paint()
    c.set_source_rgba(0.65,0.4,1.0,0.25); c.rectangle(0,H*0.62,W,3); c.fill()
    for i in range(9):  # parking lines
        x=80+i*140; c.set_source_rgba(1,1,1,0.10); c.set_line_width(5)
        c.move_to(x,H); c.line_to(x+60,H*0.64); c.stroke()
    beat=t*2.0  # 120bpm
    freeze=None
    if 6.0<=t<6.5: freeze=dance_pose(12.0,0,0)  # record-scratch freeze
    for i,d in enumerate(dancers):
        x=320+i*320; scale=0.52
        p=freeze if freeze else dance_pose(beat, phase=i*0.33, style=i)
        # contact shadow
        c.set_source_rgba(0,0,0,0.35); c.save(); c.translate(x,648); c.scale(1,0.18); c.arc(0,0,95,0,2*math.pi); c.fill(); c.restore()
        d.draw(c,x,648,scale,p)
        c.set_source_rgb(1,1,1); c.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
        label=d.d['label'].upper(); ext=c.text_extents(label); c.move_to(x-ext.width/2,695); c.show_text(label)
    if freeze:
        c.set_source_rgb(1,0.85,0.3); c.set_font_size(34); s='FREEZE'; e=c.text_extents(s); c.move_to(W/2-e.width/2,64); c.show_text(s)
    surf.write_to_png(os.path.join(out,f'f{f:04d}.png'))
print('frames',FPS*SEC)
