import subprocess, json, hashlib, pathlib, base64, urllib.request, concurrent.futures, time, os
ROOT = pathlib.Path.home()/"workspace/cape-spawn-walk-fix-dec19"
REPO = "mhvnsnt/cape-jones"
token = subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(method,path,data=None):
    for attempt in range(6):
        try:
            req=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{path}",method=method,
                data=json.dumps(data).encode() if data is not None else None,
                headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=180) as r: return json.load(r)
        except Exception as e:
            print("retry",method,path,attempt,e,flush=True); time.sleep(3*(attempt+1))
    raise RuntimeError(f"api failed {method} {path}")

# GLB chunks (8MB raw -> base64 text files, reassemble script included)
glb = (ROOT/"out/cape-jones-spawn-walkfix.glb").read_bytes()
sha = hashlib.sha256(glb).hexdigest()
chunks = []
for i in range(0, len(glb), 8_000_000):
    part = glb[i:i+8_000_000]
    chunks.append((f"spawn/quality/walkfix/cape-jones-spawn-walkfix.glb.chunks/part{i//8_000_000:02d}.b64",
                   base64.b64encode(part)))
manifest = {"file":"cape-jones-spawn-walkfix.glb","bytes":len(glb),"sha256":sha,
            "chunks":[c[0].split("/")[-1] for c in chunks],
            "default_clips":{"idle":"idle_default_ik","walk":"walk_default_ik"},
            "campy_option":"campy_hunched_walk (KeyF toggle, option only)"}
reassemble = '''import base64,hashlib,pathlib
here=pathlib.Path(__file__).parent
data=b"".join(base64.b64decode(p.read_bytes()) for p in sorted((here/"cape-jones-spawn-walkfix.glb.chunks").glob("part*.b64")))
out=here/"cape-jones-spawn-walkfix.glb"; out.write_bytes(data)
print(len(data),hashlib.sha256(data).hexdigest())
'''
files = [
 ("spawn/game/actor.js", ROOT/"game/actor.js"),
 ("spawn/game/walk.js", ROOT/"game/walk.js"),
 ("spawn/game/follow.js", ROOT/"game/follow.js"),
 ("docs/ENVIRONMENT-REGISTRY.md", ROOT/"ENVIRONMENT-REGISTRY.md"),
 ("spawn/quality/walkfix/REPORT.md", ROOT/"REPORT.md"),
 ("spawn/quality/walkfix/walkfix_gate.py", ROOT/"walkfix_gate.py"),
 ("spawn/quality/walkfix/foot_ik.py", ROOT/"foot_ik.py"),
 ("spawn/quality/walkfix/build_spawn_glb.py", ROOT/"build_spawn_glb.py"),
 ("spawn/quality/walkfix/spawn-walkfix-proof.mp4", ROOT/"out/spawn-walkfix-proof.mp4"),
 ("spawn/quality/walkfix/dojo-walk-ik-proof.mp4", ROOT/"out/dojo-walk-ik-proof.mp4"),
 ("spawn/quality/walkfix/dojo-walk-ik-contact.png", ROOT/"out/dojo-walk-ik-contact.png"),
 ("spawn/quality/walkfix/foot_ik_report.json", ROOT/"out/foot_ik_report.json"),
]
entries = {}
def blob(item):
    path, data = item
    b = api("POST","git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    entries[path] = {"path":path,"mode":"100644","type":"blob","sha":b["sha"]}
    print("blob",path,len(data),flush=True)
items = [(p, pathlib.Path(f).read_bytes()) for p,f in files] + chunks + [
    ("spawn/quality/walkfix/manifest.json", json.dumps(manifest,indent=1).encode()),
    ("spawn/quality/walkfix/reassemble.py", reassemble.encode()),
]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    list(ex.map(blob, items))
for attempt in range(5):
    main = api("GET","git/ref/heads/main"); base = main["object"]["sha"]
    base_commit = api("GET",f"git/commits/{base}")
    tree = api("POST","git/trees",{"base_tree":base_commit["tree"]["sha"],"tree":list(entries.values())})
    msg = ("Spawn walk fix: unhunched default walk/idle + foot IK, campy hunched option only\n\n"
           "Owner Dec 19: grade proof still hunched campy. Actor defaults to idle_default_ik/walk_default_ik "
           "(upright, arms down, stance foot flat, grounded, weight shift); campy_hunched_walk selectable KeyF only. "
           "Walkfix GLB chunks+manifest, dojo proof, environment registry (all arenas/environments), gate.")
    commit = api("POST","git/commits",{"message":msg,"tree":tree["sha"],"parents":[base]})
    try:
        api("PATCH","git/refs/heads/main",{"sha":commit["sha"],"force":False})
        print("LANDED",commit["sha"][:10],"base",base[:10],"files",len(entries)); break
    except Exception as e:
        print("ref moved retry",attempt,e,flush=True)
else:
    raise RuntimeError("land failed")
