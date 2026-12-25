#!/usr/bin/env python3
"""Land Sable neck fix + dance library + cut scene + approval registry to
mhvnsnt/cape-jones main via gh git-data API. Non-force, retries if main moved."""
import base64, json, os, subprocess, sys

GOLD = os.path.expanduser('~/workspace/cape-dancers-golden-dec19')
ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = 'mhvnsnt/cape-jones'
BASE = 'production/cold-open-pensive-window/rigs-golden'

files = [
    # Sable neck/head seated to Velvet/Roxie standard
    (f'{BASE}/sable/rig.py', f'{GOLD}/sable/rig.py'),
    (f'{BASE}/roxie/rig.py', f'{GOLD}/roxie/rig.py'),
    (f'{BASE}/sable/sable-rig-spec.json', f'{GOLD}/sable/sable-rig-spec.json'),
    (f'{BASE}/sable/neutral-assembly.png', f'{GOLD}/sable/neutral-assembly.png'),
    (f'{BASE}/sable/neutral-on-white.png', f'{GOLD}/sable/neutral-on-white.png'),
    (f'{BASE}/sable/gate-output.txt', f'{GOLD}/sable/gate-output.txt'),
    # dance library + cut scene
    (f'{BASE}/dance-library/README.md', f'{ROOT}/README.md'),
    (f'{BASE}/dance-library/dances.py', f'{ROOT}/dances.py'),
    (f'{BASE}/dance-library/scene.py', f'{ROOT}/scene.py'),
    (f'{BASE}/dance-library/dance-cutscene.mp4', f'{ROOT}/dance-cutscene.mp4'),
    (f'{BASE}/dance-library/cutscene-contact-sheet.png', f'{ROOT}/cutscene-contact-sheet.png'),
    (f'{BASE}/dance-library/test-frame.png', f'{ROOT}/test-frame.png'),
    # approval registry: Velvet + Roxie approved perfect, dance statuses
    ('docs/APPROVAL-REGISTRY.md', f'{ROOT}/APPROVAL-REGISTRY.md'),
]

def gh(*args, inp=None):
    r = subprocess.run(['gh', 'api', *args], input=inp, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'gh api {args} failed: {r.stderr[:500]}')
    return json.loads(r.stdout) if r.stdout.strip() else {}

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
    msg = ('Sable neck/head seated to Velvet/Roxie standard + dance library + '
           'dance cut scene (Jones seated, original V1/V2 dance, upgraded club)\n\n'
           'Owner Dec 19 05:00-05:03 CST: Velvet perfect standard, Roxie perfect, '
           'only Sable neck/head fix; keep V1/V2 movements, save all dances named '
           'in library with approval status; cut scene Jones seated watching, '
           'room/post upgraded.')
    commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': msg, 'tree': new_tree, 'parents': [head]}))['sha']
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
for chk_path in (f'{BASE}/sable/sable-rig-spec.json',
                 f'{BASE}/dance-library/dance-cutscene.mp4',
                 'docs/APPROVAL-REGISTRY.md'):
    chk = gh(f'repos/{REPO}/contents/{chk_path}?ref=main')
    print('verified file on main:', chk['path'], chk['sha'][:12], chk['size'])
