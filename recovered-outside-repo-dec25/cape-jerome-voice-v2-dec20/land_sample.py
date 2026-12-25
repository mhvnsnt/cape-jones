import subprocess,json,base64,os,time
REPO="mhvnsnt/cape-jones"; BASE="production/characters/jerome/voice"
LANE=os.path.expanduser("~/workspace/cape-jerome-voice-v2-dec20/stage/"+BASE)
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",a[:2],r.stderr[:160],flush=True); time.sleep(6)
 raise SystemExit(r.stderr[:1200])
def blob(data): return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","voices.json","chain.sh","render_jerome.py","reassemble_weights.py","jerome-ref-owner.wav","jerome-voice-v2-sample.mp3","jerome-voice-v2-sample-scene.mp4"]
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f"{LANE}/{f}","rb").read())} for f in files]
# AGENT_COMMS append
try:
 d=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref={head}"]); dc=base64.b64decode(d["content"]).decode()
 marker="Jerome voice v2 Chatterbox"
 if marker not in dc:
  dc+=("\n\n## Jerome voice v2 Chatterbox (Dec 20 2026 15:14 CST owner correction)\n"
   "v1 Kokoro am_liam pitch-2 REJECTED robot/no prosody, SUPERSEDED do not use. "
   "v2 = Wizard Gang Chatterbox weights (Echo/Cipher/Static pipe), owner-voice ref, exaggeration 0.70, "
   "chain -1 semitone, sample+scene in production/characters/jerome/voice/, NOT APPROVED pending ear verdict. "
   "Weights chunking into weights-chunks/ 32MiB pieces + manifest, reassemble_weights.py, no re-download. "
   "wizard-gang-voice-pipe character=jerome wired, PR #11 merged.\n")
  tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":blob(dc.encode())})
except SystemExit as e: print("comms skip",e)
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome voice v2: Wizard Gang Chatterbox weights, owner-voice ref, sample+scene, v1 Kokoro robot rejected/superseded, NOT APPROVED pending ear","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("LANDED",nc["sha"],"MATCH",chk==nc["sha"])
