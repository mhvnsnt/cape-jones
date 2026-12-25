#!/usr/bin/env python3
import base64,hashlib,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-ep1-nearfoot-dec20');REPO='mhvnsnt/cape-jones'
owner="You have a little square crop on the foot that's closest to him that's cutting off part of the toe you're still sneaking in little square crops and stuff when it's supposed to be clean alphas. I don't know why you're doing that Bro."
verb=f"# Verbatim log part 10 (Dec20 17:54 CST turn)\n\n## user 2026-12-20T17:54:05-06:00 chars={len(owner)} sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n"
open(f'{ROOT}/verbatim-part10.md','w').write(verb)
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
PING=("\n\n## 2026-12-20 17:54 CST - EP01 NEAR-FOOT SQUARE-CROP FIX\n"
"Owner caught square crop cutting near toe (foot closest to Pantera). Root cause Leg_Back.png "
"toe x166/168, 1px margin, 37-row straight run. Fix only: grafted full-toe piece padded "
"Leg_Back_NEARFOOT_CLEAN.png border alpha 0 straight run 4, anchor/pose/scale unchanged. "
"production/ep01-immortal-qombat/next-scene-proof-dec20/nearfoot-clean-fix/ proof+gate, "
"NOT APPROVED pending verdict. Clean alpha gate: toe straight-run + margin check every piece.\n")
base='production/ep01-immortal-qombat/next-scene-proof-dec20/nearfoot-clean-fix'
files=[(f'{base}/README.md',f'{ROOT}/README.md'),
(f'{base}/piece/Leg_Back_NEARFOOT_CLEAN.png',f'{ROOT}/piece/Leg_Back_NEARFOOT_CLEAN.png'),
(f'{base}/proof/ep01-arena-arrival-nearfoot-clean-proof.mp4',f'{ROOT}/proof/ep01-arena-arrival-nearfoot-clean-proof.mp4'),
(f'{base}/proof/before-after-nearfoot.jpg',f'{ROOT}/proof/before-after-nearfoot.jpg'),
(f'{base}/proof/zoom-nearfoot-before-after.jpg',f'{ROOT}/proof/zoom-nearfoot-before-after.jpg'),
(f'{base}/proof/contact-sheet.jpg',f'{ROOT}/proof/contact-sheet.jpg'),
(f'{base}/proof/gate.json',f'{ROOT}/proof/gate.json'),
(f'{base}/build_fix.py',f'{ROOT}/build_fix.py'),
('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-10-dec20-1754.md',f'{ROOT}/verbatim-part10.md')]
for attempt in range(8):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 comms2=comms if 'EP01 NEAR-FOOT SQUARE-CROP FIX' in comms else comms.rstrip()+PING
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha'];tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']});print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=("Ep01 near-foot square-crop toe fix clean alpha only\n\nOwner Dec20 17:54 CST. "
  "Leg_Back cropped toe replaced by grafted full-toe padded piece border alpha 0, "
  "straight run 37->4, nothing else changed. Rebuilt 8s proof NOT APPROVED, gate, verbatim.")
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit);print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  s=base64.b64decode(gh(f'repos/{REPO}/contents/{base}/proof/gate.json?ref={commit}')['content']).decode()
  assert 'toe_straight_run_rows' in s;print('READBACK OK',len(s));break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
