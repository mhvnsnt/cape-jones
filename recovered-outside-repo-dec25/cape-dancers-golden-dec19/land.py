#!/usr/bin/env python3
"""Land Roxie + Sable golden rigs + trio dance to mhvnsnt/cape-jones main
via gh git-data API. Non-force; re-reads main head, retries if moved."""
import base64, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = 'mhvnsnt/cape-jones'
BASE = 'production/cold-open-pensive-window/rigs-golden'

def gh(*args, inp=None):
    r = subprocess.run(['gh', 'api', *args], input=inp, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'gh api {args} failed: {r.stderr[:500]}')
    return json.loads(r.stdout) if r.stdout.strip() else {}

files = []
for char in ('roxie', 'sable'):
    for name in ['README.md', 'extract.py', 'rig.py', 'gate.py',
                 f'{char}-rig-spec.json', 'extract-meta.json', 'gate-output.txt',
                 'neutral-assembly.png', 'neutral-on-white.png']:
        files.append((f'{BASE}/{char}/{name}', f'{ROOT}/{char}/{name}'))
    for name in sorted(os.listdir(f'{ROOT}/{char}/parts')):
        files.append((f'{BASE}/{char}/parts/{name}', f'{ROOT}/{char}/parts/{name}'))
for name in ['README.md', 'dance.py', 'dance-contact-sheet.png', 'all-three-dance.mp4']:
    files.append((f'{BASE}/dance/{name}', f'{ROOT}/dance/{name}'))

for attempt in range(4):
    head = gh(f'repos/{REPO}/branches/main')['commit']['sha']
    base_tree = gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    tree = []
    for dest, src in files:
        data = open(src, 'rb').read()
        blob = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
                  inp=json.dumps({'content': base64.b64encode(data).decode(), 'encoding': 'base64'}))
        tree.append({'path': dest, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
        print('blob', dest, len(data))
    new_tree = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
                  inp=json.dumps({'base_tree': base_tree, 'tree': tree}))['sha']
    commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': 'Roxie + Sable golden rigs (gate PASS) + all-three dance proof',
                                'tree': new_tree, 'parents': [head]}))['sha']
    r = subprocess.run(['gh', 'api', f'repos/{REPO}/git/refs/heads/main', '-X', 'PATCH',
                        '--input', '-'], input=json.dumps({'sha': commit, 'force': False}),
                       capture_output=True, text=True)
    if r.returncode == 0:
        print('LANDED', commit, 'parent', head)
        break
    print('ref update failed (main moved?), retry', r.stderr[:300])
else:
    sys.exit('could not land after retries')
now = gh(f'repos/{REPO}/branches/main')['commit']['sha']
print('origin/main now', now)
for chk_path in (f'{BASE}/roxie/roxie-rig-spec.json', f'{BASE}/sable/sable-rig-spec.json',
                 f'{BASE}/dance/all-three-dance.mp4'):
    chk = gh(f'repos/{REPO}/contents/{chk_path}?ref=main')
    print('verified file on main:', chk['path'], chk['sha'][:12], chk['size'])
