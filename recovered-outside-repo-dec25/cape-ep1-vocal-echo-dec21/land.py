#!/usr/bin/env python3
"""Land EP01 echo vocal pack + agent pings to cape-jones main, one commit."""
import base64, json, pathlib, subprocess, urllib.request

HERE = pathlib.Path(__file__).parent
REPO = "mhvnsnt/cape-jones"
TOKEN = subprocess.check_output(["gh", "auth", "token"]).decode().strip()
BASE = "production/ep01-immortal-qombat/owner-vocal-echo-dec21"
NAME = "EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card"

def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/{path}",
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {TOKEN}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def blob(data: bytes):
    return api("POST", "git/blobs",
               {"content": base64.b64encode(data).decode(),
                "encoding": "base64"})["sha"]

PING = """
## EP01 ECHO VOCAL LANDED (Dec 21 09:50 CST owner order)
Echo vocal + mixing/mastering IS in the repo now:
`production/ep01-immortal-qombat/owner-vocal-echo-dec21/`
Single-file mp3 `EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.mp3`
sha256 415f27ff...e6b830, wav chunked .part-00..02 sha256
84ef5165...b1836, 110.84s (107.84s speech + 3s echo tail).
Dry default voice until episode 2:02 = vocal t=95.0s, echo send
ramps in there and runs to the end. Vocal t=0 = title card fade
27.0s, no trim/re-time. Attach: `attach_echo_vocal.py` in the
pack, pre-VO picture/audio only, duck 0.35. For V19/V20 this
replaces the dry default master in owner-vocal-v18-dec21.
NOT APPROVED pending owner ear verdict.
"""

VERBATIM = """# Verbatim log — EP01 echo vocal (Dec 21, 2026)

Owner Dec 21 09:50:12 CST (Cape Jones spawn games and repos chat):
"Also the Echo vocal or whatever and the mixing and mastering on
that that needs to get landed."

Context same morning: owner Dec 21 03:11 CST asked whether the
echo vocal (echo starts around 2:02, goes to the end, vocal chain)
had been pushed by the other agents or never made the repo.
Audit in fight-upgrade-dec21: it had never landed. This pack
rebuilds it from the landed default-voice master and lands it
findable in production/ep01-immortal-qombat/owner-vocal-echo-dec21/.
"""

files = {
    f"{BASE}/README-ECHO-VOCAL-IS-HERE.md": (HERE / "README-ECHO-VOCAL-IS-HERE.md").read_bytes(),
    f"{BASE}/attach_echo_vocal.py": (HERE / "attach_echo_vocal.py").read_bytes(),
    f"{BASE}/{NAME}.mp3": (HERE / f"{NAME}.mp3").read_bytes(),
    f"{BASE}/proof/echo-excerpt-vocal88s-to-end-echo-enters-at-7s.mp3":
        (HERE / "proof/echo-excerpt-vocal88s-to-end-echo-enters-at-7s.mp3").read_bytes(),
    f"{BASE}/proof/echo-waveform-red-line-95s.png":
        (HERE / "proof/echo-waveform-red-line-95s.png").read_bytes(),
    "docs/verbatim-log/cape-jones-ep01-echo-vocal-dec21-0950.md": VERBATIM.encode(),
}
for i in range(3):
    files[f"{BASE}/{NAME}.wav.part-0{i}"] = (HERE / f"{NAME}.wav.part-0{i}").read_bytes()

for name in ["AGENT_COMMS.md", "WHERE-IS-EVERYTHING.md", "AGENT-PING.md"]:
    try:
        cur = api("GET", f"contents/{name}?ref=main")
        text = base64.b64decode(cur["content"]).decode()
    except Exception:
        text = f"# {name}\n"
    if "owner-vocal-echo-dec21" not in text:
        files[name] = (text.rstrip() + "\n" + PING).encode()

for attempt in range(3):
    ref = api("GET", "git/ref/heads/main")
    head = ref["object"]["sha"]
    base_tree = api("GET", f"git/commits/{head}")["tree"]["sha"]
    tree = [{"path": p, "mode": "100644", "type": "blob", "sha": blob(d)}
            for p, d in files.items()]
    new_tree = api("POST", "git/trees",
                   {"base_tree": base_tree, "tree": tree})["sha"]
    commit = api("POST", "git/commits", {
        "message": "EP01 echo vocal landed: echo from 2:02 mixed/mastered + attach + agent ping",
        "tree": new_tree, "parents": [head]})["sha"]
    try:
        api("PATCH", "git/refs/heads/main", {"sha": commit, "force": False})
        print("landed", commit)
        break
    except Exception as e:
        print("retry", attempt, e)
else:
    raise SystemExit("landing failed after retries")

# read-back verify
for p in [f"{BASE}/README-ECHO-VOCAL-IS-HERE.md", f"{BASE}/{NAME}.mp3",
          f"{BASE}/{NAME}.wav.part-02"]:
    got = api("GET", f"contents/{p}?ref=main")
    print("readback", p, got["size"], got["sha"][:12])
print("main head now", api("GET", "git/ref/heads/main")["object"]["sha"])
