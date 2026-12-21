#!/usr/bin/env python3
"""Append standing-rules block to AGENTS.md + HANDOFF.md in repos via gh API. One commit per file via contents API; skip if marker present."""
import base64, json, pathlib, subprocess, sys
BASE=pathlib.Path.home()/"workspace/higgsfield-anime-pipeline"
BLOCK=(BASE/"standing-rules-block.md").read_text()
MARK="STANDING-RULES-2026-12-16"
def gh(*a, inp=None):
    r=subprocess.run(["gh","api",*a],input=inp,capture_output=True,text=True)
    return r
def get_file(repo,path,branch):
    r=gh(f"repos/mhvnsnt/{repo}/contents/{path}?ref={branch}")
    if r.returncode: return None,None,r.stderr.strip()[:200]
    d=json.loads(r.stdout)
    if isinstance(d,list): return None,None,"is-dir"
    content=base64.b64decode(d["content"]).decode(errors="replace") if d.get("content") else ""
    return content,d["sha"],None
def put_file(repo,path,branch,content,sha):
    body={"message":f"Standing rules 2026-12-16 in {path} (correct-by-default/finish-first/ready-before-credits/2D-3D/accounts registry)","content":base64.b64encode(content.encode()).decode(),"branch":branch}
    if sha: body["sha"]=sha
    r=gh(f"repos/mhvnsnt/{repo}/contents/{path}","-X","PUT","--input","-",inp=json.dumps(body))
    if r.returncode: return None,(r.stdout+r.stderr).strip()[:300]
    return json.loads(r.stdout)["commit"]["sha"],None
def do_repo(repo,branch):
    out={"repo":repo,"branch":branch,"files":{}}
    for path,header in [("AGENTS.md","# AGENTS.md\n"),("HANDOFF.md","# HANDOFF\n\nAgent handoff for this repo. Standing rules below govern all work here.\n")]:
        content,sha,err=get_file(repo,path,branch)
        if err and "404" not in err and "Not Found" not in err:
            out["files"][path]={"error":err}; continue
        if content and MARK in content:
            out["files"][path]={"skipped":"already present"}; continue
        new=(content.rstrip()+"\n\n"+BLOCK) if content else (header+"\n"+BLOCK)
        commit,err=put_file(repo,path,branch,new,sha)
        out["files"][path]={"commit":commit} if commit else {"error":err}
    return out
if __name__=="__main__":
    repos=json.loads(pathlib.Path(sys.argv[1]).read_text())
    results=[]
    for repo,branch in repos:
        try: res=do_repo(repo,branch)
        except Exception as e: res={"repo":repo,"error":str(e)[:300]}
        print(json.dumps(res),flush=True); results.append(res)
        if any("rate limit" in json.dumps(v).lower() for v in [res]):
            print("RATE LIMIT STOP",flush=True); break
    out=BASE/"broadcast-results.json"
    prev=json.loads(out.read_text()) if out.exists() else []
    out.write_text(json.dumps(prev+results,indent=1))
