import json, sys, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect")
def get(path):
    req=urllib.request.Request("https://api.github.com"+path)
    req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28"); req.add_header("User-Agent","Muse-GitHub-Api")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as r: return json.loads(r.read().decode())
    except Exception as e: return {"_error":str(e)}
targets=["m-heavensent-music","cape-jones","XXXSL-assets","Bannon-game","chimera-save-garage","blend-physics-playground","so-real","God-Molecule-Show-Studio","God-molecule-production-stage","XXXSL-play","m-spawn","physics-playground-pwa","TRIPPEDD-Production-studios-","M-Endorphin","SMOKE-MIRROR-S-","chimera-windows-probe","chimera-female-models","Physics-sandbox-playground-","XXXSL-models","dream-girl","XXXSL","western-heart","Mochiichao-Diamond-Version-2d-fresh-start","Bannon","Bannon-play","agent-ops","dress-to-impress-gta"]
out={}
for name in targets:
    full=f"mhvnsnt/{name}"
    repo=get(f"/repos/{full}")
    commits=get(f"/repos/{full}/commits?per_page=5")
    prs=get(f"/repos/{full}/pulls?state=open&per_page=100")
    out[name]={
      "full_name":full,"private":repo.get("private"),"description":repo.get("description"),"pushed_at":repo.get("pushed_at"),"default_branch":repo.get("default_branch"),"open_issues":repo.get("open_issues_count"),"size_kb":repo.get("size"),"language":repo.get("language"),"html_url":repo.get("html_url"),
      "commits":[{"sha":c["sha"][:8],"date":c["commit"]["committer"]["date"],"msg":c["commit"]["message"].split("\n")[0][:200]} for c in commits] if isinstance(commits,list) else commits,
      "open_prs":[{"number":p["number"],"title":p["title"][:160],"updated":p["updated_at"]} for p in prs] if isinstance(prs,list) else prs,
    }
    print(name, repo.get("pushed_at"), "PRs", len(out[name]["open_prs"]) if isinstance(prs,list) else prs, out[name]["commits"][0]["msg"] if isinstance(commits,list) and commits else commits, flush=True)
json.dump(out,open("/home/hatch/workspace/repo-inventory/recent-repos-20261220.json","w"),indent=2)
