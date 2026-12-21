import subprocess, json, urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo
HELPER=["python3","/home/hatch/workspace/custom-connectors/custom.github-api/bin/github_api.py","read","--path"]
def get(path):
    r=subprocess.run(HELPER+[path],capture_output=True,text=True,timeout=180)
    if r.returncode!=0:
        print(f"ERR {path}: {r.stderr[:300]} {r.stdout[:300]}"); return None
    try: return json.loads(r.stdout)
    except Exception as e: print(f"JSONERR {path} {e} {r.stdout[:300]}"); return None
def chi(iso):
    return datetime.fromisoformat(iso.replace("Z","+00:00")).astimezone(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %I:%M %p %Z") if iso else "-"
for repo in ["western-heart","cape-jones"]:
    for kind in ["pull-request","issue"]:
        for qword in ["cut","episode","assembly","render"]:
            q=urllib.parse.quote(f"repo:mhvnsnt/{repo} is:{kind} {qword} in:title")
            s=get(f"/search/issues?q={q}&per_page=10&sort=updated&order=desc")
            if s: print(f"{repo} {kind} title~{qword}: total={s.get('total_count')} " + " | ".join(f"#{i['number']} {i['state']} {chi(i['updated_at'])} {i['title'][:110]}" for i in s.get("items",[])[:6]))
print("\n-- code search western-heart --")
for qstr in ["repo:mhvnsnt/western-heart extension:mp4","repo:mhvnsnt/western-heart filename:cut","repo:mhvnsnt/western-heart filename:episode","repo:mhvnsnt/western-heart filename:assembly","repo:mhvnsnt/cape-jones filename:western"]:
    q=urllib.parse.quote(qstr)
    s=get(f"/search/code?q={q}&per_page=20")
    if s:
        print(qstr,"total",s.get("total_count"))
        for i in s.get("items",[])[:20]: print("  ",i["path"])
print("\n-- western-heart top level --")
c=get("/repos/mhvnsnt/western-heart/contents/")
if c: print([(x["type"],x["name"]) for x in c])
for p in ["docs/proof","production","episode","cut","renders","render"]:
    c=get(f"/repos/mhvnsnt/western-heart/contents/{p}")
    if isinstance(c,list): print(p,[(x["type"],x["name"]) for x in c][:40])
    else: print(p,"->",str(c)[:200])
print("\n-- cape-jones recent branches (pushed?) --")
b=get("/repos/mhvnsnt/cape-jones/branches?per_page=100")
if b: print("branches in first100:",len(b),[x["name"] for x in b][:20])
b=get("/repos/mhvnsnt/western-heart/branches?per_page=100")
if b: print("western branches in first100:",len(b),[x["name"] for x in b][:20])
# cape-jones commits Dec19-20 count sample: commits since
for repo in ["cape-jones","western-heart"]:
    cs=get(f"/repos/mhvnsnt/{repo}/commits?per_page=100&since=2026-12-18T00:00:00Z")
    if cs is not None: print(repo,"commits since Dec18 00Z (first100):",len(cs),"oldest in page:",chi(cs[-1]['commit']['author']['date']) if cs else "-")
