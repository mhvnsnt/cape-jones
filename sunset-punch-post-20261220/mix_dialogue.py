#!/usr/bin/env python3
"""Pull Mars labelled dialogue from repo, dreamy narrator chain, 90+17 loop sync.
Usage: mix_dialogue.py <dialogue_file> <post_video_90s> <bed_wav_90s> <out_mp4>
"""
import subprocess,sys,os
dlg,video,bed,out=sys.argv[1:5]
tmp="/var/tmp/sunset-post"
# extended picture: 90s + first 17s looped, 12f crossfade at seam
subprocess.check_call(["ffmpeg","-y","-v","error","-i",video,"-i",video,
 "-filter_complex","[1:v]trim=0:17,setpts=PTS-STARTPTS[loop];[0:v][loop]xfade=transition=fade:duration=0.5:offset=89.5[v]",
 "-map","[v]","-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p",f"{tmp}/picture-107.mp4"])
# vocal chain
subprocess.check_call(["ffmpeg","-y","-v","error","-i",dlg,"-af",
 "highpass=f=75,equalizer=f=180:width_type=o:width=1:g=2,equalizer=f=3200:width_type=o:width=1:g=2.5,"
 "equalizer=f=6500:width_type=o:width=1:g=-2,highshelf=f=10000:g=3,"
 "acompressor=threshold=-18dB:ratio=3:attack=8:release=180:makeup=2,"
 "chorus=0.6:0.85:18|27:0.35|0.25:0.25|0.35:2|1.6,"
 "aecho=0.85:0.55:375:0.14,apad=pad_dur=2,"
 f"afir=dry=10:wet=3",  # placeholder replaced below if no IR
 "-ac","2","-ar","48000",f"{tmp}/voice-chain.wav"],check=False)
# if afir failed (no IR), redo without it + generated reverb via aecho taps
if not os.path.exists(f"{tmp}/voice-chain.wav") or os.path.getsize(f"{tmp}/voice-chain.wav")<10000:
    subprocess.check_call(["ffmpeg","-y","-v","error","-i",dlg,"-af",
     "highpass=f=75,equalizer=f=180:width_type=o:width=1:g=2,equalizer=f=3200:width_type=o:width=1:g=2.5,"
     "equalizer=f=6500:width_type=o:width=1:g=-2,highshelf=f=10000:g=3,"
     "acompressor=threshold=-18dB:ratio=3:attack=8:release=180:makeup=2,"
     "chorus=0.6:0.85:18|27:0.35|0.25:0.25|0.35:2|1.6,"
     "aecho=0.85:0.6:375|743:0.16|0.08",
     "-ac","2","-ar","48000",f"{tmp}/voice-chain.wav"])
# bed extended loop first 17 crossfade, duck under voice, master
subprocess.check_call(["ffmpeg","-y","-v","error","-i",f"{tmp}/picture-107.mp4",
 "-i",f"{tmp}/voice-chain.wav","-i",bed,"-filter_complex",
 "[2:a]asplit[a1][a2];[a2]atrim=0:17,asetpts=PTS-STARTPTS[aloop];"
 "[a1][aloop]acrossfade=d=0.5:c1=tri:c2=tri[bed107];"
 "[bed107][1:a]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[ducked];"
 "[ducked][1:a]amix=inputs=2:weights=0.75 1.15:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
 "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-ar","48000",
 "-t","107","-movflags","+faststart",out])
print("OUT",out,os.path.getsize(out))
