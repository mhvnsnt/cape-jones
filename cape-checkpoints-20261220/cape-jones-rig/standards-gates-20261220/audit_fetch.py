import subprocess, json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
HELPER=["python3","/home/hatch/workspace/custom-connectors/custom.github-api/bin/github_api.py","read","--path"]
def get(path):
    r=subprocess.run(HELPER+[path],capture_output=True,text=True,timeout=120)
    if r.returncode!=0:
        print(f"ERR {path}: {r.stderr[:500]} {r.stdout[:500]}"); return None
    try: return json.loads(r.stdout)
    except Exception as e: print(f"JSONERR {path} {e} {r.stdout[:500]}"); return None
def chi(iso):
    if not iso: return "-"
    dt=datetime.fromisoformat(iso.replace("Z","+00:00"))
    return dt.astimezone(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %I:%M %p %Z")
for repo in ["cape-jones","western-heart"]:
    print(f"\n===== {repo} =====")
    info=get(f"/repos/mhvnsnt/{repo}")
    if info: print(f"repo: private={info.get('private')} pushed_at={info.get('pushed_at')} ({chi(info.get('pushed_at'))}) updated_at={info.get('updated_at')} default={info.get('default_branch')} size_kb={info.get('size')} open_issues_count={info.get('open_issues_count')}")
    main=get(f"/repos/mhvnsnt/{repo}/commits/main")
    if main:
        c=main["commit"]; print(f"MAIN {main['sha'][:12]} {main['sha']} date={c['author']['date']} chi={chi(c['author']['date'])} author={c['author']['name']} login={(main.get('author') or {}).get('login')} msg={c['message'].splitlines()[0][:300]}")
        print(" main files:", [(f['filename'],f['status']) for f in main.get('files',[])][:30], "nfiles",len(main.get('files',[])))
    commits=get(f"/repos/mhvnsnt/{repo}/commits?per_page=10")
    if commits:
        print("-- last 10 commits on main --")
        for cm in commits:
            print(f" {cm['sha'][:8]} {chi(cm['commit']['author']['date'])} {cm['commit']['author']['name']} :: {cm['commit']['message'].splitlines()[0][:220]}")
        print("-- files in last 5 commits --")
        for cm in commits[:5]:
            d=get(f"/repos/mhvnsnt/{repo}/commits/{cm['sha']}")
            if d:
                print(f" {cm['sha'][:8]} {chi(cm['commit']['author']['date'])} files={len(d.get('files',[]))} stats={d.get('stats')}")
                for f in d.get('files',[])[:40]: print(f"    {f['status']} {f['filename']}")
    closed=get(f"/repos/mhvnsnt/{repo}/pulls?state=closed&per_page=50&sort=updated&direction=desc")
    if closed is not None:
        merged=[p for p in closed if p.get('merged_at')]
        merged.sort(key=lambda p:p['merged_at'],reverse=True)
        print(f"-- merged PRs (from 50 most recently updated closed; merged={len(merged)}) last 10 by merged_at --")
        for p in merged[:10]: print(f" #{p['number']} merged {chi(p['merged_at'])} created {chi(p['created_at'])} by {p['user']['login']} :: {p['title'][:220]}")
        unmerged=[p for p in closed if not p.get('merged_at')]
        print(f" closed-unmerged in that 50: {len(unmerged)}", [(p['number'],p['title'][:80]) for p in unmerged[:5]])
    openprs=get(f"/repos/mhvnsnt/{repo}/pulls?state=open&per_page=100&sort=created&direction=desc")
    if openprs is not None:
        now=datetime.now(timezone.utc)
        print(f"-- open PRs: {len(openprs)} --")
        for p in openprs:
            created=datetime.fromisoformat(p['created_at'].replace("Z","+00:00")); age=(now-created).days
            print(f" #{p['number']} age={age}d created {chi(p['created_at'])} updated {chi(p['updated_at'])} draft={p.get('draft')} by {p['user']['login']} head={p['head']['ref']} :: {p['title'][:220]}")
    issues=get(f"/repos/mhvnsnt/{repo}/issues?state=open&per_page=50&sort=updated&direction=desc")
    if issues is not None:
        real=[i for i in issues if 'pull_request' not in i]
        print(f"-- open issues (non-PR, in first 50): {len(real)} --")
        for i in real[:15]: print(f" #{i['number']} updated {chi(i['updated_at'])} :: {i['title'][:200]}")
