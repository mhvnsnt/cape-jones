import base64, json, os, pathlib, sys
sys.path.insert(0, os.path.expanduser("~/workspace/cape-jones-rig/landing-20261101"))
from gh import call, OWNER, REPO
base=pathlib.Path.home()/"workspace/cape-jones-rig/free-harmony-equivalents-20261220"
main=call("GET",f"/repos/{OWNER}/{REPO}/commits/main")["sha"]
print("main",main)
branch="free-harmony-equivalents-20261220"
try:
    print(call("POST",f"/repos/{OWNER}/{REPO}/git/refs",{"ref":f"refs/heads/{branch}","sha":main}))
except SystemExit:
    print("branch may exist, continuing")
files=[]
for p in sorted(base.rglob("*")):
    if p.is_file() and p.name!="land_pr.py":
        files.append((f"free-harmony-equivalents-20261220/{p.relative_to(base)}",p))
files.append(("STUDIO-TOOLS-INDEX-20261220.md",base/"STUDIO-TOOLS-INDEX-20261220.md"))
files.append(("STUDIO-TOOLS-INDEX-20261220.json",base/"STUDIO-TOOLS-INDEX-20261220.json"))
for repo_path,local in files:
    body={"message":f"Free Harmony equivalents index + Tahoma/Blender wiring test 20261220: {repo_path}",
          "content":base64.b64encode(local.read_bytes()).decode(),"branch":branch}
    # existing sha?
    try:
        cur=call("GET",f"/repos/{OWNER}/{REPO}/contents/{repo_path}?ref={branch}")
        if isinstance(cur,dict) and cur.get("sha"): body["sha"]=cur["sha"]
    except SystemExit:
        pass
    r=call("PUT",f"/repos/{OWNER}/{REPO}/contents/{repo_path}",body)
    print("put",repo_path,local.stat().st_size,r.get("content",{}).get("sha","")[:12])
# refer-back append
cur=call("GET",f"/repos/{OWNER}/{REPO}/contents/REFER-BACK-INDEX-20261101.md?ref={branch}")
text=base64.b64decode(cur["content"]).decode()
line="\n- STUDIO TOOLS (2026-12-20, read first): STUDIO-TOOLS-INDEX-20261220.md + .json at repo root and free-harmony-equivalents-20261220/ — Tahoma2D/OpenToonz, Blender+COA, Synfig, Krita, Friction, Glaxnimate, Wick, Pencil2D, DragonBones, Godot Skeleton2D, Brinimate, Rigby2D, Cape Jones Toon. Tested vs owed labelled per tool.\n"
if "STUDIO-TOOLS-INDEX-20261220" not in text:
    body={"message":"Refer-back: point agents to STUDIO-TOOLS-INDEX-20261220 first",
          "content":base64.b64encode((text.rstrip()+"\n"+line).encode()).decode(),"branch":branch,"sha":cur["sha"]}
    print("refer-back",call("PUT",f"/repos/{OWNER}/{REPO}/contents/REFER-BACK-INDEX-20261101.md",body).get("content",{}).get("sha","")[:12])
pr=call("POST",f"/repos/{OWNER}/{REPO}/pulls",{"title":"Free Harmony equivalents: studio tools index + Tahoma2D/Blender wiring test (2026-12-20)","head":branch,"base":"main","body":"Mars 2026-12-20: pull ALL free Harmony equivalents in, wire up, label/name for all agents every turn.\n\n- STUDIO-TOOLS-INDEX-20261220.md/.json at root + free-harmony-equivalents-20261220/\n- Tahoma2D 1.6.3 launcher tested (libOpenGL fix), GUI .tnz owed\n- Blender 5.2.3 Cape Jones cut-out test, keys 1/12/24, wiring only, approval 0/1\n- Refer-back index updated to point here first\n- 0 deletions, originals untouched"})
print("PR",pr["number"],pr["html_url"])
pathlib.Path("/var/tmp/pr-number.txt").write_text(str(pr["number"]))
