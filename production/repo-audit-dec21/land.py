import subprocess,json,base64,os
os.chdir(os.path.expanduser("~/workspace/cape-repo-audit-dec21"))
REPO="mhvnsnt/cape-jones"
def gh(a,inp=None):
 r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
 if r.returncode: raise SystemExit(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
tree=[{"path":"docs/REPO-AUDIT-DEC21-1359.md","mode":"100644","type":"blob","sha":blob(open("REPO-AUDIT-DEC21-1359.md","rb").read())},
{"path":"docs/verbatim-log/cape-jones-repo-audit-dec21-1359.md","mode":"100644","type":"blob","sha":blob(open("verbatim.md","rb").read())},
{"path":"production/repo-audit-dec21/land.py","mode":"100644","type":"blob","sha":blob(open("land.py","rb").read())}]
for attempt in range(6):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","REPO-AUDIT-DEC21-1359","\n- REPO-AUDIT-DEC21-1359: owner Dec21 13:59 nothing held hostage. Clean-alpha Velvet/Sable/AfroBeatz/Jerome landed this audit; Pantera-2D + docs resume after API reset: `cd ~/workspace/cape-clean-alpha-dec20 && python3 land.py pantera-2d docs`. Clean-FLA-Giga 5520 files local NOT landed, resume `python3 ~/workspace/cape-clean-fla-giga-dec20/land.py` after reset, do not sweep. Source-rig-room lane lands its own pack. Audit docs/REPO-AUDIT-DEC21-1359.md\n"),
  ("WHERE-IS-EVERYTHING.md","REPO-AUDIT-DEC21-1359","\n- Repo audit Dec21 13:59 nothing hostage: `docs/REPO-AUDIT-DEC21-1359.md` (clean-alpha landing state, clean-fla-giga resume command, verbatim docs/verbatim-log/cape-jones-repo-audit-dec21-1359.md)\n"),
  ("AGENT-PING.md","REPO-AUDIT-DEC21-1359","\n- REPO-AUDIT-DEC21-1359: see docs/REPO-AUDIT-DEC21-1359.md; resume clean-alpha pantera-2d+docs and clean-fla-giga land.py after API reset; nothing swept unverified.\n")]:
  c=fetch(path,head)
  if marker not in c:t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Repo audit Dec21 13:59 nothing held hostage: clean-alpha landing state, clean-fla-giga resume, verbatim Dec21 orders","tree":nt["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:print("LANDED",nc["sha"]);break
 print("race",r.stderr[:150])
else:raise SystemExit("land failed")
chk=gh(["repos/"+REPO+"/contents/docs/REPO-AUDIT-DEC21-1359.md?ref=main"]);print("readback",chk["sha"],chk["size"])
