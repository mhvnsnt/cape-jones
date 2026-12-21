#!/usr/bin/env python3
"""Land files into repo branch via Git Data API (tree+commit+ref), 1 commit, no clone."""
import json, pathlib, subprocess, sys, shutil
BASE=pathlib.Path.home()/"workspace/higgsfield-anime-pipeline"
def gh(*a,inp=None):
    r=subprocess.run(["gh","api",*a],input=inp,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(f"gh {' '.join(a)}: {(r.stdout+r.stderr)[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def land(repo, files, message, branch="main"):
    # files: list of (dest_path, content_str)
    ref=gh(f"repos/mhvnsnt/{repo}/git/ref/heads/{branch}")
    head=ref["object"]["sha"]
    commit=gh(f"repos/mhvnsnt/{repo}/git/commits/{head}")
    tree=gh(f"repos/mhvnsnt/{repo}/git/trees","-X","POST","--input","-",inp=json.dumps({
        "base_tree":commit["tree"]["sha"],
        "tree":[{"path":p,"mode":"100644","type":"blob","content":c} for p,c in files]}))
    new=gh(f"repos/mhvnsnt/{repo}/git/commits","-X","POST","--input","-",inp=json.dumps({
        "message":message,"tree":tree["sha"],"parents":[head]}))
    gh(f"repos/mhvnsnt/{repo}/git/refs/heads/{branch}","-X","PATCH","--input","-",inp=json.dumps({"sha":new["sha"]}))
    v=gh(f"repos/mhvnsnt/{repo}/git/ref/heads/{branch}")["object"]["sha"]
    assert v==new["sha"]
    return {"repo":repo,"commit":new["sha"],"parent":head,"files":len(files)}
def pack_files(repo,cls,note):
    out=[]
    for p in sorted((BASE/"pack").rglob("*")):
        if p.is_file():
            c=p.read_text()
            if p.name=="HEADER.md":
                c=c.replace("{{REPO}}",repo).replace("{{CLASS}}",cls)+f"\nClassification note (2026-12-16, from actual README/tree): {note}\n"
            out.append(("docs/higgsfield-anime-pipeline/"+str(p.relative_to(BASE/"pack")),c))
    return out
def dir_files(src,dest):
    src=pathlib.Path(src); return [(dest+"/"+str(p.relative_to(src)),p.read_text()) for p in sorted(src.rglob("*")) if p.is_file()]
if __name__=="__main__":
    targets=json.loads(pathlib.Path(sys.argv[1]).read_text())
    results=[]
    for t in targets:
        try:
            files=pack_files(t["repo"],t["cls"],t["note"])
            if t.get("extra"): files+=dir_files(t["extra"],t["extra_dest"])
            res=land(t["repo"],files,t.get("message",f"Wire Higgsfield/Kling/Wan/Flow anime pipeline + standing rules ({t['cls']}) — 2D is 2D, 3D is 3D, finish first, ready before credits"))
            res["class"]=t["cls"]; print("OK",json.dumps(res),flush=True)
        except Exception as e:
            res={"repo":t["repo"],"error":str(e)[:400]}; print("FAIL",json.dumps(res),flush=True)
            if "rate limit" in str(e).lower(): results.append(res); break
        results.append(res)
    out=BASE/"land-results.json"
    prev=json.loads(out.read_text()) if out.exists() else []
    out.write_text(json.dumps(prev+results,indent=1))
    shutil.rmtree(BASE/"staging",ignore_errors=True)
