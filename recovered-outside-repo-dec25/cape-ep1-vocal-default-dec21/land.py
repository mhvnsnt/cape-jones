#!/usr/bin/env python3
"""Land EP01 default-voice vocal + pointers. Run after GitHub API rate reset.
Does not execute any repo code; git-data API only."""
import base64, glob, json, os, subprocess
ROOT = os.path.expanduser('~/workspace/cape-ep1-vocal-default-dec21')
REPO = 'mhvnsnt/cape-jones'
BASE = 'production/ep01-immortal-qombat/owner-vocal-dec20'
def gh(*a, inp=None):
    r = subprocess.run(['gh', 'api', *a], input=inp, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[:400])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path, head):
    return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
PING = ("\n\n## 2026-12-21 01:39 CST - EP01 VOICE-OVER IS HERE, DEFAULT CAPE VOICE, USE THIS\n"
"Owner: voice-over DID arrive Dec20 23:58 and WAS mixed/mastered; agents saying "
"it never made it missed owner-vocal-dec20/. New DEFAULT Cape Jones voice master "
"(Space Ghost/Batman animated dialogue chain, NOT internal monologue) landed "
"production/ep01-immortal-qombat/owner-vocal-dec20/EP01-Cape-Jones-DEFAULT-VOICE-"
"MIXED-MASTERED-starts-at-title-card.mp3 (single file) + wav parts + "
"README-USE-THIS-DEFAULT-VOICE.md + pointer production/ep01-immortal-qombat/"
"VOICE-OVER-IS-HERE.md. Vocal t=0 = title card, performed to picture, "
"107.839751s, do not trim/re-time/synthesize. -17.95 LUFS, TP -2.29. "
"NOT APPROVED pending owner ear verdict.\n")
names = ['README-USE-THIS-DEFAULT-VOICE.md',
         'EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3'] + \
        [os.path.basename(p) for p in sorted(glob.glob(ROOT + '/EP01-*.wav.part-*'))]
files = [(f'{BASE}/{n}', f'{ROOT}/{n}') for n in names]
files.append(('production/ep01-immortal-qombat/VOICE-OVER-IS-HERE.md', f'{ROOT}/VOICE-OVER-IS-HERE.md'))
for attempt in range(8):
    head = gh(f'repos/{REPO}/branches/main')['commit']['sha']
    extra = []
    for path, marker in [('AGENT_COMMS.md', 'EP01 VOICE-OVER IS HERE'),
                         ('WHERE-IS-EVERYTHING.md', 'EP01 VOICE-OVER IS HERE'),
                         ('AGENT-PING.md', 'EP01 VOICE-OVER IS HERE')]:
        try: cur = fetch(path, head)
        except Exception: continue
        new = cur if marker in cur else cur.rstrip() + PING
        local = f'{ROOT}/{path}'
        open(local, 'w').write(new)
        extra.append((path, local))
    tree_sha = gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    tree = []
    for dest, src in files + extra:
        data = open(src, 'rb').read()
        blob = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
                  inp=json.dumps({'content': base64.b64encode(data).decode(), 'encoding': 'base64'}))
        tree.append({'path': dest, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
        print(dest, len(data), flush=True)
    nt = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
            inp=json.dumps({'base_tree': tree_sha, 'tree': tree}))['sha']
    commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': 'Ep01 voice-over default Cape voice master + VOICE-OVER-IS-HERE pointers\n\nOwner Dec21 01:39 CST. NOT APPROVED pending ear verdict.',
                                'tree': nt, 'parents': [head]}))['sha']
    r = subprocess.run(['gh', 'api', f'repos/{REPO}/git/refs/heads/main', '-X', 'PATCH', '--input', '-'],
                       input=json.dumps({'sha': commit, 'force': False}), capture_output=True, text=True)
    if r.returncode == 0:
        print('LANDED', commit)
        s = fetch(f'{BASE}/README-USE-THIS-DEFAULT-VOICE.md', commit)
        assert 'USE THIS' in s
        print('READBACK OK'); break
    print('retry', r.stderr[:200])
else:
    raise SystemExit('land failed')
