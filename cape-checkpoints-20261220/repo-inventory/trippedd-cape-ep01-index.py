#!/usr/bin/env python3
import base64, json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/TRIPPEDD-Production-studios-"
BRANCH="cape-ep01-storyboard-material-index-20261220"
PATH="docs/cape-ep01-storyboard-material-20261220.md"
CONTENT="""# Cape / EP01 storyboard cuts and material — found 2026-12-20

Mars, 2026-12-20 12:29 CST: cold open v4 is DISAPPROVED. It is a cool
draft only, not the real storyboard. Do not build on v4. Use the actual
material below.

## Actual Cape material already in this repo (verified on main)

Promo spec (the Immortal Qombat cut list, shot by shot):
- production/TRIPPEDD_EP01/breaks/promos/cape-jones-immortal-qombat.json
  (1,660 bytes) — tag: "IMMORTAL QOMBAT. CAPE VS PANTERA."
- production/TRIPPEDD_EP01/breaks/out/cape-jones-immortal-qombat-promo.mp4
  (5,292,550 bytes) + promo sheet PNG (593,669 bytes)

Source cuts the promo is built from
(production/TRIPPEDD_EP01/breaks/sources/cape-jones/):
- portal/cape_tv_portal_transform.mp4 (3,690,809 bytes) — into the TV
- portal/cape_vs_pantera_ingame.mp4 (3,229,533 bytes) — 3D fight
- portal/cape_portal_2d.mp4 (483,606 bytes) — 2D portal
- immortal-qombat-title-card-anim.mp4 (237,997 bytes)
- pantera-2plus4-throw-20261118.mp4 (545,909 bytes)
- pantera-fight-proof-20261103-fixed2.mp4 (1,951,794 bytes)
- pantera-kneepole-after-1plus3.mp4 (315,290 bytes)
- dance-scene-V1-EN-FINAL-20261101.mp4 (26,840,791 bytes)
- cape-jones-hallway-parody-20261102.mp4 (2,386,447 bytes)
- teleportation-afterglow-20261031.gif (653,791 bytes)

Law recorded in the promo spec: 2D world shots come from his 2D rig;
after he flies into the TV he is 3D, captured in engine. Never the
clay chain proof.

## EP01 / storyboard docs in this repo (12 storyboard paths)

- production/EP01/README.md — EP01 "The Walk", active production
- docs/pilot/EP01-CUT-COMPARISON.md — autonomous vs showrunner cut
- show/in-the-bushes/animatic/EP01-VISUAL-STORYBOARD.md
- show/in-the-bushes/animatic/ep01-opening.storyboard.md
- show/in-the-bushes/animatic/ep01-origin-opening-v2.storyboard.md
- show/in-the-bushes/storyboards/ep01-origin-opening-scene-board.svg
- production/WIZARD_GANG_EP01/STORYBOARD.md
- production/WIZARD_GANG_SHORT_01/STORYBOARD.md
- production/DAMN_SHITS_WILD/EP01/STORYBOARDS.md
- tools/storyboard/PANELFORGE.md, tools/storyboard/animatic.py
- assets/references/ep01/storyboard-transfer-receipt-2026-10-10.md

Note: no path in this repo matches kombat / pantera / wormhole /
cold-open by name; the Cape fight material is filed under
"immortal-qombat" and the portal folder above.

## Actual storyboard material on disc (shared computer, not in this repo)

Cape Jones CJ01-CJ30 (Sunset Punch) storyboard set:
- cape-jones-rig/storyboards-animatic-20261031/animatic/
  cape-jones-animatic-CJ01-CJ30-20261031.mp4 (3.6 MB) + .gif (4.8 MB)
- cape-jones-rig/storyboards-animatic-20261031/
  storyboard-index-30panel-20261031.png (2.1 MB)
- cape-jones-flying/characters/sheets/storyboards/
  storyboard-sheet-1.jpg .. storyboard-sheet-5.jpg (1.9 MB total)
- cape-jones-rig/gap-close-tv-20261031/edl-cj01-cj30-20261031.json
- cape-jones-rig/episode-cj01-cj30-clean-20261101/
  episode-cj01-cj30-clean-20261101.mp4 (38 MB) + chat cut (8.4 MB)

Disapproved draft, kept as checkpoint only, do not use as storyboard:
- cape-jones-rig/immortal-kombat-cold-open-20261220/
  immortal-kombat-cold-open-v4-20261220.mp4 (14 MB) — DISAPPROVED
  2026-12-20. v1/v3 in the same folder are earlier drafts.

Counts: repo Cape source cuts found 10/10 listed, storyboard docs
12/12 listed, disc storyboard sets 5/5 listed. Still owed: Mars's
call on which actual cut the episode builds from.
"""
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(method,path,payload=None):
    req=urllib.request.Request("https://api.github.com"+path,
        data=json.dumps(payload).encode() if payload is not None else None, method=method)
    req.add_header("Accept","application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version","2022-11-28")
    req.add_header("User-Agent","Muse-GitHub-Api")
    if payload is not None: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=60) as r:
            b=r.read(); return r.status, json.loads(b.decode()) if b else {}
    except urllib.error.HTTPError as e:
        b=e.read().decode("utf-8","replace")
        try: return e.code, json.loads(b)
        except Exception: return e.code, {"raw":b}

