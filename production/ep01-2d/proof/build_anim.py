import subprocess, pathlib, os
base=pathlib.Path.home()/"workspace/cape-jones-ep1-genready"
seg=base/"segs"; seg.mkdir(exist_ok=True)
def img(p): return str(base/p)
segments=[
 ("A_wide_breath",[("boards/cj-pl-01.png",.75),("inbetweens/ib-01a-breath-in.png",.75),("inbetweens/ib-01b-breath-out.png",.75),("boards/cj-pl-01.png",.75)]),
 ("B_hand_drift",[("inbetweens/ib-02a-hand-drift.png",1.0),("boards/cj-pl-02.png",1.0)]),
 ("C_cape_raise",[("inbetweens/ib-03a-raise-mid.png",.7),("inbetweens/ib-03b-raise-high.png",.7),("boards/cj-pl-03.png",.6)]),
 ("D_click",[("boards/cj-pl-04.png",1.2),("inbetweens/ib-04b-click.png",.8)]),
 ("E_shift",[("frames/CJEP01-S03_start.png",.6),("boards/cj-pl-05.png",1.4),("boards/cj-pl-05.png",2.0)]),
 ("F_lower",[("inbetweens/ib-06a-lower-mid.png",.8),("inbetweens/ib-06b-arm-down-turn.png",.7)]),
 ("G_button",[("boards/cj-pl-06.png",1.0),("inbetweens/ib-07a-nod-mid.png",.8),("inbetweens/ib-07b-pupil-half.png",.8),("boards/cj-pl-07.png",1.4)]),
]
outs=[]
for name,keys in segments:
 lst=seg/f"{name}.txt"
 with open(lst,'w') as f:
  for p,d in keys: f.write(f"file '{img(p)}'\nduration {d}\n")
  f.write(f"file '{img(keys[-1][0])}'\n")
 out=seg/f"{name}.mp4"; outs.append(out)
 # key stream at 8fps then motion-compensated interpolation to 24 (drawings on twos feel via fps=12 after)
 cmd=["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),
  "-vf","scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=8,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
  "-c:v","libx264","-pix_fmt","yuv420p","-r","24",str(out)]
 print(name,subprocess.run(cmd,capture_output=True,text=True).stderr[-300:])
# black tail
subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","color=black:s=1280x720:r=24:d=0.5","-c:v","libx264","-pix_fmt","yuv420p",str(seg/"H_black.mp4")],check=True)
outs.append(seg/"H_black.mp4")
lst=seg/"all.txt"; lst.write_text("".join(f"file '{o}'\n" for o in outs))
final=base/"cape-jones-ep01-purple-lot-animated-proof.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(final)],check=True)
print(final,final.stat().st_size)
