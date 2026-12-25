import subprocess,json,base64,os,time
REPO="mhvnsnt/cape-jones"; BASE="production/characters/jerome/voice"
LANE=os.path.expanduser("~/workspace/cape-jerome-voice-v3-dec20/stage/"+BASE)
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",a[:2],r.stderr[:160],flush=True); time.sleep(6)
 raise SystemExit(r.stderr[:1200])
def blob(data): return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","voices.json","chain.sh","render_jerome.py","jerome-ref-v3.wav","jerome-voice-v3-sample.mp3","jerome-voice-v3-sample-scene.mp4"]
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f"{LANE}/{f}","rb").read())} for f in files]
try:
 d=gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref={head}"]); dc=base64.b64decode(d["content"]).decode()
 if "Jerome voice v3 Houston melodic" not in dc:
  dc+=("\n\n## Jerome voice v3 Houston melodic (Dec 20 2026 16:38-16:39 CST owner correction)\n"
   "v2 sounded British/enunciated, SUPERSEDED. v3: ref = steady melodic rap segment owner vocal 14-26s "
   "(jerome-ref-v3.wav, also updated in wizard-gang-voice-pipe refs/), lines in Houston melodic cadence with ad-libs, "
   "original lines only, exaggeration 0.80 cfg 0.35 laid-back, chain tempo 0.96 autotune sheen slap throws reverb -14 LUFS. "
   "Sample+scene production/characters/jerome/voice/jerome-voice-v3-sample.mp3 / -scene.mp4, NOT APPROVED pending ear verdict. "
   "Weights-chunks unchanged in repo, no re-download. Original character voice, no artist clone claim.\n")
  tree.append({"path":"AGENT_COMMS.md","mode":"100644","type":"blob","sha":blob(dc.encode())})
except SystemExit as e: print("comms skip",e)
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome voice v3 Houston melodic: melodic rap ref segment, ad-lib cadence lines, exaggeration 0.80 cfg 0.35, autotune sheen chain, sample+scene, v2 British superseded, NOT APPROVED pending ear","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("LANDED",nc["sha"],"MATCH",chk==nc["sha"])
