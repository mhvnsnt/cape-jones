import subprocess, json, base64, os, time
os.chdir(os.path.expanduser("~/workspace/cape-clean-sheet-lock-dec22"))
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

runpack=open(os.path.expanduser("~/workspace/proactivity/cape-roxie-sable-clean-sheet-run/RUN-PACK-DEC22.md")).read()
method = """# Clean-sheet generation method — LOCKED (owner, Dec 22 2026 20:56 CST)

Owner order (verbatim substance): "lock in that method so we just use that
instead of any of the ones that are rejecting or denying the work for images
like this that might get denied even though there was no reason for it to get
denied anyway."

## The locked method
For character sheets/images that other routes reject or deny, use Google Flow
Nano Banana (image), reference-attached, one 5-figure row at a time:
1. Girl's approved front attached FIRST for identity: likeness, outfit cut,
   how the hair sits, proportions. Cleaner only, nothing redesigned.
2. Velvet clean 40 chart (level) or matching Velvet pitch strip (pitch rows)
   attached SECOND for clean artwork style + camera angle only, never identity.
3. Exploded puppet sheet NEVER attached to sheet generations (it caused the
   joint circles). Exploded sheets are rig-building reference only.
4. Prompt locked: whole clean finished character drawings exactly like the
   Velvet turnaround sheet; five whole figures front / three-quarter front /
   side / three-quarter back / back at one pitch; no joint circles, no pivot
   dots, no action-figure construction lines, no separated pieces, no text,
   no panels, no borders, no floor, plain white background.
5. Pilot row first, eye-check before batching. Joint circles, likeness drift,
   outfit/hair change, or near-level pitch = FAIL: fix prompt/reference and
   rerun that row; never batch drift, never fake cells.
6. Download highest resolution (2K), slice canonical cells, clean-alpha gate
   (border alpha 0), FLA extraction, registry, land main read-back verified,
   sweep verified local copies, show named proof pending owner verdict.

## Proof of method: Roxie clean level pilot APPROVED Dec 22 20:56 CST
Owner thumbs-up approved the Roxie clean level row pilot
(`production/universal-rig-8dir/roxie-clean-level-dec22/roxie-clean-level-row-approved-dec22.jpg`,
sha256 9486b8ae131f437e611f6761b182f8bd3d7e2efb033f09a16dc42b92fa57c338).
Whole clean drawings, no joint circles/pivot marks, bangs cover eyes, tiger
center-ring/side-tie two-piece, gold pendant, pink platforms, all 5 yaw views.
Caveats recorded: center ring reads small; slightly less tall/leggy and more
shaded than Velvet flat cel. Approval covers this level row pilot only.
Roxie pitch rows + Sable rows were running separately at lock time; not
claimed done here. Dec 21 jointed level row (cb61daf0) is superseded as sheet
source by this clean row; likeness-pass reference only.

## Account state (exact, Dec 22 evening)
Saved marquiswhitacre@gmail.com password was REJECTED by Google ("wrong
password"); do not retry it or start recovery without owner word. Pilot ran on
already signed-in fmmg.mars@gmail.com (Google AI Pro in Flow). Second-account
login needs a fresh secure-card save before agents can click it.

---

## Source run pack (Dec 22, pre-approval)

""" + runpack

report = """# Roxie clean level row pilot — APPROVED Dec 22 2026 20:56 CST

- Image: `roxie-clean-level-row-approved-dec22.jpg`
  sha256 9486b8ae131f437e611f6761b182f8bd3d7e2efb033f09a16dc42b92fa57c338
- Route: Google Flow Nano Banana 3, 16:9, x1, 2K download, reference-attached
  (Roxie approved front identity + Velvet clean 40 chart style; no exploded
  sheet attached). Account: fmmg.mars@gmail.com Google AI Pro (saved
  marquiswhitacre password rejected by Google Dec 22 evening, not retried).
- Eye-check PASS: whole clean finished drawings, NO joint circles/pivot dots/
  construction lines, bangs completely cover eyes, orange tiger side-tie
  two-piece, gold pendant, pink platforms, 5 yaw views front to back, level
  camera, plain white background, no text/panels/floor.
- Caveats: center ring reads small; proportions slightly less tall/leggy;
  rendering slightly more shaded than Velvet flat cel.
- Owner verdict: thumbs-up APPROVED Dec 22 20:56 CST. Scope: this level row
  pilot only. Method locked same message: `docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`.
- Not claimed: Roxie pitch rows, Sable rows (running separately), slicing/FLA
  of this row, 40/40. Dec 21 jointed row cb61daf0 superseded as sheet source.
"""

