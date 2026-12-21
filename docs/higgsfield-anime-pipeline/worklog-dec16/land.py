#!/usr/bin/env python3
"""Land pack (+optional extra dir) into repo main via partial-fetch plumbing. No clone of blobs."""
import os, shutil, subprocess, sys, json, pathlib
BASE = pathlib.Path.home()/"workspace/higgsfield-anime-pipeline"
PACK = BASE/"pack"
ENV = {**os.environ, "GIT_AUTHOR_NAME":"Muse (mhvnsnt agent)", "GIT_AUTHOR_EMAIL":"mhvnsnt@users.noreply.github.com",
       "GIT_COMMITTER_NAME":"Muse (mhvnsnt agent)", "GIT_COMMITTER_EMAIL":"mhvnsnt@users.noreply.github.com",
       "GIT_TERMINAL_PROMPT":"0"}
def run(cwd, *a, inp=None, check=True):
    r = subprocess.run(a, cwd=cwd, env=ENV, input=inp, capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(f"{' '.join(a)}\n{r.stdout}\n{r.stderr}")
    return r
def land(repo, cls, note, extra=None, extra_dest=None, branch="main"):
    stage = BASE/"staging"/repo
    if stage.exists(): shutil.rmtree(stage)
    stage.mkdir(parents=True)
    url = f"https://github.com/mhvnsnt/{repo}.git"
    run(stage,"git","init","-q")
    run(stage,"git","remote","add","origin",url)
    run(stage,"git","config","extensions.partialclone","origin")
    run(stage,"git","fetch","-q","--depth=1","--filter=blob:none","origin",branch)
    head = run(stage,"git","rev-parse","FETCH_HEAD").stdout.strip()
    run(stage,"git","read-tree","FETCH_HEAD")
    existing = run(stage,"git","ls-files","docs/higgsfield-anime-pipeline").stdout.strip()
    files = []  # (src_path, dest_relpath, transform)
    for p in sorted(PACK.rglob("*")):
        if p.is_file():
            files.append((p, "docs/higgsfield-anime-pipeline/"+str(p.relative_to(PACK))))
    if extra:
        for p in sorted(pathlib.Path(extra).rglob("*")):
            if p.is_file():
                files.append((p, extra_dest+"/"+str(p.relative_to(extra))))
    for src, dest in files:
        content = src.read_bytes()
        if src.name=="HEADER.md":
            content = content.replace(b"{{REPO}}",repo.encode()).replace(b"{{CLASS}}",cls.encode())
            content += f"\nClassification note (2026-12-16, from actual README/tree): {note}\n".encode()
        blob = run(stage,"git","hash-object","-w","--stdin",inp=content.decode()).stdout.strip()
        run(stage,"git","update-index","--add","--cacheinfo",f"100644,{blob},{dest}")
    tree = run(stage,"git","write-tree").stdout.strip()
    msg = f"Wire Higgsfield/Kling 4.5/Wan/Astra anime pipeline ({cls}) — 2D is 2D, 3D is 3D\n\nGenerated video = 2D-route tool; 3D shows previz/reference/inserts only, final real 3D rigs. Draft-first, no payment, no source character packs uploaded (training terms)."
    commit = run(stage,"git","commit-tree",tree,"-p",head,"-m",msg).stdout.strip()
    r = run(stage,"git","push","origin",f"{commit}:refs/heads/{branch}",check=False)
    if r.returncode: raise RuntimeError(f"push failed: {r.stdout} {r.stderr}")
    # verify on origin
    v = run(stage,"git","ls-remote","origin",f"refs/heads/{branch}").stdout.split()[0]
    assert v==commit, f"verify mismatch {v} != {commit}"
    shutil.rmtree(stage)
    return {"repo":repo,"class":cls,"commit":commit,"parent":head,"files":len(files),"preexisting_pack":bool(existing)}
if __name__=="__main__":
    targets = json.loads(pathlib.Path(sys.argv[1]).read_text())
    results=[]
    for t in targets:
        try:
            res = land(**t); print("OK",res,flush=True)
        except Exception as e:
            res={"repo":t["repo"],"error":str(e)[:500]}; print("FAIL",res,flush=True)
            if "429" in str(e) or "rate limit" in str(e).lower():
                results.append(res); break
        results.append(res)
    out = BASE/"land-results.json"
    prev = json.loads(out.read_text()) if out.exists() else []
    out.write_text(json.dumps(prev+results,indent=1))
    print(json.dumps(results,indent=1))
