import os,subprocess
from PIL import Image
ROOT=os.getcwd()
order={"brotherman":["01-front","02-3q-front-right","03-side-right","04-3q-back-right","05-back","06-3q-back-left","07-side-left","08-3q-front-left"],
"cape-jones":["cape-jones-front","cape-jones-3q-front-right","cape-jones-side-right","cape-jones-3q-back-right","cape-jones-back","cape-jones-3q-back-left","cape-jones-side-left","cape-jones-3q-front-left"]}
for c,names in order.items():
    os.makedirs(f"proof/frames-{c}",exist_ok=True)
    for i,n in enumerate(names):
        im=Image.open(f"corrected/{c}/{n}.png").convert("RGBA")
        bg=Image.new("RGBA",im.size,(32,28,48,255)); bg.alpha_composite(im)
        bg.convert("RGB").resize((500,750)).save(f"proof/frames-{c}/{i:02d}.png")
    subprocess.run(["ffmpeg","-y","-framerate","2","-i",f"proof/frames-{c}/%02d.png",
      "-c:v","libx264","-pix_fmt","yuv420p","-r","24",f"proof/{c}-measured-turntable.mp4"],
      capture_output=True)
print("ok")
