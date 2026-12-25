#!/usr/bin/env python3
"""Land Chowder masking fix to cape-jones main, no-tap git-data API route.
Owner Dec20 15:56 CST: patterns/masking behind/within clothing only,
never covering rig/body parts."""
import base64, json, os, subprocess
ROOT = os.path.expanduser('~/workspace/cape-dancers-chowder-mask-dec20')
REPO = 'mhvnsnt/cape-jones'
W = 'production/dancers-side-stories/wardrobe'
G = 'production/cold-open-pensive-window/rigs-golden'
files = [
 (f'{G}/velvet/rig.py', f'{ROOT}/rigs/velvet/rig.py'),
 (f'{G}/roxie/rig.py', f'{ROOT}/rigs/roxie/rig.py'),
 (f'{G}/sable/rig.py', f'{ROOT}/rigs/sable/rig.py'),
 (f'{W}/wardrobe.py', f'{ROOT}/wardrobe/wardrobe.py'),
 (f'{W}/proof_build.py', f'{ROOT}/wardrobe/proof_build.py'),
 (f'{W}/proof_mask.py', f'{ROOT}/wardrobe/proof_mask.py'),
 (f'{W}/README.md', f'{ROOT}/wardrobe/README.md'),
 (f'{W}/proof/gate-mask.json', f'{ROOT}/wardrobe/proof/gate-mask.json'),
 (f'{W}/proof/mask-before-after.jpg', f'{ROOT}/wardrobe/proof/mask-before-after.jpg'),
 (f'{W}/proof/dancers-chowder-mask-fixed.mp4', f'{ROOT}/wardrobe/proof/dancers-chowder-mask-fixed.mp4'),
]
# regenerated trope proof, only if present
for name in ('gate.json', 'wardrobe-contact.jpg', 'scene-beats.jpg',
             'velvet-roxie-sable-wardrobe-trope.mp4'):
    src = f'{ROOT}/wardrobe/proof/{name}'
    if os.path.exists(src):
        files.append((f'{W}/proof/{name}', src))

def gh(*a, inp=None):
    r = subprocess.run(['gh', 'api', *a], input=inp, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout) if r.stdout.strip() else {}

def fetch(path, head):
    return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()

for attempt in range(6):
    head = gh(f'repos/{REPO}/branches/main')['commit']['sha']
    comms = fetch('AGENT_COMMS.md', head)
    ping = ("\n\n## 2026-12-20 15:56 CST - Chowder masking within clothing only\n"
     "Owner: patterns/masking has to be behind/within their clothing like Chowder, not covering "
     "their rig/body parts. Root cause: outfit mask was union of torso outfit pixels, print "
     "stamped after full composite, arms/hands/hair/legs over outfit got spotted. Fix every "
     "layer: visible-surface owner map in z-order (outfit fill topmost only), minus dilated ink, "
     "detail pixels excluded, scene print per girl before next girl pasted, shrink-only mask "
     "resize. Canonical rigs-golden velvet/roxie/sable render_character + wardrobe render_girl/"
     "proof_build. Gate proof/gate-mask.json forearms-crossed pattern on/off: 0 px changed "
     "outside visible outfit, 0 px on body/hair/hand/ink, old code stamped body measured. "
     "Proof mask-before-after.jpg + dancers-chowder-mask-fixed.mp4. NOT APPROVED pending verdict.\n")
    comms2 = comms if 'Chowder masking within clothing only' in comms else comms.rstrip() + ping
    open(f'{ROOT}/AGENT_COMMS.md', 'w').write(comms2)
    # mask law into chowder default doc if present
    extra = []
    try:
        doc = fetch('docs/CHOWDER-TEXTURE-DEFAULT.md', head)
        law = ("\n## Masking law (owner Dec20 15:56 CST)\n"
               "Pattern/masking behind/within clothing only, never covering rig/body parts. "
               "Visible-surface owner map in z-order: mask = outfit fill is topmost visible "
               "surface, minus dilated ink linework; detail pixels excluded; scene print "
               "applied per character before another character covers her. Union-of-torso "
               "mask with post-composite stamp is banned (spots arms/hands/hair over outfit).\n")
        doc2 = doc if 'Masking law (owner Dec20 15:56 CST)' in doc else doc.rstrip() + '\n' + law
        open(f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md', 'w').write(doc2)
        extra.append(('docs/CHOWDER-TEXTURE-DEFAULT.md', f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md'))
    except Exception as e:
        print('chowder doc skip', e)
    allf = files + extra + [('AGENT_COMMS.md', f'{ROOT}/AGENT_COMMS.md')]
    tree_sha = gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree = []
    for dest, src in allf:
        data = open(src, 'rb').read()
        blob = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
                  inp=json.dumps({'content': base64.b64encode(data).decode(), 'encoding': 'base64'}))
        tree.append({'path': dest, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
        print(dest, len(data), flush=True)
    nt = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
            inp=json.dumps({'base_tree': tree_sha, 'tree': tree}))['sha']
    msg = ('Dancers Chowder masking: pattern within clothing only, never over body\n\n'
     'Owner Dec20 15:56 CST. Root cause: outfit mask was union of torso outfit pixels and '
     'print stamped after full composite, so arms/hands/hair/legs drawn over the outfit got '
     'spotted. Fix: visible-surface owner map stamped in z-order in canonical rigs-golden '
     'velvet/roxie/sable render_character and wardrobe render_girl; mask = outfit fill topmost '
     'minus dilated ink; zipper/buttons/lapels/sash/hem detail pixels excluded from fill; '
     'scene compositing prints each girl before the next is pasted over her; shrink-only mask '
     'resize. Gate forearms-crossed pattern on/off: 0 px changed outside visible outfit and '
     '0 px on body/hair/hand/ink all girls, wardrobe and rig; old code body-stamp measured. '
     'Before/after sheet + sway clip landed. NOT APPROVED pending owner verdict.')
    commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': msg, 'tree': nt, 'parents': [head]}))['sha']
    r = subprocess.run(['gh', 'api', f'repos/{REPO}/git/refs/heads/main', '-X', 'PATCH', '--input', '-'],
                       input=json.dumps({'sha': commit, 'force': False}),
                       capture_output=True, text=True)
    if r.returncode == 0:
        print('LANDED', commit)
        print('VERIFY', gh(f'repos/{REPO}/branches/main')['commit']['sha'])
        break
    print('retry', r.stderr[:200])
else:
    raise SystemExit('land failed')
