import subprocess, json, base64, os, time, glob, re, hashlib
REPO="mhvnsnt/cape-jones"
def gh(args, inp=None):
    for i in range(3):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry",i,r.stderr[:300],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob_bytes(b):
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
      json.dumps({"content":base64.b64encode(b).decode(),"encoding":"base64"}))["sha"]

rows={
1:("roxie/roxie-pitch+60-gen-FAIL-reference.jpg","Roxie +60 generated","FAIL pitch near-level, reference only"),
2:("roxie/roxie-pitch+30-gen-FAIL-reference.jpg","Roxie +30 generated","FAIL pitch near-level, reference only"),
3:("roxie/roxie-pitch-30-gen-FAIL-reference.jpg","Roxie -30 generated","FAIL pitch weak/near-level, reference only"),
4:("roxie/roxie-pitch-60-gen-FAIL-reference.jpg","Roxie -60 generated","FAIL pitch mild low not -60, reference only"),
5:("velvet/velvet-level-clean-PASS.jpg","Velvet level","PASS clean/identity/level, no joint lines/ball connections"),
6:("velvet/velvet-pitch+60-gen-FAIL-reference.jpg","Velvet +60 generated","FAIL pitch near-level, reference only"),
7:("velvet/velvet-pitch+30-gen-FAIL-reference.jpg","Velvet +30 generated","FAIL pitch near-level, reference only"),
8:("velvet/velvet-pitch-30-gen-FAIL-reference.jpg","Velvet -30 generated","FAIL pitch weak low, brown trim added, reference only"),
9:("velvet/velvet-pitch-60-gen-PASS.jpg","Velvet -60 generated","PASS true strong bottom-up, clean"),
10:("sable/sable-level-clean-PASS.jpg","Sable level","PASS clean/identity/straps+rings/level"),
11:("velvet/velvet-pitch+60-redraw-PASS.jpg","Velvet +60 redraw","PASS top-down preserved, pitch softened vs source strip, joints gone"),
12:("velvet/velvet-pitch+30-redraw-PASS.jpg","Velvet +30 redraw","PASS-weak high angle present softened, joints gone"),
13:("velvet/velvet-pitch-30-redraw-PASS.jpg","Velvet -30 redraw","PASS true low angle, joints gone, minor brown trim leg openings"),
14:("roxie/roxie-pitch+60-cross-FAIL-reference.jpg","Roxie +60 cross-character redraw","FAIL pitch collapsed near-level, identity/clean pass, reference only"),
}
files={}
for p in glob.glob(os.path.expanduser('~/workspace/browser_downloads/node-session-*/*.jpg')):
    m=re.search(r'Z-(\d+)-',p)
    if m and int(m.group(1)) in rows: files[int(m.group(1))]=p
assert sorted(files)==list(range(1,15)), sorted(files)

base="production/universal-rig-8dir/clean-sheets-dec22/"
tree=[]; lines=[]
for n in range(1,15):
    data=open(files[n],'rb').read(); sha=hashlib.sha256(data).hexdigest()
    rel,name,verdict=rows[n]
    tree.append({"path":base+rel,"mode":"100644","type":"blob","sha":blob_bytes(data)})
    lines.append(f"| {name} | `{rel}` | {verdict} | {len(data)} | `{sha[:16]}` |")
    print(n,rel,len(data),sha[:16],flush=True)

report="# Clean sheets Dec 22 2026 — Roxie / Velvet / Sable rows (NOT APPROVED)\n\n"
report+="Route: Google Flow Nano Banana 3, 16:9 x1, 2K downloads, reference-attached locked method (`docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`), account fmmg.mars@gmail.com Google AI Pro. Roxie clean level pilot already APPROVED/landed 13a9f2ef, not repeated here. All rows below NOT APPROVED pending owner verdict; FAIL rows are reference only, never sheet/pitch cells.\n\n"
report+="Owner Velvet order Dec 22 20:59 CST: regenerate Velvet without joint lines and ball connections, cleaner instead of action figure, everything else same.\n\n"
report+="Finding: generating pitch from front identity collapses near-level (Roxie all pitch, Velvet +60/+30/-30 gen, Roxie cross-character redraw). Redrawing the existing true-pitch strip itself preserves pitch for same character (Velvet +60/+30/-30 redraw PASS, pitch softened). Velvet -60 generated hit true bottom-up.\n\n"
report+="| Row | File | Verdict | Bytes | sha256 |\n|---|---|---|---|---|\n"+"\n".join(lines)+"\n\n"
report+="State: Velvet clean level + all pitch rows PASS (redraw/gen); Sable clean level PASS, pitch owed; Roxie clean level APPROVED earlier, pitch still owed (catsuit-strip redraw test running separately). No 40/40 claimed for any girl from these rows; slicing/clean-alpha/FLA owed. Labels eye-checked on contact sheet before landing.\n"
tree.append({"path":base+"REPORT-CLEAN-SHEETS-DEC22.md","mode":"100644","type":"blob","sha":blob_bytes(report.encode())})

