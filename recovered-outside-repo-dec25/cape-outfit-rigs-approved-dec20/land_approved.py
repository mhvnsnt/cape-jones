import base64, hashlib, json, subprocess
from concurrent.futures import ThreadPoolExecutor
REPO='mhvnsnt/cape-jones'
B='production/dancers-side-stories/outfit-rigs'
OWNER=("Yep, those are approved and landed and then we can do different textures, "
"different colors and always have them where when they're on screen they have the "
"chowder moving texture effect on them and then we'll make more outfits for them "
"later and more different cuts and styles and things like that but this is enough "
"for now and then for now we'll just swap out different textures and different "
"effects and different things on the little chowder universe like texture moving "
"pattern thing so this is approved so far.")
def gh(*a, inp=None):
    r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[:600])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
    return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
def blob(item):
    dest,data=item
    if isinstance(data,str): data=data.encode()
    sha=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
        inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))['sha']
    return {'path':dest,'mode':'100644','type':'blob','sha':sha}

for attempt in range(6):
    head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
    files=[]
    # outfit-rigs README: status flip + approval/next section
    readme=fetch(f'{B}/README.md',head)
    readme=readme.replace('NOT APPROVED pending owner verdict.',
        'APPROVED by owner Dec 20 2026 16:55 CST (see Approval below).')
    if '## Approval (Dec 20 2026 16:55 CST)' not in readme:
        readme=readme.rstrip()+f"""

## Approval (Dec 20 2026 16:55 CST)

Owner, verbatim: "{OWNER}"

Locked from this approval:

- These outfit rigs are APPROVED and landed; use them as the dancers'
  outfit base. Velvet/Roxie/Sable x cold-open, spy-catsuit,
  detective-trench, disco-dress, evening-gown, varsity-cheer.
- Whenever the dancers are on screen, their outfits always carry the
  Chowder moving texture effect: screen-space pattern inside the outfit
  outline, behind linework/shadows/body, body moves through pattern.
  Never baked into a moving sprite, never stamped after composite.
- For now: swap different textures, colours and effects on this same
  Chowder moving-pattern system. Identity pattern/colour/scale changes
  only on owner order (default pixel sizing locked Dec 20 15:40 CST;
  Sable pattern scale/movement approved Dec 20 16:30 CST).
- More outfits, cuts and styles later, owner-ordered; this set is
  enough for now. New cuts enter NOT APPROVED until owner verdict and
  must use the same fill/mask/shadow-linework split, same scale,
  placement, pegging, pivot, parent and z.

## Next scenes (ranked)

1. Next dancers side-story scene rendered direct final-frame with
   `outfit_rigs.render_girl` on these approved rigs, texture/colour
   swaps on the Chowder system, outfit consistent per scene, changes
   only on cuts/off camera as written trope (one/two/all matching).
2. Rebuild wardrobe trope scene/contact on fixed mask + approved rigs.
3. More FLA pieces per cut later (hats, sunglasses, trench collar) in
   the same fill/mask/shadow-linework split, pending owner verdict.
"""
    files.append((f'{B}/README.md',readme))
    # registry json: approval metadata
    reg=json.loads(fetch(f'{B}/pieces/outfit-rig-registry.json',head))
    reg['_approval']={
      'status':'APPROVED',
      'approved_at':'2026-12-20T16:55:00-06:00',
      'owner_words':OWNER,
      'landed_commit':'4cd3e8436ea7',
      'chowder_moving_texture_always_on_screen':True,
      'swap_textures_colors_effects_for_now':True,
      'more_outfits_cuts_styles':'later, owner-ordered; enough for now',
      'identity_pattern_color_scale':'locked defaults; change only on owner order',
      'next_scenes':'side-story scene direct final-frame via outfit_rigs.render_girl on approved rigs; outfit consistent per scene, changes on cuts/off camera as trope'}
    files.append((f'{B}/pieces/outfit-rig-registry.json',json.dumps(reg,indent=1)))
    # approval status doc
    status=fetch('docs/RIG-APPROVAL-STATUS-DEC20.md',head)
    if 'Dancer outfit rigs APPROVED Dec 20 2026 16:55' not in status:
        status=status.rstrip()+f"""

- Dancer outfit rigs APPROVED Dec 20 2026 16:55 CST: Velvet/Roxie/Sable x
  cold-open, spy-catsuit, detective-trench, disco-dress, evening-gown,
  varsity-cheer, fill/mask/shadow-linework pieces pegged to approved rig
  slots, Chowder moving texture inside outfit outlines behind
  linework/shadows/body, gate PASS diff outside outfit 0px. Path
  production/dancers-side-stories/outfit-rigs/ (landed 4cd3e8436ea7).
  Owner verbatim: "{OWNER}"
  Standing: dancers on screen always have the Chowder moving texture
  effect; for now swap textures/colours/effects on that system; more
  outfits/cuts/styles later owner-ordered, enough for now. Next scenes
  render direct final-frame with outfit_rigs.render_girl on these
  approved rigs.
"""
    files.append(('docs/RIG-APPROVAL-STATUS-DEC20.md',status))
    # WHERE row flip
    where=fetch('WHERE-IS-EVERYTHING.md',head)
    where=where.replace(
      '| Dancer outfit rigs Chowder inside | `production/dancers-side-stories/outfit-rigs/` | NOT APPROVED pending verdict |',
      '| Dancer outfit rigs Chowder inside | `production/dancers-side-stories/outfit-rigs/` | APPROVED Dec20 16:55 CST |')
    files.append(('WHERE-IS-EVERYTHING.md',where))
    # AGENT_COMMS ping
    comms=fetch('AGENT_COMMS.md',head)
    if 'Dancer outfit rigs APPROVED' not in comms:
        comms=comms.rstrip()+f"""

## 2026-12-20 16:55 CST - Dancer outfit rigs APPROVED
Owner verbatim: "{OWNER}"
Outfit rigs production/dancers-side-stories/outfit-rigs/ (4cd3e8436ea7)
APPROVED. Dancers on screen always carry Chowder moving texture inside
outfit outlines behind linework/shadows/body. For now swap textures,
colours, effects on that system; more outfits/cuts/styles later
owner-ordered. Next scenes: side-story direct final-frame via
outfit_rigs.render_girl on approved rigs, outfit consistent per scene,
changes on cuts/off camera as trope. Registry + README + approval status
updated same commit.
"""
    files.append(('AGENT_COMMS.md',comms))
    # verbatim log part 7
    sha=hashlib.sha256(OWNER.encode()).hexdigest()
    verb=(f"# Verbatim log part 7 - Dec 20 2026 16:55 CST\n\n"
          f"## user 2026-12-20T16:55:21-06:00 chars={len(OWNER)} sha256={sha}\n\n{OWNER}\n")
    files.append(('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-7-dec20-1655.md',verb))
    tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    with ThreadPoolExecutor(6) as ex: tree=list(ex.map(blob,files))
    nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',
          inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
    msg=('Dancer outfit rigs APPROVED Dec 20 16:55 CST\n\n'
         f'Owner verbatim: "{OWNER}"\n\n'
         'Registry, README, approval status, WHERE index, AGENT_COMMS and '
         'verbatim log updated. Chowder moving texture always on screen; '
         'swap textures/colours/effects for now; more outfits/cuts later. '
         'Next scenes on approved rigs via outfit_rigs.render_girl.')
    commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',
              inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
    r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],
                     input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
    if r.returncode==0:
        print('LANDED',commit)
        print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
        # read-back checks
        rb=fetch(f'{B}/pieces/outfit-rig-registry.json',commit)
        print('registry approved:', json.loads(rb)['_approval']['status'])
        print('where approved:', 'APPROVED Dec20 16:55 CST' in fetch('WHERE-IS-EVERYTHING.md',commit))
        break
    print('retry',r.stderr[:200])
else:
    raise SystemExit('land failed')
