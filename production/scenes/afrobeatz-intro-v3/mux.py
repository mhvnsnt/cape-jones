import json, subprocess, os
LANE=os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-v3-dec20')
tl=json.load(open(f'{LANE}/timeline.json'))
# AfroBeatz voice: owner vocal, deep official candidate mix (not AI voice)
song='/home/hatch/workspace/cape-afrobeatz-dec19/audio/took-all-my-hoes-mix-v4-deep-official-candidate.mp3'
ts,te=tl['t_song']; sl=te-ts
cmd=['ffmpeg','-y','-v','error','-framerate','12','-i',f'{LANE}/frames/f%04d.png',
 '-i',f'{LANE}/voice/line1_brotherman.wav','-i',f'{LANE}/voice/line2_brotherman.wav',
 '-ss','1.0','-t',str(sl+0.4),'-i',song,'-i',f'{LANE}/voice/line3_brotherman.wav',
 '-filter_complex',
 f"[1:a]adelay={int(tl['t_line1']*1000)}:all=1[a1];"
 f"[2:a]adelay={int(tl['t_line2']*1000)}:all=1[a2];"
 f"[3:a]afade=t=in:st=0:d=0.15,afade=t=out:st={sl-0.35}:d=0.35,volume=0.9,adelay={int(ts*1000)}:all=1[a3];"
 f"[4:a]adelay={int(tl['t_line3']*1000)}:all=1[a4];"
 "[a1][a2][a3][a4]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.95[a]",
 '-map','0:v','-map','[a]','-r','24','-c:v','libx264','-pix_fmt','yuv420p','-crf','16',
 '-c:a','aac','-b:a','192k','-t',str(tl['t_end']),
 f'{LANE}/brotherman-introduces-afrobeatz-v3.mp4']
r=subprocess.run(cmd,capture_output=True,text=True)
print(r.returncode,r.stderr[-500:])
