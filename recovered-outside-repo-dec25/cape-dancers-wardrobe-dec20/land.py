import base64, json, os, subprocess
ROOT = os.path.expanduser('~/workspace/cape-dancers-wardrobe-dec20'); REPO = 'mhvnsnt/cape-jones'
B = 'production/dancers-side-stories/wardrobe'
files = [(f'{B}/README.md', f'{ROOT}/README.md'),
         (f'{B}/wardrobe.py', f'{ROOT}/wardrobe.py'),
         (f'{B}/proof_build.py', f'{ROOT}/proof_build.py'),
         (f'{B}/wardrobe-registry.json', f'{ROOT}/wardrobe-registry.json'),
         (f'{B}/proof/gate.json', f'{ROOT}/proof/gate.json'),
         (f'{B}/proof/wardrobe-contact.jpg', f'{ROOT}/proof/wardrobe-contact.jpg'),
         (f'{B}/proof/scene-beats.jpg', f'{ROOT}/proof/scene-beats.jpg'),
         (f'{B}/proof/velvet-roxie-sable-wardrobe-trope.mp4',
          f'{ROOT}/proof/velvet-roxie-sable-wardrobe-trope.mp4')]
def gh(*a, inp=None):
    r = subprocess.run(['gh', 'api', *a], input=inp, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[:500])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path, head):
    return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(6):
    head = gh(f'repos/{REPO}/branches/main')['commit']['sha']
    comms = fetch('AGENT_COMMS.md', head)
    ping = ("\n\n## 2026-12-20 14:50 CST - Dancers wardrobe cuts + moving Chowder + outfit trope\n"
     "Owner: moving Chowder textures on clothes always, outfit consistent per scene, changes off camera "
     "on a cut as a trope (one/two/all change, matching or similar colourway, never random), different "
     "cuts/vibes/colours/textures not same cut recolored, texture behind linework and shadows. Landed "
     "production/dancers-side-stories/wardrobe/: spy catsuit pants, detective trench coat overlay, disco "
     "pleated mini, evening gown long skirt, varsity cheer cropped top, each own + matching colourways. "
     "Print applied in FINAL frame coordinates masked to outfit fill (pattern fixed to screen, body dances "
     "through it); baking pattern into a moving sprite is banned. Proof contact + 12s trope scene + gate, "
     "NOT APPROVED pending owner verdict. Pickup: build side stories on wardrobe.py BEATS state machine.\n")
    comms2 = comms if 'Dancers wardrobe cuts + moving Chowder' in comms else comms.rstrip() + ping
    open(f'{ROOT}/AGENT_COMMS.md', 'w').write(comms2)
    where = fetch('WHERE-IS-EVERYTHING.md', head)
    row = ("| Dancers wardrobe cuts/trope | `production/dancers-side-stories/wardrobe/` "
           "| NOT APPROVED pending verdict |\n")
    where2 = where if 'wardrobe cuts/trope' in where else where.rstrip() + '\n' + row
    open(f'{ROOT}/WHERE-IS-EVERYTHING.md', 'w').write(where2)
    allf = files + [('AGENT_COMMS.md', f'{ROOT}/AGENT_COMMS.md'),
                    ('WHERE-IS-EVERYTHING.md', f'{ROOT}/WHERE-IS-EVERYTHING.md')]
    tree_sha = gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree = []
    for dest, src in allf:
        data = open(src, 'rb').read()
        blob = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
                  inp=json.dumps({'content': base64.b64encode(data).decode(), 'encoding': 'base64'}))
        tree.append({'path': dest, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
        print(dest, len(data), flush=True)
    nt = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
            inp=json.dumps({'base_tree': tree_sha, 'tree': tree}))['sha']
    msg = ('Dancers wardrobe: different cuts, moving Chowder texture, outfit trope\n\n'
     'Owner Dec 20 14:50 CST: moving Chowder patterns on clothes, outfit consistent per scene, '
     'off-camera trope changes one/two/all matching or similar colourway never random, different '
     'cuts/vibes/colours/textures swapped in rigs, texture behind linework and shadows.\n\n'
     'Cuts: spy catsuit pants, detective trench coat overlay, disco pleated mini, evening gown '
     'long skirt, varsity cheer cropped top; own + matching colourways, same pegging/scale. '
     'Identity print in final-frame coordinates masked to outfit fill, shaded by outfit luminance, '
     'ink never patterned. Gate silhouette/pattern-screen-fixed/trope [1,2,3,3] PASS. '
     'Contact + 12s trope scene landed, NOT APPROVED pending owner verdict.')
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
