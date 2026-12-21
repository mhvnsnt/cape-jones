#!/usr/bin/env python3
"""Immortal Qombat Ep1 announcer coordination pack (Dec 21 2026).
Inventories owner announcer raw bank, categorizes by event from filename,
writes cue map for Pantera fight segment, builds wiring proof (PRE-MIX raw
lines only; Western Heart chat mixed bank swaps in at same cue times)."""
import hashlib, json, os, re, subprocess

SRC = os.path.expanduser("~/workspace/user/files")
OUT = os.path.expanduser("~/workspace/cape-ep1-announcer-dec21")
ASSEMBLY = os.path.expanduser("~/workspace/cape-ep1-assembly-dec20/build/ep01-approved-mix-assembly-69s.mp4")

def event_of(name):
    n = name.lower()
    if n.startswith("round_") or n.startswith("round_three"): return "round-call"
    if n.startswith("fight_3"): return "fight-call"
    if n.startswith("k.o"): return "ko"
    if n.startswith("perfect"): return "perfect"
    if n.startswith("sudden_death"): return "sudden-death"
    if "you_win" in n or n.startswith("winner"): return "win"
    if "you_lose" in n: return "lose"
    if "have_what_it_takes" in n or "you_think_you_have" in n: return "pre-fight"
    if "near_death" in n or "it_s_over" in n: return "near-death"
    if "secret_maneuver" in n: return "secret-maneuver"
    if "missed_counter" in n: return "missed-counter"
    if "killshot" in n or "annihilated" in n or "killer" in n: return "kill-ko"
    if "laugh" in n or "growl" in n: return "laugh-growl"
    if "hard_hit" in n or "hardhit" in n or "critical" in n or "clean_hit" in n or "clean_critical" in n: return "hard-hit-reaction"
    if any(k in n for k in ["kill_them","end_them","end_this","get_them","destroy_them","bury_them","conclude_this","grave","6_ft_under","fight_of_the"]): return "finisher-call"
    return "announcer-reaction"

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip()),3)

files = sorted(f for f in os.listdir(SRC) if f.endswith(".wav") and
               re.search(r"announcer|round_|k\.o|fight_|perfect_|sudden|you_win|you_lose|winner|killshot|have_what|it_s_over|secret_maneuver|pay_the|this_may_be|random_saying|end_them|end_this|get_them|take_him|6_ft|amazing|wonderful|destroy|conclude|bury|violent|annihilated|aggressive", f))
bank = []
for f in files:
    p = os.path.join(SRC,f)
    bank.append({"file":f,"event":event_of(f),"bytes":os.path.getsize(p),
                 "duration_s":dur(p),
                 "sha256":hashlib.sha256(open(p,"rb").read()).hexdigest()})
from collections import Counter
counts = dict(sorted(Counter(b["event"] for b in bank).items()))

# Cue map on approved-mix assembly 69s: fight-v2 segment 46-61, arena pose 61-69.
cues = [
 {"t":46.0,"event":"pre-fight","file":"have_what_it_takes_before_fight_2_35_tfzc.wav","beat":"arena arrival, before round call"},
 {"t":48.5,"event":"round-call","file":"round_1_2_l9pw.wav","beat":"round 1 call"},
 {"t":50.0,"event":"fight-call","file":"fight_3_z390.wav","beat":"fight opens"},
 {"t":53.0,"event":"hard-hit-reaction","file":"phenomenal_random_announcer_saying_on_clean_hit_42_xmgg.wav","beat":"first clean hit"},
 {"t":56.0,"event":"hard-hit-reaction","file":"devastating_random_announcer_on_hard_hit_44_mgmc.wav","beat":"heavy exchange"},
 {"t":59.0,"event":"near-death","file":"it_s_over_random_announcer_saying_near_death_41_za1t.wav","beat":"near finish"},
 {"t":61.5,"event":"ko","file":"k.o._8_7tg6.wav","beat":"KO on arena pose cut"},
 {"t":63.5,"event":"win","file":"winner_announcer_saying_random_win_37_0q7i.wav","beat":"winner call"},
]
for c in cues:
    assert os.path.exists(os.path.join(SRC,c["file"])), c

manifest = {
 "pack":"ep01-immortal-qombat announcer western-heart coordination",
 "date":"2026-12-21",
 "owner_words":"Dec 21 00:14 CST: Pantera fight announcer lines sent to Western Heart chat, wire into episode once mixed by Western Heart chat, use in Immortal Kombat since it is the Cape Jones version of Western Heart.",
 "status":"COORDINATION WIRED, PRE-MIX PROOF ONLY. Final announcer audio = Western Heart chat mixed bank swapped at same cue times/files. NOT APPROVED pending owner verdict.",
 "raw_bank_count":len(bank),"event_counts":counts,"bank":bank,
 "episode_assembly":"production/ep01-immortal-qombat/approved-mix-assembly-dec20 (69s; fight-v2 46-61, arena pose 61-69)",
 "cue_map":cues,
 "swap_rule":"Mixed bank keeps owner filenames/event names; attach script replaces raw path with mixed path per cue, timing unchanged. Owner vocal track starts at title card and is untouched; announcer cues sit only in fight segment 46-69.",
}
json.dump(manifest, open(os.path.join(OUT,"announcer-manifest.json"),"w"), indent=1)

# Wiring proof: assembly video + existing audio ducked under announcer cues (raw, pre-mix).
inputs=[]; filt=[]
for i,c in enumerate(cues):
    inputs += ["-i", os.path.join(SRC,c["file"])]
    ms=int(c["t"]*1000)
    filt.append(f"[{i+1}:a]adelay={ms}|{ms},volume=1.4[a{i}]")
mix = "[0:a]volume=0.55[base];" + ";".join(filt) + ";[base]" + "".join(f"[a{i}]" for i in range(len(cues))) + f"amix=inputs={len(cues)+1}:normalize=0,alimiter=limit=0.95[out]"
proof = os.path.join(OUT,"proof","ep01-announcer-cue-wiring-proof-PREMIX.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-i",ASSEMBLY]+inputs+
  ["-filter_complex",mix,"-map","0:v","-map","[out]","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",proof],check=True)
print("bank",len(bank),counts)
print("proof",proof,os.path.getsize(proof),dur(proof))
