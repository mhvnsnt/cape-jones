import json, subprocess
import numpy as np
from faster_whisper import WhisperModel
raw=subprocess.check_output(["ffmpeg","-v","error","-i","/home/hatch/workspace/user/files/sunset_punch_Cape_Jones_dialogue_17_eb7u.wav","-ac","1","-ar","16000","-f","f32le","-"])
audio=np.frombuffer(raw,dtype=np.float32).copy()
m=WhisperModel("small", device="cpu", compute_type="int8", download_root="/home/hatch/workspace/cape-sunset-dialogue-dec20/models")
segs,info=m.transcribe(audio, language="en", word_timestamps=False, beam_size=1, vad_filter=True)
out=[]
for s in segs:
    out.append({"start":round(s.start,3),"end":round(s.end,3),"text":s.text.strip(),"words":[{"start":round(w.start,3),"end":round(w.end,3),"word":w.word} for w in (s.words or [])]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}", flush=True)
json.dump({"language":info.language,"language_probability":info.language_probability,"duration":info.duration,"segments":out}, open("/home/hatch/workspace/cape-sunset-dialogue-dec20/transcript.json","w"), indent=2)
print("DONE", len(out))
