import subprocess,json,base64,time,os
REPO="mhvnsnt/cape-jones"
def gh(a,inp=None):
 for i in range(3):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(b): return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(b).decode(),"encoding":"base64"}))["sha"]
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
q=json.load(open(os.path.expanduser("~/workspace/cape-outfit-swap-dec21/approval/approval-queue.json")))
items=q["pending"]; assert len(items)==34, len(items)
lines="\n".join(f"- APPROVED: [{i['group']}] {i['name']} — `{i['filename']}` repo `{i['repo_path']}`"+(f" commit `{i['commit']}`" if i['commit'] else "")+f" (queue status was: {i['status']}; note: {i['why_pending']})" for i in items)
doc=f"""# Approval queue APPROVED Dec 22 2026 23:33 CST

Owner replying to approval-queue-proof.jpg: "I approve all of these".
All 34 top versions in Dec 21 approval queue APPROVED. Superseded/rejected
versions stay superseded/rejected. Approval does not erase named defects,
incompleteness, gate-fail/reference-only labels, or owed work recorded below;
those remain fix/complete obligations, approved top version is base.

{lines}
"""
verbatim="# Verbatim Dec 22 2026 23:33 CST\n\nOwner replying to approval queue proof: \"I approve all of these\"\nQueue: workspace/cape-outfit-swap-dec21/approval/APPROVAL-QUEUE-DEC21.md (34 top versions)\n"
tree=[{"path":"docs/APPROVAL-QUEUE-APPROVED-DEC22.md","mode":"100644","type":"blob","sha":blob(doc.encode())},
{"path":"docs/verbatim-log/cape-jones-approval-queue-approved-dec22-2333.md","mode":"100644","type":"blob","sha":blob(verbatim.encode())}]
names=", ".join(i['name'] for i in items)
appends=[("docs/APPROVAL-REGISTRY.md",f"\n- APPROVED Dec22 23:33 CST owner 'I approve all of these': all 34 Dec21 approval-queue top versions (list docs/APPROVAL-QUEUE-APPROVED-DEC22.md): {names}. Superseded stay superseded; named defects/incomplete/gate-fail notes remain obligations.\n"),
("AGENT_COMMS.md",f"\n- APPROVAL QUEUE APPROVED Dec22 23:33 CST: owner 'I approve all of these' all 34 top versions, list docs/APPROVAL-QUEUE-APPROVED-DEC22.md. Superseded stay superseded.\n"),
("WHERE-IS-EVERYTHING.md","\n- Dec22 approval queue all approved: `docs/APPROVAL-QUEUE-APPROVED-DEC22.md` (34 items).\n")]
for attempt in range(5):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 for p,text in appends:
  cur=fetch(p,head)
  if "APPROVAL QUEUE APPROVED Dec22" not in cur and "APPROVED Dec22 23:33" not in cur and "approval queue all approved" not in cur:
   t.append({"path":p,"mode":"100644","type":"blob","sha":blob((cur+text).encode())})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))["sha"]
 commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Approval queue approved Dec22: all 34 top versions owner approved","tree":nt,"parents":[head]}))["sha"]
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",commit);break
 time.sleep(3)
else: raise SystemExit("ref failed")
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"];print("origin/main",head)
for p in ["docs/APPROVAL-QUEUE-APPROVED-DEC22.md","docs/verbatim-log/cape-jones-approval-queue-approved-dec22-2333.md"]:
 d=gh([f"repos/{REPO}/contents/{p}?ref={head}"]);print("VERIFIED",p,d["size"])
for p,_ in appends: print("MARKER",p,("23:33" in fetch(p,head) or "all approved" in fetch(p,head)))
print(names)
