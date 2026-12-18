"""Purple Lot deliverables: the standalone cut and the TRIPPEDD episode drop-in.

  python3 make_deliverables.py <frames_dir> <track.wav> <out_dir> [--voice his_read.wav]

frames_dir holds the 480 rendered frames (f0001.png ...) from
render_clean_rig_cut.py; track.wav comes from make_track.py.

Writes
  purple-lot-standalone.mp4   1280x720, 24 fps, the cut + its track (-14 LUFS)
  purple-lot-trippedd.mp4     1920x1080, 24 fps: 12 black frames, 48-frame
                              segment card (CAPE JONES / PURPLE LOT, the
                              repo's title-card style), the cut, 12 black frames
  purple-lot-trippedd.edl     CMX3600-style markers for the episode editor
  segment-card.png            the card still
The TRIPPEDD episode spec isn't in this repo, so head/tail lengths, 24 fps and
the card follow the show's sketch-show rule (cards between segments) and the
Ep1 title-card style; the editor can trim the head/tail.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, NF = 24, 480
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HEAD = TAIL = 12
CARD = 48


def card(w=1920, h=1080):
    im = Image.new("RGB", (w, h), (10, 3, 26))
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((w * 0.25, h * 0.2, w * 0.75, h * 0.8), fill=150)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    im = Image.composite(Image.new("RGB", (w, h), (92, 34, 168)), im, glow)
    d = ImageDraw.Draw(im)
    for text, size, y, fill in (("CAPE JONES", 150, 0.40, (236, 226, 250)),
                                ("PURPLE LOT", 84, 0.615, (209, 173, 236))):
        f = ImageFont.truetype(SANS, size)
        b = d.textbbox((0, 0), text, font=f)
        d.text(((w - (b[2] - b[0])) / 2, h * y - (b[3] - b[1]) / 2), text, font=f, fill=fill)
    d.line((w * 0.36, h * 0.525, w * 0.64, h * 0.525), fill=(209, 173, 236), width=4)
    return im


def tc(fr):
    return "%02d:%02d:%02d:%02d" % (fr // (3600 * FPS), fr // (60 * FPS) % 60, fr // FPS % 60, fr % FPS)


def run(cmd):
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    frames, wav, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    pat = os.path.join(frames, "f%04d.png")
    x264 = ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p"]
    aac = ["-c:a", "aac", "-b:a", "256k"]
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", pat, "-i", wav,
         *x264, *aac, "-shortest", "-movflags", "+faststart",
         os.path.join(out, "purple-lot-standalone.mp4")])
    cp = os.path.join(out, "segment-card.png")
    card().save(cp)
    total = HEAD + CARD + NF + TAIL
    fc = ("color=c=black:s=1920x1080:r=24:d=%f[h];"
          "[0:v]loop=loop=%d:size=1:start=0,setpts=N/24/TB,fade=in:0:6,fade=out:%d:6[c];"
          "[1:v]scale=1920:1080:flags=lanczos,setsar=1[m];"
          "color=c=black:s=1920x1080:r=24:d=%f[t];"
          "[h][c][m][t]concat=n=4:v=1:a=0,format=yuv420p[v];"
          "[2:a]adelay=%d:all=1,apad=whole_len=%d[a]"
          % (HEAD / FPS, CARD - 1, CARD - 6, TAIL / FPS,
             round((HEAD + CARD) * 1000 / FPS), round(total * 48000 / FPS)))
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", "%f" % (1 / FPS), "-i", cp,
         "-framerate", str(FPS), "-i", pat, "-i", wav, "-filter_complex", fc,
         "-map", "[v]", "-map", "[a]", *x264, *aac, "-ar", "48000", "-frames:v", str(total),
         "-movflags", "+faststart", os.path.join(out, "purple-lot-trippedd.mp4")])
    edl = ["TITLE: CAPE JONES - PURPLE LOT (TRIPPEDD segment)", "FCM: NON-DROP FRAME", ""]
    marks = [("BLACK HEAD", 0, HEAD), ("SEGMENT CARD", HEAD, HEAD + CARD),
             ("PURPLE LOT CUT", HEAD + CARD, HEAD + CARD + NF), ("BLACK TAIL", HEAD + CARD + NF, total)]
    for i, (name, a, b) in enumerate(marks, 1):
        edl.append("%03d  AX       V     C        %s %s %s %s" % (i, tc(a), tc(b), tc(a), tc(b)))
        edl.append("* FROM CLIP NAME: %s" % name)
    edl.append("* REMOTE CLICK at %s; RELIGHT at %s; LINE SLOT (his recorded read only) at %s"
               % (tc(HEAD + CARD + 195), tc(HEAD + CARD + 205), tc(HEAD + CARD + 379)))
    open(os.path.join(out, "purple-lot-trippedd.edl"), "w").write("\n".join(edl) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