verbatim="""# Verbatim Dec 22 2026 Velvet clean regeneration order

Owner Dec 22 20:57 CST: Velvet cell wasn't flat, it was shaded also; show the
tall and leggy comparison you mean.
Owner Dec 22 20:58 CST: show Velvet's cells again, that one doesn't look how
it should, not clean like the one just generated for Roxie.
Owner Dec 22 20:59 CST: "They look good and clean from far away can you
regenerate them without the um joint lines and ball connections um and stuff
and make it look like cleaner instead of like you know like a action figure.
But everything else the same."

Agent record: Velvet clean level PASS, +60/+30/-30 redraw PASS pitch softened,
-60 generated PASS; Sable clean level PASS; Roxie pitch generated/cross FAIL
near-level reference only. Rows: production/universal-rig-8dir/clean-sheets-dec22/
NOT APPROVED pending owner verdict.
"""
tree.append({"path":"docs/verbatim-log/cape-jones-velvet-clean-regen-dec22-2059.md","mode":"100644","type":"blob","sha":blob_bytes(verbatim.encode())})

def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()

marker="clean-sheets-dec22"
appends=[
 ("AGENT_COMMS.md","\n- CLEAN SHEETS DEC22 rows landed `production/universal-rig-8dir/clean-sheets-dec22/` NOT APPROVED: Velvet level PASS, +60/+30/-30 redraw PASS (pitch softened, joints/ball connections gone per owner 20:59 order), -60 gen PASS; Sable level PASS; Roxie pitch gen + cross redraw FAIL near-level reference only. Finding: pitch from front identity collapses; redrawing true-pitch strip preserves pitch same-character. Roxie level APPROVED earlier 13a9f2ef. No 40/40 claimed; slicing/FLA owed.\n"),
 ("WHERE-IS-EVERYTHING.md","\n- Dec22 clean sheet rows (Velvet/Sable PASS rows, Roxie pitch FAIL reference): `production/universal-rig-8dir/clean-sheets-dec22/REPORT-CLEAN-SHEETS-DEC22.md`\n"),
 ("docs/APPROVAL-REGISTRY.md","\n- Clean sheets Dec22 rows: NOT APPROVED pending owner verdict. `production/universal-rig-8dir/clean-sheets-dec22/` Velvet level/+60/+30/-30 redraw/-60 PASS, Sable level PASS, Roxie pitch FAIL reference only. (Roxie clean level APPROVED separately 13a9f2ef.)\n"),
]
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,text in appends:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob_bytes((cur+text).encode())})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Clean sheets Dec22: Velvet clean level+pitch redraws PASS, Sable level PASS, Roxie pitch FAIL reference (NOT APPROVED)","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:300]); time.sleep(3)
else: raise SystemExit("ref update failed")

head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("origin/main",head)
for n in range(1,15):
    p=base+rows[n][0]; d=gh([f"repos/{REPO}/contents/{p}?ref={head}"])
    local=os.path.getsize(files[n]); print("VERIFIED",p,d["size"],"local",local,"match",d["size"]==local)
for p in [base+"REPORT-CLEAN-SHEETS-DEC22.md","docs/verbatim-log/cape-jones-velvet-clean-regen-dec22-2059.md"]:
    d=gh([f"repos/{REPO}/contents/{p}?ref={head}"]); print("VERIFIED",p,d["size"])
for p,_ in appends: print("MARKER",p,marker in fetch(p,head))
