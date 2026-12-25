import base64, glob, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.expanduser('~/workspace/cape-dancers-outfit-rigs-dec20')
REPO = 'mhvnsnt/cape-jones'
B = 'production/dancers-side-stories/outfit-rigs'
files = [(f'{B}/README.md', f'{ROOT}/README.md'),
         (f'{B}/outfit_rigs.py', f'{ROOT}/outfit_rigs.py'),
         (f'{B}/proof_build.py', f'{ROOT}/proof_build.py'),
         (f'{B}/proof/gate.json', f'{ROOT}/proof/gate.json'),
         (f'{B}/proof/outfit-rigs-contact.jpg', f'{ROOT}/proof/outfit-rigs-contact.jpg'),
         (f'{B}/proof/zoom-slide-strip.jpg', f'{ROOT}/proof/zoom-slide-strip.jpg'),
         (f'{B}/proof/dancers-outfit-rigs-chowder-inside.mp4',
          f'{ROOT}/proof/dancers-outfit-rigs-chowder-inside.mp4'),
         (f'{B}/proof/dancers-outfit-rigs-zoom-slow-proof.mp4',
          f'{ROOT}/proof/dancers-outfit-rigs-zoom-slow-proof.mp4')]
for p in sorted(glob.glob(f'{ROOT}/pieces/**/*', recursive=True)):
    if os.path.isfile(p):
        files.append((f'{B}/pieces/' + os.path.relpath(p, f'{ROOT}/pieces'), p))
def gh(*a, inp=None):
    r = subprocess.run(['gh', 'api', *a], input=inp, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path, head):
    return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
def blob(item):
    dest, src = item
    data = open(src, 'rb').read()
    sha = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
             inp=json.dumps({'content': base64.b64encode(data).decode(),
                             'encoding': 'base64'}))['sha']
    return {'path': dest, 'mode': '100644', 'type': 'blob', 'sha': sha}
for attempt in range(6):
    head = gh(f'repos/{REPO}/branches/main')['commit']['sha']
    comms = fetch('AGENT_COMMS.md', head)
    ping = ("\n\n## 2026-12-20 15:58 CST - Dancer outfit rigs, Chowder inside outlines\n"
     "Owner: patterns/masking behind within clothing like Chowder, not covering rig/body; "
     "rigs with all outfits, textures/patterns inside outfit outlines within linework/shadows. "
     "Landed production/dancers-side-stories/outfit-rigs/: per-piece fill plate + mask + "
     "shadow-linework overlay for Velvet/Roxie/Sable x 6 outfits, registry slot/pivot/z. "
     "Renderer layer order fill -> screen-space Chowder pattern inside outline -> shadow/linework "
     "-> body z-order. Gate PASS diff outside outfit 0px arms-over pose. Contact + travel + "
     "zoom slow proof, NOT APPROVED pending owner verdict. Pickup: scenes render direct final "
     "frame with outfit_rigs.render_girl, never pattern after composite/sprite paste.\n")
    comms2 = comms if 'Dancer outfit rigs, Chowder inside outlines' in comms else comms.rstrip() + ping
    open(f'{ROOT}/AGENT_COMMS.md', 'w').write(comms2)
    where = fetch('WHERE-IS-EVERYTHING.md', head)
    row = ("| Dancer outfit rigs Chowder inside | `production/dancers-side-stories/outfit-rigs/` "
           "| NOT APPROVED pending verdict |\n")
    where2 = where if 'outfit rigs Chowder inside' in where else where.rstrip() + '\n' + row
    open(f'{ROOT}/WHERE-IS-EVERYTHING.md', 'w').write(where2)
    allf = files + [('AGENT_COMMS.md', f'{ROOT}/AGENT_COMMS.md'),
                    ('WHERE-IS-EVERYTHING.md', f'{ROOT}/WHERE-IS-EVERYTHING.md')]
    tree_sha = gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    with ThreadPoolExecutor(8) as ex:
        tree = list(ex.map(blob, allf))
    print('blobs', len(tree), flush=True)
    nt = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
            inp=json.dumps({'base_tree': tree_sha, 'tree': tree}))['sha']
    msg = ('Dancer outfit rigs: Chowder pattern inside outfit outlines\n\n'
     'Owner Dec 20 15:56-15:58 CST: patterns/masking behind within clothing like Chowder, '
     'not covering rig/body parts; rigs with all outfits, textures/patterns inside outfit '
     'outlines within linework and shadows.\n\n'
     'Per-piece fill plate + mask + shadow-linework overlay, Velvet/Roxie/Sable x cold-open, '
     'spy catsuit, detective trench, disco dress, evening gown, varsity cheer, pegged to '
     'approved rig slots. Renderer: fill -> screen-space pattern inside outline -> '
     'shadow/linework -> body z-order. Gate PASS diff outside outfit 0px, ink core AA only. '
     'Contact, travel and zoom slow proof landed, NOT APPROVED pending owner verdict.')
    commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': msg, 'tree': nt, 'parents': [head]}))['sha']
    r = subprocess.run(['gh', 'api', f'repos/{REPO}/git/refs/heads/main', '-X', 'PATCH',
                        '--input', '-'],
                       input=json.dumps({'sha': commit, 'force': False}),
                       capture_output=True, text=True)
    if r.returncode == 0:
        print('LANDED', commit)
        print('VERIFY', gh(f'repos/{REPO}/branches/main')['commit']['sha'])
        break
    print('retry', r.stderr[:200])
else:
    raise SystemExit('land failed')
