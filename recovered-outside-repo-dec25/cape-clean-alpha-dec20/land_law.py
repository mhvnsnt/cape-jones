import subprocess,json,base64,os,time
REPO="mhvnsnt/cape-jones"
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",r.stderr[:200],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1000])
def blob(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
law=open("NO-SHORTCUTS-CLEAN-ALPHA-LAW.md").read()
for attempt in range(10):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 entries=[{"path":"tools/rig/clean_alpha_gate.py","mode":"100644","type":"blob","sha":blob(open("tools/clean_alpha_gate.py","rb").read())},
          {"path":"tools/rig/extract_clean_alpha.py","mode":"100644","type":"blob","sha":blob(open("tools/extract_clean_alpha.py","rb").read())}]
 for path,marker,text in [
  ("docs/NO-SHORTCUTS-LAW.md","CLEAN ALPHA LAW (owner Dec 20 2026 23:12","\n\n"+law),
  ("AGENTS.md","NO SHORTCUTS / CLEAN ALPHA LAW (owner Dec20 23:12",
   "\n- NO SHORTCUTS / CLEAN ALPHA LAW (owner Dec20 23:12 CST, emphatic): shortcuts against the law unless owner says \"shortcut\" verbatim for that specific shortcut. Clean shaped alphas only, industry Foster's/Gumball/Smiling Friends/Giga method; banned segmentation/Voronoi/triangle partition, bands/band slices, square crops, procedural/painted/pill art, own-pixel caps, pupil fill, duplicate whole-figure layers. Gate tools/rig/clean_alpha_gate.py + no_shortcuts_gate.py PASS before showing/landing. Cape white eyes default, pupils expression only. Clean-alpha FLA rebuild all characters in progress Dec20 night, triangle pieces superseded.\n"),
  ("AGENT_COMMS.md","NO SHORTCUTS / CLEAN ALPHA LAW Dec20 23:12",
   "\n- NO SHORTCUTS / CLEAN ALPHA LAW Dec20 23:12 CST: shortcuts banned unless owner says \"shortcut\" verbatim; clean alphas only, gate tools/rig/clean_alpha_gate.py PASS before showing/landing; triangle segmentation pieces superseded, clean-alpha rebuild all characters running.\n"),
  ("WHERE-IS-EVERYTHING.md","clean-alpha gate",
   "\n- No-shortcuts/clean-alpha law + gate: `docs/NO-SHORTCUTS-LAW.md`, `tools/rig/clean_alpha_gate.py`, extractor `tools/rig/extract_clean_alpha.py`.\n")]:
  cur=fetch(path,head)
  if marker not in cur:
   entries.append({"path":path,"mode":"100644","type":"blob","sha":blob(cur+text)})
 vp="docs/verbatim-log/cape-jones-clean-alpha-no-shortcuts-dec20-2312.md"
 if not fetch(vp,head):
  entries.append({"path":vp,"mode":"100644","type":"blob","sha":blob(open("VERBATIM.md").read())})
 hook=fetch(".githooks/pre-commit",head)
 if hook and "clean_alpha_gate" not in hook:
  entries.append({"path":".githooks/pre-commit","mode":"100755","type":"blob","sha":blob(hook.rstrip()+"\n# clean-alpha gate (owner Dec20 23:12 CST)\nif [ -f tools/rig/clean_alpha_gate.py ]; then python3 tools/rig/clean_alpha_gate.py tools/rig || exit 1; fi\n")})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":entries}))
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"NO SHORTCUTS / CLEAN ALPHA LAW everywhere + clean-alpha gate/extractor (owner Dec20 23:12 CST)","tree":nt["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:
  print("LANDED",nc["sha"]);break
 print("race",r.stderr[:160]);time.sleep(6)
else:raise SystemExit("land law failed")
for p in ("docs/NO-SHORTCUTS-LAW.md","tools/rig/clean_alpha_gate.py"):
 chk=gh([f"repos/{REPO}/contents/{p}?ref=main"]);print("readback",p,chk["sha"],chk["size"])
