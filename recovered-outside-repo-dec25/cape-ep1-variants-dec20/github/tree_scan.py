import subprocess, json, re, sys, os
repos=["TRIPPEDD-Animation-Studio","m-spawn","God-molecule-production-stage","wizard-gang-storage","God-Molecule-Show-Studio","TRIPPEDD-Production-studios-","Bannon-game","western-heart","cape-jones","mystery-coast-ghosted","Goodville-Show"]
kw=re.compile(r'(cape|pantera|portal|kombat|qombat|immortal|transform|arena|episode|ep0?1|tv[_-]|[_-]tv|television|western.?heart|fight)',re.I)
vid=re.compile(r'\.(mp4|mov|webm|mkv|avi)(\.part-\d+)?$',re.I)
out=open(os.path.expanduser("~/workspace/cape-ep1-variants-dec20/github/tree_scan.txt"),"w")
def gh(path):
    r=subprocess.run(["gh","api",path],capture_output=True,text=True)
    if r.returncode!=0:
        print("ERR",path,r.stderr[:300]); return None
    return json.loads(r.stdout)
for repo in repos:
    d=gh(f"repos/mhvnsnt/{repo}/git/trees/main?recursive=1")
    if not d: continue
    tree=d.get("tree",[])
    print(f"\n== {repo} entries={len(tree)} truncated={d.get('truncated')}")
    out.write(f"\n== {repo} entries={len(tree)} truncated={d.get('truncated')}\n")
    hits=[]
    for e in tree:
        p=e["path"]
        if vid.search(p) and kw.search(p):
            hits.append((p,e.get("size")))
        elif kw.search(p) and re.search(r'\.(md|txt|json)$',p,re.I) and re.search(r'(portal|kombat|qombat|immortal|transform|tv)',p,re.I):
            hits.append((p,e.get("size")))
    # collapse .part-*
    collapsed={}
    for p,s in hits:
        base=re.sub(r'\.part-\d+$','',p)
        collapsed.setdefault(base,[]).append((p,s))
    for base,parts in sorted(collapsed.items()):
        total=sum(s or 0 for _,s in parts)
        line=f"{repo} {base} parts={len(parts)} totalBytes={total}"
        print(line); out.write(line+"\n")
    if not collapsed:
        print("(no kw video hits in returned tree)"); out.write("(no kw video hits)\n")
out.close()
