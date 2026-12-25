import subprocess, json, re, os
def gh(path):
    r=subprocess.run(["gh","api",path],capture_output=True,text=True)
    if r.returncode!=0:
        print("ERR",path,r.stderr[:300]); return None
    return json.loads(r.stdout)
strong=re.compile(r'(portal|qombat|kombat|immortal|wormhole)',re.I)
vid=re.compile(r'\.(mp4|mov|webm|mkv)(\.part-?\d+)?$',re.I)
# video candidates: strong kw, or (cape and pantera), or ep01/ep1 with cape/pantera/arena, or tv+cape
def is_cand(p):
    if not vid.search(p): return False
    low=p.lower()
    if strong.search(p): return True
    if 'cape' in low and 'pantera' in low: return True
    if ('ep01' in low or 'ep1' in low or 'episode' in low) and ('cape' in low or 'pantera' in low or 'arena' in low): return True
    if 'cape' in low and re.search(r'(^|[_/-])tv([_/-]|\.)',low): return True
    if 'pantera' in low and 'arena' in low: return True
    return False
for repo in ["cape-jones","western-heart"]:
    root=gh(f"repos/mhvnsnt/{repo}/git/trees/main")
    print(f"\n### {repo} top-level {len(root['tree'])}")
    for e in root['tree']:
        if e['type']!='tree': 
            if is_cand(e['path']): print("ROOTFILE",e['path'],e.get('size'))
            continue
        d=gh(f"repos/mhvnsnt/{repo}/git/trees/{e['sha']}?recursive=1")
        if not d: continue
        hits=[(e['path']+'/'+t['path'],t.get('size')) for t in d['tree'] if t['type']=='blob' and is_cand(e['path']+'/'+t['path'])]
        # also strong-kw docs
        docs=[(e['path']+'/'+t['path'],t.get('size')) for t in d['tree'] if t['type']=='blob' and strong.search(t['path']) and re.search(r'\.(md|txt|json|py|mjs)$',t['path'],re.I)]
        print(f"-- {repo}/{e['path']} entries={len(d['tree'])} truncated={d.get('truncated')} vidCand={len(hits)} strongDocs={len(docs)}")
        for p,s in sorted(hits): print(f"   VID {p} {s}")
        for p,s in sorted(docs): print(f"   DOC {p} {s}")
