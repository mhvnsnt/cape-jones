import subprocess, json, re, urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo
HELPER=["python3","/home/hatch/workspace/custom-connectors/custom.github-api/bin/github_api.py","read","--path"]
def get(path):
    r=subprocess.run(HELPER+[path],capture_output=True,text=True,timeout=180)
    if r.returncode!=0:
        print(f"ERR {path}: {r.stderr[:400]} {r.stdout[:400]}"); return None
    try: return json.loads(r.stdout)
    except Exception as e: print(f"JSONERR {path} {e} {r.stdout[:400]}"); return None
def chi(iso):
    if not iso: return "-"
    return datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %I:%M %p %Z")

KW=re.compile(r'(cut|episode|assembly|render|\.mp4$|\.mov$|\.mp4\.part|edit)',re.I)
for repo in ["western-heart","cape-jones"]:
    print(f"\n===== TREE {repo} =====")
    t=get(f"/repos/mhvnsnt/{repo}/git/trees/main?recursive=1")
    if t:
        tree=t.get("tree",[]); print(f"entries={len(tree)} truncated={t.get('truncated')}")
        blobs=[x for x in tree if x.get("type")=="blob"]
        print(f"blobs={len(blobs)}")
        for label,pat in [("mp4/mov",r'\.(mp4|mov)($|\.part)'),("cut in path",r'cut'),("episode",r'episode'),("assembly",r'assembly'),("western",r'western')]:
            hits=[b for b in blobs if re.search(pat,b["path"],re.I)]
            print(f"-- {label}: {len(hits)}")
            for b in hits[:60]: print(f"   {b.get('size')} {b['path']}")
        # top-level dirs
        from collections import Counter
        print("top dirs:", Counter(b["path"].split("/")[0] for b in blobs).most_common(25))

for repo in ["western-heart","cape-jones"]:
    for qword in ["cut","episode","assembly"]:
        q=urllib.parse.quote(f"repo:mhvnsnt/{repo} {qword}")
        print(f"\n===== SEARCH issues/PRs {repo} {qword} =====")
        s=get(f"/search/issues?q={q}&per_page=15&sort=updated&order=desc")
        if s:
            print("total",s.get("total_count"))
            for i in s.get("items",[]): print(f" #{i['number']} {i['state']} upd {chi(i['updated_at'])} {'PR' if 'pull_request' in i else 'issue'} :: {i['title'][:200]}")
    for qword in ["cut","episode"]:
        q=urllib.parse.quote(f"repo:mhvnsnt/{repo} {qword}")
        print(f"\n===== SEARCH commits {repo} {qword} =====")
        s=get(f"/search/commits?q={q}&per_page=15&sort=committer-date&order=desc")
        if s:
            print("total",s.get("total_count"))
            for i in s.get("items",[]): print(f" {i['sha'][:8]} {chi(i['commit']['author']['date'])} :: {i['commit']['message'].splitlines()[0][:200]}")
