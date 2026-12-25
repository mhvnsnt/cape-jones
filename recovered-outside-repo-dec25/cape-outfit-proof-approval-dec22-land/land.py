import subprocess,json,base64,time
REPO="mhvnsnt/cape-jones"; MARK="outfit-swap-proof-approved-dec22-2333"
def gh(args,inp=None):
 for i in range(3):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",i,r.stderr[:300],flush=True);time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(b): return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(b).decode(),"encoding":"base64"}))["sha"]
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
verbatim="""# Verbatim Dec 22 2026 23:33 CST outfit swap proof approval

Owner replying to presentation image "Outfit swap proof"
(workspace/cape-outfit-swap-dec21/outfits/proof/outfit-swap-proof.jpg,
483573 bytes, sha256 733d5890d709346d984a21b1fd7ba8cec8d44817177be062da202ae1e54d22e9):

"Okay I approve this"

Scope: the outfit-swap proof image only. This does NOT approve the whole
Dec 21 outfit-swap/inventory/approval/diagonal pack (main ca487b9014b6),
which remains NOT APPROVED pending owner verdict except items separately
approved (Jerome 40-cell chart Dec 21; Roxie/Velvet/Sable clean rows Dec 22).
Named defects in the pack (e.g. 18 Tip Jar torso border fails of 465 pieces)
are unchanged by this approval.
<!-- %s -->
"""%MARK
tree=[{"path":"docs/verbatim-log/cape-jones-outfit-swap-proof-approval-dec22-2333.md","mode":"100644","type":"blob","sha":blob(verbatim.encode())}]
appends=[
 ("docs/APPROVAL-REGISTRY.md","\n- APPROVED Dec 22 23:33 CST: outfit-swap proof image only (outfit-swap-proof.jpg, sha256 733d5890...22e9) \"Okay I approve this\". Scope proof only; Dec 21 outfit-swap pack ca487b9014b6 remains NOT APPROVED except separately approved items. <!-- "+MARK+" -->\n"),
 ("AGENT_COMMS.md","\n- APPROVAL Dec22 23:33 CST: outfit-swap proof image APPROVED (\"Okay I approve this\"), proof only, pack ca487b9014b6 still NOT APPROVED otherwise. <!-- "+MARK+" -->\n"),
 ("WHERE-IS-EVERYTHING.md","\n- Outfit-swap proof APPROVED Dec22 23:33 CST (proof image only): verbatim `docs/verbatim-log/cape-jones-outfit-swap-proof-approval-dec22-2333.md`; pack ca487b9014b6 otherwise NOT APPROVED. <!-- "+MARK+" -->\n"),
]
for attempt in range(5):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 for path,text in appends:
  cur=fetch(path,head)
  if MARK not in cur: t.append({"path":path,"mode":"100644","type":"blob","sha":blob((cur+text).encode())})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))["sha"]
 commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Approval Dec22 23:33: outfit-swap proof image approved, proof only","tree":nt,"parents":[head]}))["sha"]
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",commit);break
 print("ref retry",r.stderr[:300]);time.sleep(3)
else: raise SystemExit("ref failed")
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"];print("origin/main",head)
for p in ["docs/verbatim-log/cape-jones-outfit-swap-proof-approval-dec22-2333.md"]+[a for a,_ in appends]:
 print("MARKER",p,MARK in fetch(p,head))
