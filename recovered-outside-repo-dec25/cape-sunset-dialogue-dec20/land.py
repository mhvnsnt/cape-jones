import base64, json, subprocess, urllib.request, urllib.error, sys
token=subprocess.check_output(["gh","auth","token"],text=True).strip()
H={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json"}
API="https://api.github.com/repos/mhvnsnt/cape-jones"
def req(method,path,data=None):
    r=urllib.request.Request(API+path,method=method,headers=H,data=json.dumps(data).encode() if data is not None else None)
    try:
        with urllib.request.urlopen(r,timeout=180) as resp: return resp.status,json.load(resp)
    except urllib.error.HTTPError as e:
        return e.code,json.loads(e.read() or b"{}")
def blob(path):
    content=base64.b64encode(open(path,"rb").read()).decode()
    s,d=req("POST","/git/blobs",{"content":content,"encoding":"base64"})
    assert s==201,(path,s,d); return d["sha"]
base="/home/hatch/workspace/cape-sunset-dialogue-dec20/stage"
files={
 "sunset-punch-improved-20261220/dialogue/Sunset-Punch-Dialogue.wav":"/home/hatch/workspace/user/files/sunset_punch_Cape_Jones_dialogue_17_eb7u.wav",
 "sunset-punch-improved-20261220/dialogue/README.md":f"{base}/README.md",
 "sunset-punch-improved-20261220/dialogue/manifest.json":f"{base}/manifest.json",
 "sunset-punch-improved-20261220/dialogue/transcript.txt":f"{base}/transcript.txt",
 "sunset-punch-improved-20261220/dialogue/transcript.srt":f"{base}/transcript.srt",
 "sunset-punch-improved-20261220/dialogue/transcript.json":f"{base}/transcript.json",
}
blobs={}
for rp,lp in files.items():
    blobs[rp]=blob(lp); print("blob",rp,blobs[rp],flush=True)
PING="""
## 2026-12-20 13:04 CST - PING: Sunset Punch Dialogue landed, attach to video
Owner supplied Sunset Punch dialogue wav and directed: label it
**Sunset Punch Dialogue**, land in repo main so the agent with the
Sunset Punch directives can grab it and attach it to the video at
the start. Landed exact unmodified file:
`sunset-punch-improved-20261220/dialogue/Sunset-Punch-Dialogue.wav`
(18,966,528 B, 107.52s, sha256
ca0f38567d3f88be87b460fb34dc01eb8d2cd2360527197f181ffcbc44a0540a)
with README/manifest/ASR transcript in the same dialogue/ folder.
Attaching agent: target
`sunset-punch-improved-20261220/sunset-punch-improved-rigs-20261220.mp4`
(90s, dialogue blank); dialogue is longer (107.52s, speech
1.84-104.61s), align/trim per directives, normalize mix from
-25.16 LUFS to about -14, master untouched. Context: single-voice
Cape Jones day-recap monologue ending wrist-rocket malfunction;
no response lines to unsaid things (voice context law).
"""
ROW="| Sunset Punch Dialogue (owner wav 107.52s + manifest/ASR transcript, attach pending) | `sunset-punch-improved-20261220/dialogue/` | landed for attach | see dialogue/manifest.json |\n"
SUNSET_ADD="""
## Dialogue (2026-12-20 13:04 CST)
Owner dialogue landed in `dialogue/` labelled **Sunset Punch
Dialogue**: exact wav + manifest + ASR transcript. Attaching agent
grabs it from main and attaches to the improved cut per directives
(107.52s dialogue vs 90s cut, align/trim, normalize to about
-14 LUFS). See `dialogue/README.md`.
"""
for attempt in range(6):
    s,ref=req("GET","/git/ref/heads/main"); main=ref["object"]["sha"]
    s,commit=req("GET",f"/git/commits/{main}"); tree=commit["tree"]["sha"]
    entries=[{"path":p,"mode":"100644","type":"blob","sha":b} for p,b in blobs.items()]
    # fresh docs at main
    for doc,transform in [
        ("AGENT_COMMS.md", lambda c: c if "Sunset Punch Dialogue landed" in c else c.rstrip()+"\n"+PING),
        ("WHERE-IS-EVERYTHING.md", lambda c: c if "dialogue/" in c and "Sunset Punch Dialogue" in c else c.replace("| Sunset Punch improved rigs/cards (90s mp4, CJ-01..30 cards) | `sunset-punch-improved-20261220/` | pending verdict | `d78ab1d2754e` |\n","| Sunset Punch improved rigs/cards (90s mp4, CJ-01..30 cards) | `sunset-punch-improved-20261220/` | pending verdict | `d78ab1d2754e` |\n"+ROW)),
        ("sunset-punch-improved-20261220/README-20261220.md", lambda c: c if "Sunset Punch\nDialogue" in c or "dialogue/" in c else c.rstrip()+"\n"+SUNSET_ADD),
    ]:
        s,d=req("GET",f"/contents/{doc}?ref={main}")
        assert s==200,(doc,s)
        cur=base64.b64decode(d["content"]).decode()
        new=transform(cur)
        if new!=cur:
            s2,d2=req("POST","/git/blobs",{"content":new,"encoding":"utf-8"})
            assert s2==201,(doc,s2,d2)
            entries.append({"path":doc,"mode":"100644","type":"blob","sha":d2["sha"]})
            print("update",doc,flush=True)
        else:
            print("already",doc,flush=True)
    s,d=req("POST","/git/trees",{"base_tree":tree,"tree":entries}); assert s==201,(s,d)
    msg="Sunset Punch Dialogue: owner wav + manifest/transcript, ping attaching agent\n\nLabelled Sunset Punch Dialogue per owner 2026-12-20 13:04 CST.\nExact unmodified wav (107.52s, sha256 ca0f3856...a0540a) in\nsunset-punch-improved-20261220/dialogue/ for the Sunset Punch\nagent to grab from main and attach to the improved cut."
    s,d=req("POST","/git/commits",{"message":msg,"tree":d["sha"],"parents":[main]}); assert s==201,(s,d)
    new_commit=d["sha"]
    s,d=req("PATCH","/git/refs/heads/main",{"sha":new_commit,"force":False})
    print("attempt",attempt,"main was",main,"commit",new_commit,"ref",s,flush=True)
    if s==200:
        print("LANDED",new_commit); sys.exit(0)
print("FAILED ref update"); sys.exit(1)
