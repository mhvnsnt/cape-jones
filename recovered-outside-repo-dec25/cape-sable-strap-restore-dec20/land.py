#!/usr/bin/env python3
import base64, hashlib, json, os, subprocess
ROOT=os.path.expanduser('~/workspace/cape-sable-strap-restore-dec20'); REPO='mhvnsnt/cape-jones'
W='production/dancers-side-stories/wardrobe'
owner=("You completely changed the thickness of the straps and things though the thickness and the straps were cut like this I didn't ask you to change the cut. You were only supposed to add something you weren't supposed to edit anything.")
verb=f"# Verbatim log part 6 (Dec20 16:42 CST turn)\n\n## user 2026-12-20T16:42:27-06:00 chars={len(owner)} sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n"
open(f'{ROOT}/verbatim-part6.md','w').write(verb)
files=[(f'{W}/wardrobe.py',f'{ROOT}/wardrobe/wardrobe.py'),
(f'{W}/proof/gate-strap-restore.json',f'{ROOT}/proof/gate-strap-restore.json'),
(f'{W}/proof/trench-exact-cut-choker-only.jpg',f'{ROOT}/proof/trench-exact-cut-choker-only.jpg'),
(f'{W}/proof/zoom-sable-exact-straps-choker.jpg',f'{ROOT}/proof/zoom-sable-exact-straps-choker.jpg'),
('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-6-dec20-1642.md',f'{ROOT}/verbatim-part6.md')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
for attempt in range(6):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 ping=("\n\n## 2026-12-20 16:42 CST - Sable exact strap cut restored, choker connector only\n"
 "Owner correction: strap thickness/cut was changed, he did not ask to change the cut, only to add "
 "something, edit nothing else. Restored wardrobe.py to the exact pre-strap-fix cut (thin Sable straps, "
 "Velvet/Roxie/catsuit/gown panels exact) and added ONLY a same-colour neck choker connector joining "
 "Sable's two existing trench strap tops at neck base. Gate proof/gate-strap-restore.json PASS add-only: "
 "every upper overlay piece pixel-identical to original for all girls/cuts except Sable trench diff "
 "confined to the choker band; pattern mask 0 px outside outfit / on body. Proof "
 "trench-exact-cut-choker-only.jpg, zoom-sable-exact-straps-choker.jpg. Supersedes the widened-strap "
 "c2c860a6 geometry. NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'exact strap cut restored, choker connector only' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Dancers wardrobe: Sable exact strap thickness/cut restored, choker connector only\n\n'
 'Owner Dec20 16:42 CST correction: only add something, edit nothing else. Widened strap/panel geometry '
 'reverted to exact original cut for all girls/cuts; sole addition is same-colour neck choker joining '
 'Sable existing trench straps. Add-only gate PASS pixel-identical elsewhere, pattern mask 0 px outside '
 'outfit/on body. Verbatim turn landed. NOT APPROVED pending verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
