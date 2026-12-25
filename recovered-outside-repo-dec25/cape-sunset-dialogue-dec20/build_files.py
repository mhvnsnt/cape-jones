import json, hashlib, os
base="/home/hatch/workspace/cape-sunset-dialogue-dec20"
stage=f"{base}/stage"
t=json.load(open(f"{base}/transcript.json"))
def ts(s):
    h=int(s//3600); m=int(s%3600//60); sec=s%60
    return f"{h:02d}:{m:02d}:{sec:06.3f}".replace(".",",")
lines=[]; srt=[]
for i,seg in enumerate(t["segments"],1):
    lines.append(f"[{seg['start']:7.2f}-{seg['end']:7.2f}] {seg['text']}")
    srt.append(f"{i}\n{ts(seg['start'])} --> {ts(seg['end'])}\n{seg['text']}\n")
open(f"{stage}/transcript.txt","w").write(
"Sunset Punch Dialogue - ASR transcript (faster-whisper small, en)\n"
"Draft for context/attach planning. Verify by ear before subtitles; a few phrases are ASR-uncertain.\n\n"+"\n".join(lines)+"\n")
open(f"{stage}/transcript.srt","w").write("\n".join(srt))
json.dump(t, open(f"{stage}/transcript.json","w"), indent=2)
manifest={
 "label":"Sunset Punch Dialogue",
 "repo_path":"sunset-punch-improved-20261220/dialogue/Sunset-Punch-Dialogue.wav",
 "original_filename":"sunset_punch_Cape_Jones_dialogue_17_eb7u.wav",
 "received":"2026-12-20 13:04 CST from owner in chat",
 "sha256":"ca0f38567d3f88be87b460fb34dc01eb8d2cd2360527197f181ffcbc44a0540a",
 "bytes":18966528,
 "duration_seconds":107.52,
 "format":"WAV PCM s16le, 44100 Hz, stereo",
 "loudness_measured":{"integrated_lufs":-25.16,"true_peak_dbtp":-4.74,"lra_lu":8.6},
 "target_video":"sunset-punch-improved-20261220/sunset-punch-improved-rigs-20261220.mp4 (90s, 30 shots, dialogue blank by design)",
 "attach_notes":[
   "Owner directive 2026-12-20 13:04 CST: label Sunset Punch Dialogue, land in repo main so the agent with the Sunset Punch directives/file can grab it and attach it to the video at the start.",
   "Dialogue is 107.52s vs 90s improved cut: attaching agent aligns/trims per its directives; do not assume a start offset, first speech ASR at 1.84s, last speech ends 104.61s, tail silence to 107.52s.",
   "Exact owner file, unmodified. Normalize in the mix (measured -25.16 LUFS, target about -14 LUFS delivery), keep this master untouched.",
   "Voice context: single-voice Cape Jones monologue recapping his day (town/dancing/nightclub, flew to sunset, rooftop flex/Tai Chi/meditation levitating, moves, wrist rocket malfunction at end). No other speaker apparent in ASR. Write no response lines to anything not said here (voice context law).",
   "Transcript is ASR draft (faster-whisper small); verify uncertain phrases by ear before subtitles."
 ],
 "transcript_files":["transcript.txt","transcript.srt","transcript.json"],
 "status":"LANDED for attach; attach/mix pending the Sunset Punch agent"
}
json.dump(manifest, open(f"{stage}/manifest.json","w"), indent=2)
open(f"{stage}/README.md","w").write("""# Sunset Punch Dialogue

Owner-supplied dialogue for Sunset Punch, received 2026-12-20 13:04 CST.
Label exactly: **Sunset Punch Dialogue**.

- `Sunset-Punch-Dialogue.wav` — exact owner file, unmodified
  (original name `sunset_punch_Cape_Jones_dialogue_17_eb7u.wav`,
  18,966,528 bytes, 107.52s, WAV PCM 44.1kHz stereo,
  SHA-256 `ca0f38567d3f88be87b460fb34dc01eb8d2cd2360527197f181ffcbc44a0540a`).
- `manifest.json` — hashes, loudness, attach notes.
- `transcript.txt` / `.srt` / `.json` — ASR draft (faster-whisper
  small) with segment times; verify by ear before subtitles.

## For the attaching agent (ping)
Grab this file from main and attach it to
`sunset-punch-improved-20261220/sunset-punch-improved-rigs-20261220.mp4`
(90s, dialogue blank by design) per your Sunset Punch directives,
starting at the video start unless your directives say otherwise.
Dialogue runs 107.52s, longer than the 90s cut: align/trim per
directives, first speech about 1.84s, last speech ends 104.61s.
Measured -25.16 LUFS / -4.74 dBTP: normalize in the mix to about
-14 LUFS delivery, master stays untouched.

Context: single-voice Cape Jones monologue recapping his day —
walking/dancing through town, nightclub, flew into the sky at the
yellow-orange sunset, rooftop flex, Tai Chi/yoga, meditating while
levitating, showing his moves, ends on his wrist rocket
malfunctioning. No other speaker apparent. Per voice context law,
no response lines to anything not actually said.
""")
print("built", os.listdir(stage))
