#!/usr/bin/env python3
import base64, json, pathlib, subprocess, sys
BASE=pathlib.Path.home()/"workspace/higgsfield-anime-pipeline"
BLOCK=(BASE/"standing-rules-block.md").read_text(); MARK="STANDING-RULES-2026-12-16"
def gh(*a,inp=None,check=True):
    r=subprocess.run(["gh","api",*a],input=inp,capture_output=True,text=True)
    if check and r.returncode: raise RuntimeError((r.stdout+r.stderr)[:400])
    return r
def ghj(*a,inp=None): return json.loads(gh(*a,inp=inp).stdout)
def get(repo,path,branch):
    r=gh(f"repos/mhvnsnt/{repo}/contents/{path}?ref={branch}",check=False)
    if r.returncode: return None
    d=json.loads(r.stdout)
    if isinstance(d,list): return None
    return base64.b64decode(d["content"]).decode(errors="replace") if d.get("content") else ""
def do(repo,branch):
    files=[]
    for path,header in [("AGENTS.md","# AGENTS.md\n"),("HANDOFF.md","# HANDOFF\n\nAgent handoff for this repo. Standing rules below govern all work here.\n")]:
        c=get(repo,path,branch)
        if c and MARK in c: continue
        files.append((path,(c.rstrip()+"\n\n"+BLOCK) if c else header+"\n"+BLOCK))
    if not files: return {"repo":repo,"skipped":"already present"}
    head=ghj(f"repos/mhvnsnt/{repo}/git/ref/heads/{branch}")["object"]["sha"]
    tree0=ghj(f"repos/mhvnsnt/{repo}/git/commits/{head}")["tree"]["sha"]
    tree=ghj(f"repos/mhvnsnt/{repo}/git/trees","-X","POST","--input","-",inp=json.dumps({"base_tree":tree0,"tree":[{"path":p,"mode":"100644","type":"blob","content":c} for p,c in files]}))
    new=ghj(f"repos/mhvnsnt/{repo}/git/commits","-X","POST","--input","-",inp=json.dumps({"message":"Standing rules 2026-12-16: correct-by-default/finish-first/ready-before-credits/2D-3D/accounts-tools registry (AGENTS.md+HANDOFF.md)","tree":tree["sha"],"parents":[head]}))
    r=gh(f"repos/mhvnsnt/{repo}/git/refs/heads/{branch}","-X","PATCH","--input","-",inp=json.dumps({"sha":new["sha"]}),check=False)
    if r.returncode:
        if "pull request" not in (r.stdout+r.stderr): raise RuntimeError((r.stdout+r.stderr)[:400])
        br="standing-rules-2026-12-16"
        rr=gh(f"repos/mhvnsnt/{repo}/git/refs","-X","POST","--input","-",inp=json.dumps({"ref":f"refs/heads/{br}","sha":new["sha"]}),check=False)
        if rr.returncode: gh(f"repos/mhvnsnt/{repo}/git/refs/heads/{br}","-X","PATCH","--input","-",inp=json.dumps({"sha":new["sha"],"force":True}))
        pr=ghj(f"repos/mhvnsnt/{repo}/pulls","-X","POST","--input","-",inp=json.dumps({"title":"Standing rules 2026-12-16 (AGENTS.md+HANDOFF.md)","head":br,"base":branch,"body":"Owner order: correct-by-default/finish-first/ready-before-credits/2D-3D/accounts-tools registry in every repo."}))
        m=ghj(f"repos/mhvnsnt/{repo}/pulls/{pr['number']}/merge","-X","PUT","--input","-",inp=json.dumps({"merge_method":"merge"}))
        return {"repo":repo,"commit":m["sha"],"pr":pr["number"],"files":[p for p,_ in files]}
    v=ghj(f"repos/mhvnsnt/{repo}/git/ref/heads/{branch}")["object"]["sha"]
    assert v==new["sha"]
    return {"repo":repo,"commit":new["sha"],"files":[p for p,_ in files]}
if __name__=="__main__":
    repos=json.loads(pathlib.Path(sys.argv[1]).read_text()); results=[]
    for repo,branch in repos:
        try: res=do(repo,branch)
        except Exception as e: res={"repo":repo,"error":str(e)[:350]}
        print(json.dumps(res),flush=True); results.append(res)
        if "rate limit" in json.dumps(res).lower(): break
    import os; out=BASE/("broadcast-results"+os.environ.get("SHARD","")+".json")
    prev=json.loads(out.read_text()) if out.exists() else []
    out.write_text(json.dumps(prev+results,indent=1))
    print("DONE",len(results),"ok",sum(1 for r in results if 'commit' in r),"skip",sum(1 for r in results if 'skipped' in r),"fail",sum(1 for r in results if 'error' in r))
