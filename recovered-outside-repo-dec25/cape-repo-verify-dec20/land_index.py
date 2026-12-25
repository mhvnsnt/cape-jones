import subprocess, json, base64, sys
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args, input=inp, capture_output=True, text=True)
    if r.returncode!=0: raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout) if r.stdout.strip() else {}
content=open('/home/hatch/workspace/cape-repo-verify-dec20/WHERE-IS-EVERYTHING.md','rb').read()
blob=gh(["repos/mhvnsnt/cape-jones/git/blobs","-X","POST","--input","-"],
        json.dumps({"content":base64.b64encode(content).decode(),"encoding":"base64"}))
for attempt in range(6):
    head=gh(["repos/mhvnsnt/cape-jones/branches/main"])["commit"]["sha"]
    tree=gh(["repos/mhvnsnt/cape-jones/git/trees","-X","POST","--input","-"],
        json.dumps({"base_tree":head,"tree":[{"path":"WHERE-IS-EVERYTHING.md","mode":"100644","type":"blob","sha":blob["sha"]}]}))
    commit=gh(["repos/mhvnsnt/cape-jones/git/commits","-X","POST","--input","-"],
        json.dumps({"message":"WHERE-IS-EVERYTHING index: verified exact paths/commits for cold open, Immortal Qombat, Jerome/BROTHERMAN/AfroBeatz rigs, cuts/scenes on main\n\nOwner Dec 20 12:43 CST: agents cannot find work in repo. Verified every named path on origin/main via contents/commits API; work is present, findability failed via truncated tree (53,973 entries), chunked .part videos, Qombat naming, scattered folders. Index lists exact paths, status, last-touch commits, chunk reassembly, and honest missing list (build_scene_v6.py builder, intro v5 in flight).",
                    "tree":tree["sha"],"parents":[head]}))
    try:
        gh(["repos/mhvnsnt/cape-jones/git/refs/heads/main","-X","PATCH","--input","-"],
           json.dumps({"sha":commit["sha"],"force":False}))
        print("LANDED",commit["sha"],"parent",head); sys.exit(0)
    except RuntimeError as e:
        print("retry",attempt,e)
print("FAILED"); sys.exit(1)
