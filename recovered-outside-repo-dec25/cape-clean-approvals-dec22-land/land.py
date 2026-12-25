import subprocess,json,base64,os,time,hashlib,glob
REPO="mhvnsnt/cape-jones"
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
rows=[
 ("roxie/roxie-pitch+60-catsuit-redraw-APPROVED.jpg","Roxie +60 top-down catsuit-strip redraw","APPROVED owner thumbs-up Dec 22 evening; true top-down, default tiger outfit, clean",
 glob.glob(os.path.expanduser('~/workspace/browser_downloads/node-session-8c2c6ab9*/*-15-*.jpg'))[0]),
 ("roxie/roxie-pitch+30-catsuit-redraw-PASSweak.jpg","Roxie +30 high catsuit-strip redraw","PASS-weak pitch softened high; identity/outfit/clean pass; NOT APPROVED",
 glob.glob(os.path.expanduser('~/workspace/browser_downloads/node-session-8c2c6ab9*/*-16-*.jpg'))[0]),
 ("roxie/roxie-pitch-30-catsuit-redraw-PASSweak.jpg","Roxie -30 low catsuit-strip redraw","PASS-weak weak low/near-level; identity/outfit/clean pass; NOT APPROVED",
 glob.glob(os.path.expanduser('~/workspace/browser_downloads/node-session-8c2c6ab9*/*-17-*.jpg'))[0]),
 ("roxie/roxie-pitch-60-catsuit-redraw-PASS.jpg","Roxie -60 bottom-up catsuit-strip redraw","PASS true bottom-up; defect first figure smaller; NOT APPROVED",
 os.path.expanduser('~/workspace/browser_downloads/sess-867636551/browser-download-20261223T035121.384335582Z-0-Redrawing_character_with_new_outfit_bc0c6ddd_2K.jpg')),
 ("sable/sable-pitch+60-detailed-APPROVED.jpg","Sable +60 top-down detailed","APPROVED owner Dec 22 21:59 CST better quality art; detailed shading, straps held; defect third figure 3/4 not profile",
 os.path.expanduser('~/workspace/browser_downloads/sess-867636551/browser-download-20261223T035330.594864966Z-1-Redraw_figures_with_new_outfit_73ac306c_2K.jpg')),
]
base="production/universal-rig-8dir/clean-sheets-dec22/";tree=[];lines=[]
for rel,name,verdict,src in rows:
 data=open(src,'rb').read();sha=hashlib.sha256(data).hexdigest()
 tree.append({"path":base+rel,"mode":"100644","type":"blob","sha":blob(data)})
 lines.append(f"| {name} | `{rel}` | {verdict} | {len(data)} | `{sha[:16]}` |");print(rel,len(data),sha[:16],flush=True)
