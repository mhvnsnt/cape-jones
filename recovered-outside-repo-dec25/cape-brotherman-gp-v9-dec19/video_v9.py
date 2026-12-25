import rig9, os, subprocess
os.makedirs("frames",exist_ok=True)
seq=[("idle",{}),("flex",rig9.POSES["flex"]),("expr_shout",rig9.POSES["expr_shout"]),
("trap_stress",rig9.POSES["trap_stress"]),("face_swap",rig9.POSES["face_swap"]),
("expr_angry",rig9.POSES["expr_angry"]),("walk_right",rig9.POSES["walk_right"]),("idle",{})]
frames=[]
for i in range(len(seq)-1):
    a,b=seq[i][1],seq[i+1][1]
    for t in [0,.25,.5,.75]:
        p=rig9.lerp_pose(a,b,t)
        if i==4: p["blink"]=1.0 if t==.5 else 0; p["viseme"]="A" if t in(.25,.75) else "rest"
        frames.append(p)
frames.append(seq[-1][1])
for i,p in enumerate(frames):
    img,_=rig9.render(p); img=img.resize((640,800))
    img.convert("RGB").save(f"frames/f{i:03d}.png"); print(i,flush=True)
subprocess.run(["ffmpeg","-y","-framerate","6","-i","frames/f%03d.png","-c:v","libx264","-pix_fmt","yuv420p","-r","24","renders/brotherman-full-gp-rig-v9-proof.mp4"],check=True)
print("video done",len(frames))
