import subprocess,json,base64,os,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones"
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:200],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("head",head)
def get(path):
 reg=gh([f"repos/{REPO}/contents/{path}?ref=main"])
 return base64.b64decode(reg["content"]).decode()
adds=[
("docs/APPROVAL-REGISTRY.md",
 "\n- Jerome rig v4 mouth fix APPROVED by owner thumbs-up reaction Dec22 09:50 CST on proof video renders/jerome-rig-v4-mouth-fix-proof.mp4 (landed main b163d7dd484f). Computed mouth center (294.0,253.5), teeth-anchored grill swap, max center error 0.40px. Jerome rig v3 mouth pivot (285,256) SUPERSEDED/retired for Jerome mouth placement; v3 was DISAPPROVED mouth placement only Dec21 23:06 CST, everything else good. This approval covers the v4 mouth fix only: Jerome sheet v3 and Jerome voice v3 are NOT approved by this reaction and keep their own pending status. Path production/characters/jerome/rig-v4-mouth-fix/\n"),
("AGENT_COMMS.md",
 "\n- [Dec22 09:50 CST verdict] Owner thumbs-up reaction on Jerome rig v4 mouth-fix proof video (main b163d7dd484f): Jerome rig v4 mouth fix APPROVED. v3 mouth pivot superseded/retired for mouth placement. Jerome sheet v3 and voice v3 not approved by this reaction, own pending status unchanged.\n"),
("WHERE-IS-EVERYTHING.md",
 "\n- Jerome rig v4 mouth fix APPROVED Dec22 09:50 CST by owner thumbs-up on proof video: production/characters/jerome/rig-v4-mouth-fix/ (README, mouth-registry.json, renders/jerome-rig-v4-mouth-fix-proof.mp4, landed b163d7dd484f). v3 mouth pivot superseded for mouth placement. Jerome sheet v3 / voice v3 still own pending status, not approved by this reaction.\n"),
("docs/verbatim-log/cape-jones-jerome-mouth-dec21.md",
 "\nOwner Dec22 09:50 CST: thumbs-up reaction to Jerome rig v4 mouth-fix proof video (main b163d7dd484f). Recorded as Jerome rig v4 mouth fix APPROVED. Jerome sheet v3 and voice v3 not approved by this reaction.\n"),
]
tree=[]
for path,add in adds:
 c=get(path)
 if add.strip() in c:
  print("already",path); continue
 c+=add
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
 tree.append({"path":path,"mode":"100644","type":"blob","sha":b["sha"]})
 print("staged",path)
# update rig README status line
rp="production/characters/jerome/rig-v4-mouth-fix/README.md"
rc=get(rp)
new=rc.replace("# Jerome rig v4 mouth-placement fix — NOT APPROVED pending owner verdict",
 "# Jerome rig v4 mouth-placement fix — APPROVED Dec22 09:50 CST by owner thumbs-up reaction on proof video")
new=new.replace("Status: **NOT APPROVED pending owner verdict.** v3 recorded DISAPPROVED mouth placement only.",
 "Status: **APPROVED Dec22 09:50 CST** (owner thumbs-up reaction on renders/jerome-rig-v4-mouth-fix-proof.mp4, landed b163d7dd484f). v3 mouth pivot (285,256) superseded/retired for Jerome mouth placement; v3 DISAPPROVED mouth placement only Dec21 23:06 CST, everything else good. Jerome sheet v3 and voice v3 are not approved by this reaction.")
if new!=rc:
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(new.encode()).decode(),"encoding":"base64"}))
 tree.append({"path":rp,"mode":"100644","type":"blob","sha":b["sha"]}); print("staged",rp)
if not tree: raise SystemExit("nothing to land")
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome rig v4 mouth fix APPROVED owner thumbs-up Dec22 09:50 CST, v3 mouth pivot superseded, sheet/voice v3 not approved","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"];print("VERIFY head match",h2==nc["sha"],h2)
for p,_ in adds+[(rp,"")]:
 c=get(p); ok="APPROVED" in c and "Dec22 09:50" in c
 print("READBACK",p,"approval-present",ok,"chars",len(c))