report="\n\n## Approvals + latest rows Dec 22 evening\n\n"
report+="APPROVED: Roxie clean level (13a9f2ef), Roxie +60 top-down redraw (thumbs), Velvet level clean (thumbs), Velvet +60 top-down redraw (thumbs) BUT double-bang defect fix ordered for EVERY Velvet image (one white-outlined bang correct, second stacked bang above defect, corrected going forward), Sable level clean APPROVED kept (flat) with detailed-style redo still standing, Sable +60 detailed top-down APPROVED Dec 22 21:59 CST.\n\n"
report+="QUALITY LOCK Dec 22 21:59 CST: all Sable quality art to detailed top-down quality, no flat quality anywhere including her rig; better rigs and FLA pieces based on clean sheets going forward, clean alphas, assembled never action-figure looking.\n\n"
report+="| Row | File | Verdict | Bytes | sha256 |\n|---|---|---|---|---|\n"+"\n".join(lines)+"\n\n"
report+="Queue stopped at Flow usage limit on fmmg.mars account; marquiswhitacre saved password rejected, secure re-entry needed. Remaining: Sable +30/-30/-60 detailed, Sable detailed level, Roxie/Sable catsuit 5 rows each, Velvet single-bang redo 5 rows. No 40/40 claimed; slicing/clean-alpha/FLA owed.\n"
verbatim="""# Verbatim Dec 22 2026 approvals + quality lock

Owner Dec 22 21:41 CST: show all new clean ones, both attires each character;
multiple tries top-down show all; full 40 cells each, how many cleanly at a
time without getting lazy/sloppy (answer: 5-figure row).
Owner Dec 22 21:43 CST Sable level: good, not disapproved, not as detailed as
Velvet/Roxie, closer to their art style, too flat, keep this one, more of hers
closer to Roxie/Velvet style. Then: "I actually do approve this but what I
still what I said last time still stands".
Owner Dec 22 21:44-21:47 CST Velvet bang: white outline around bang correct,
second bang with white outlines above first is defect, fix in every one of her
images, fixed and corrected going forward.
Owner Dec 22 21:59 CST Sable detailed top-down: "Okay yeah this is better
quality art and this is approved. We gotta make all her quality art to this
quality no more flat quality stuff not even on her rig and we need to make
better rigs better rigs and FLA pieces based on all this stuff going forward
so they have clean alphas and so they don't go together looking like a
action figure."
Thumbs-up approvals Dec 22 evening: Roxie top-down redraw, Velvet level,
Velvet top-down redraw, Sable level, Sable detailed top-down.
"""
tree.append({"path":"docs/verbatim-log/cape-jones-approvals-quality-lock-dec22-2159.md","mode":"100644","type":"blob","sha":blob(verbatim.encode())})
marker="approvals-quality-lock-dec22"
appends=[
 ("AGENT_COMMS.md","\n- APPROVALS DEC22 evening: Roxie level+top-down APPROVED; Velvet level+top-down APPROVED with double-bang defect fix ordered ALL Velvet images single-bang going forward; Sable level APPROVED kept flat + detailed redo stands; Sable detailed top-down APPROVED 21:59. QUALITY LOCK: no flat Sable art/rig, better rigs/FLA from clean sheets, clean alphas, never action-figure. Latest rows clean-sheets-dec22. Queue usage-limit/second-login rejected.\n"),
 ("WHERE-IS-EVERYTHING.md","\n- Dec22 approvals/quality lock + latest Roxie/Sable rows: `production/universal-rig-8dir/clean-sheets-dec22/REPORT-CLEAN-SHEETS-DEC22.md` approvals section.\n"),
 ("docs/APPROVAL-REGISTRY.md","\n- APPROVED Dec22: Roxie clean level, Roxie +60 redraw, Velvet level, Velvet +60 redraw (double-bang fix ordered all Velvet), Sable level kept, Sable +60 detailed 21:59. Quality lock no flat Sable/rig, better rigs/FLA clean alphas no action figure. NOT APPROVED: Roxie +30/-30/-60 redraws pending verdict.\n"),
]
for attempt in range(5):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 cur=fetch(base+"REPORT-CLEAN-SHEETS-DEC22.md",head)
 if marker not in cur: t.append({"path":base+"REPORT-CLEAN-SHEETS-DEC22.md","mode":"100644","type":"blob","sha":blob((cur+report+f"\n<!-- {marker} -->\n").encode())})
 for path,text in appends:
  cur=fetch(path,head)
  if "APPROVALS DEC22" not in cur and "APPROVED Dec22" not in cur:
   t.append({"path":path,"mode":"100644","type":"blob","sha":blob((cur+text).encode())})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))["sha"]
 commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Approvals Dec22: Roxie/Velvet/Sable rows approved, Velvet double-bang fix, Sable quality lock, latest rows","tree":nt,"parents":[head]}))["sha"]
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",commit);break
 print("ref retry",r.stderr[:300]);time.sleep(3)
else: raise SystemExit("ref failed")
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"];print("origin/main",head)
for rel,name,verdict,src in rows:
 d=gh([f"repos/{REPO}/contents/{base+rel}?ref={head}"]);print("VERIFIED",rel,d["size"],"local",os.path.getsize(src),d["size"]==os.path.getsize(src))
for p in [base+"REPORT-CLEAN-SHEETS-DEC22.md","docs/verbatim-log/cape-jones-approvals-quality-lock-dec22-2159.md"]:
 d=gh([f"repos/{REPO}/contents/{p}?ref={head}"]);print("VERIFIED",p,d["size"])
for p,_ in appends: print("MARKER",p,("APPROVALS DEC22" in fetch(p,head) or "APPROVED Dec22" in fetch(p,head)))