verbatim = """# Verbatim Dec 22 2026 clean-sheet method lock + Roxie pilot approval

Owner Dec 22 09:51 CST (replying to Roxie Flow rows proof): why do these
sheets have all the joints and pivot things showing like an action figure when
the Velvet sheet doesn't have those, Velvet sheet is clean artwork, what's the
difference / prompt difference / production level difference.
Owner Dec 22 09:51 CST: show secure save card for second Google account, then
run Sable and Roxie's missing rows with Velvet pitch references.
Owner Dec 22 09:52 CST: if the source was whole clean character drawings then
we do that, use that; get the other two characters to come out just how the
Velvet 40 sheet did.
Owner Dec 22 20:43 CST: how's work going, why didn't you get clean character
drawings in sheets done for Roxie and Sable, why never bring those to me.
Owner Dec 22 20:43 CST: I gave you the sign-in, changed the Google sign-in,
don't know if you saw or used it.
Owner Dec 22 20:52 CST: what image generation route will get it correct
exactly how we need them to be.
Owner Dec 22 20:56 CST: thumbs-up reaction approving Roxie clean level row
pilot image.
Owner Dec 22 20:56 CST: "Yeah and lock in that method so we just use that
instead of any of the ones that are rejecting or denying the work um for um
images like this that might get denied even though there's there was no
reason for it to get denied anyway."

Agent record: saved marquiswhitacre password rejected by Google Dec 22
evening; pilot ran on already signed-in fmmg.mars@gmail.com Google AI Pro,
Flow Nano Banana 3 reference-attached, clean row eye-check PASS no joints,
owner approved. Method locked in docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md.
Roxie pitch + Sable rows running separately, not claimed done.
"""

tree=[
 {"path":"docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md","mode":"100644","type":"blob","sha":blob_bytes(method.encode())},
 {"path":"production/universal-rig-8dir/roxie-clean-level-dec22/REPORT-ROXIE-CLEAN-LEVEL-APPROVED-DEC22.md","mode":"100644","type":"blob","sha":blob_bytes(report.encode())},
 {"path":"production/universal-rig-8dir/roxie-clean-level-dec22/roxie-clean-level-row-approved-dec22.jpg","mode":"100644","type":"blob","sha":blob_bytes(open("roxie-clean-level-row-approved-dec22.jpg",'rb').read())},
 {"path":"docs/verbatim-log/cape-jones-clean-sheet-lock-dec22-2056.md","mode":"100644","type":"blob","sha":blob_bytes(verbatim.encode())},
]

def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()

appends=[
 ("AGENT_COMMS.md","CLEAN-SHEET-GENERATION-METHOD-LOCKED",
  "\n- CLEAN-SHEET METHOD LOCKED + Roxie clean level pilot APPROVED Dec22 20:56 CST (owner thumbs-up): Flow Nano Banana reference-attached (approved front identity + Velvet clean chart/pitch strip style-angle, exploded sheet NEVER attached), whole clean drawings no joint circles, pilot eye-check before batching; use instead of routes rejecting/denying these images. Method: `docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`; approved row: `production/universal-rig-8dir/roxie-clean-level-dec22/` (sha256 9486b8ae; caveats center ring small, slightly less tall/shaded). Dec21 jointed row cb61daf0 superseded as sheet source. Account: saved marquiswhitacre password REJECTED by Google Dec22 evening, pilot ran fmmg.mars@gmail.com Pro; fresh secure save needed for second account. Roxie pitch + Sable rows running separately, NOT claimed done.\n"),
 ("WHERE-IS-EVERYTHING.md","CLEAN-SHEET-GENERATION-METHOD-LOCKED",
  "\n- Locked clean-sheet generation method (Flow Nano Banana reference-attached, no exploded sheet, no joints): `docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`; Roxie clean level row APPROVED Dec22: `production/universal-rig-8dir/roxie-clean-level-dec22/`\n"),
 ("docs/APPROVAL-REGISTRY.md","roxie-clean-level-dec22",
  "\n- Roxie clean level row pilot: APPROVED Dec 22 2026 20:56 CST (owner thumbs-up). `production/universal-rig-8dir/roxie-clean-level-dec22/roxie-clean-level-row-approved-dec22.jpg` sha256 9486b8ae131f437e611f6761b182f8bd3d7e2efb033f09a16dc42b92fa57c338. Scope: level row pilot only; caveats center ring small, slightly less tall/shaded. Clean-sheet generation method LOCKED same message (`docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md`). Dec 21 jointed Roxie level row superseded as sheet source.\n"),
]

for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in appends:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob_bytes((cur+text).encode())})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Clean-sheet generation method LOCKED + Roxie clean level pilot APPROVED Dec22: Flow Nano Banana reference-attached, no exploded sheet, no joint circles","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:300]); time.sleep(3)
else:
    raise SystemExit("ref update failed")

# read-back verify
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("origin/main",head)
for p in ["docs/CLEAN-SHEET-GENERATION-METHOD-LOCKED.md",
          "production/universal-rig-8dir/roxie-clean-level-dec22/roxie-clean-level-row-approved-dec22.jpg",
          "production/universal-rig-8dir/roxie-clean-level-dec22/REPORT-ROXIE-CLEAN-LEVEL-APPROVED-DEC22.md",
          "docs/verbatim-log/cape-jones-clean-sheet-lock-dec22-2056.md"]:
    d=gh([f"repos/{REPO}/contents/{p}?ref={head}"])
    print("VERIFIED",p,d["size"],"bytes blob",d["sha"][:12])
for p,marker in [("AGENT_COMMS.md","CLEAN-SHEET-GENERATION-METHOD-LOCKED"),
                 ("WHERE-IS-EVERYTHING.md","CLEAN-SHEET-GENERATION-METHOD-LOCKED"),
                 ("docs/APPROVAL-REGISTRY.md","roxie-clean-level-dec22")]:
    print("MARKER",p,marker in fetch(p,head))
