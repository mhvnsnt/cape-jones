#!/usr/bin/env python3
import base64, hashlib, json, os, subprocess
ROOT=os.path.expanduser('~/workspace/cape-sable-strap-fix-dec20'); REPO='mhvnsnt/cape-jones'
W='production/dancers-side-stories/wardrobe'
owner=("Okay the straps that go up um from Sable's apron to her neck don't go all the way back up her shoulders and around her neck like it does on the other characters you need to fix that and make it cleaner. And then for that cut for that outfit for those two um for whatever that is you know that has that little apron thing for both of those in this the little cuts they got. And then just for Sable but the other ones are good and then the way that you're doing the pattern and it's going behind their body and everything instead of covering up their arms and stuff when they put their arms in front of themselves that's good. So yeah save that for when how you do the patterns but then fix that cut on the outfit for Sable or add like a little thing like a little neck thing that connects it or just you know something like a like a um neck choker thing that's the same color as the outfit thing to connect it to make it make sense whatever you can do to make that outfit cut work for her. And then let me see the other outfits corrected and the other cuts and then we can start making more scenes for the show finishing the um Immortal Kombat episode cut all the um things for that and um getting all of this into the repo not held hostage on your computer, getting all the work and all the lines and all the conversations pushed into the repo and all the home hatch and hidden folder stuff and all of that.")
verb=f"# Verbatim log part 5 (Dec20 16:29 CST turn)\n\n## user 2026-12-20T16:29:42-06:00 chars={len(owner)} sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n"
open(f'{ROOT}/verbatim-part5.md','w').write(verb)
files=[(f'{W}/wardrobe.py',f'{ROOT}/wardrobe/wardrobe.py'),
(f'{W}/proof/gate-strap.json',f'{ROOT}/proof/gate-strap.json'),
(f'{W}/proof/trench-straps-fixed.jpg',f'{ROOT}/proof/trench-straps-fixed.jpg'),
(f'{W}/proof/zoom-sable-straps-choker.jpg',f'{ROOT}/proof/zoom-sable-straps-choker.jpg'),
(f'{W}/proof/all-outfits-corrected.jpg',f'{ROOT}/proof/all-outfits-corrected.jpg'),
('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-5-dec20-1629.md',f'{ROOT}/verbatim-part5.md')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
for attempt in range(6):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 ping=("\n\n## 2026-12-20 16:29 CST - Sable straps over shoulders/neck + choker\n"
 "Owner: Sable apron straps did not go up over shoulders/around neck like others, fix cleaner, "
 "neck choker same outfit colour to connect; pattern behind body/arms good, save that way; show other "
 "outfits/cuts corrected; then more scenes, Immortal Kombat episode, everything into repo not hostage, "
 "verbatim/conversations/hidden folders pushed. Root cause: trench panel width/top measured from Sable "
 "narrow bikini outfit mask, panels hung as apron strips. Fix wardrobe upper_overlay_piece: trench "
 "geometry from shoulder/neck joints, straps slope over shoulder line to neck, same-colour choker "
 "connector joins both straps; same narrow-mask fix for catsuit/gown panels. Pattern masking law "
 "unchanged (visible-surface owner map, behind body). Gate proof/gate-strap.json PASS: pattern on/off "
 "0 px outside visible outfit, 0 px on body/hair/hand/ink all girls. Proof trench-straps-fixed.jpg, "
 "zoom-sable-straps-choker.jpg, all-outfits-corrected.jpg (5 cuts x 3 girls). Verbatim owner turn in "
 "docs/verbatim-log part 5. NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Sable straps over shoulders/neck' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Dancers wardrobe: Sable straps over shoulders/neck + choker connector\n\n'
 'Owner Dec20 16:29 CST. Root cause: trench panel measured from Sable narrow bikini mask, hung as '
 'apron strips. Geometry now from shoulder/neck joints, straps to neck, same-colour choker joins them; '
 'catsuit/gown narrow-mask panels fixed same way. Pattern-behind-body masking unchanged, gate PASS '
 '0 px outside outfit / on body. All-cuts corrected sheet + verbatim turn landed. NOT APPROVED pending verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