s,d=call("GET",f"/repos/{REPO}/branches/main"); main=d["commit"]["sha"]; print("main",s,main,flush=True)
s,d=call("GET",f"/repos/{REPO}/contents/{PATH}?ref=main"); print("existing",s,d.get("sha"),d.get("size"),flush=True)
if s==200: print("ALREADY PRESENT"); sys.exit(0)
s,d=call("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BRANCH}","sha":main})
print("branch",s,d.get("ref") or d.get("message"),flush=True)
s,d=call("PUT",f"/repos/{REPO}/contents/{PATH}",{
 "message":"Docs: Cape/EP01 storyboard material index, cold open v4 disapproved (Mars 2026-12-20)",
 "content":base64.b64encode(CONTENT.encode()).decode(),"branch":BRANCH})
print("put",s,d.get("content",{}).get("sha"),d.get("content",{}).get("size"),d.get("message"),flush=True)
if s not in (200,201): sys.exit(1)
head=d["commit"]["sha"]
s,d=call("POST",f"/repos/{REPO}/pulls",{"title":"Docs: Cape/EP01 storyboard material index (v4 disapproved)",
 "head":BRANCH,"base":"main","body":"Additions only, 0 deletions. Index of actual Cape/EP01 storyboard cuts and material found in this repo and on disc, after Mars disapproved cold open v4 on 2026-12-20."})
print("PR",s,d.get("number"),d.get("html_url"),d.get("message"),flush=True)
if s not in (200,201): sys.exit(1)
pr=d["number"]
s,files=call("GET",f"/repos/{REPO}/pulls/{pr}/files")
print("files",s,[(f["filename"],f["status"],f["additions"],f["deletions"]) for f in files],flush=True)
for i in range(36):
    s,d=call("GET",f"/repos/{REPO}/commits/{head}/check-runs")
    runs=d.get("check_runs",[]) if isinstance(d,dict) else []
    print("checks",i,[(r["name"],r["status"],r["conclusion"]) for r in runs],flush=True)
    if runs and all(r["status"]=="completed" for r in runs):
        if all(r["conclusion"] in ("success","neutral","skipped") for r in runs): break
        print("CHECK FAILED - not merging",flush=True); sys.exit(2)
    time.sleep(10)
else:
    print("CHECK TIMEOUT - not merging",flush=True); sys.exit(3)
s,d=call("PUT",f"/repos/{REPO}/pulls/{pr}/merge",{"merge_method":"merge"})
print("merge",s,d.get("merged"),d.get("sha"),d.get("message"),flush=True)
s,d=call("GET",f"/repos/{REPO}/contents/{PATH}?ref=main")
print("verify main",s,d.get("sha"),d.get("size"),"expected",len(CONTENT.encode()),flush=True)
s,d=call("GET",f"/repos/{REPO}/branches/main"); print("new main",s,d["commit"]["sha"],flush=True)
