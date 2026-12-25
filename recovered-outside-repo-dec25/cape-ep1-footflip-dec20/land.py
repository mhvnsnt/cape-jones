#!/usr/bin/env python3
import base64,hashlib,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-ep1-footflip-dec20');REPO='mhvnsnt/cape-jones'
owner=("Okay, is there any way you can flip just like leave the leg the the shin and the foot at the same exact angle and the same exact place leave the hip and the upper leg exactly the same but flip the foot facing to the other side and every frame. The the foot that's furthest away from Pantera. Don't move any other part of his leg or any other part don't change where anything's sitting just flip it right on its axis like you know it's up and down pole flip it sideways so it's pointing from one direction to the other don't move it anywhere don't move anything else.")
verb=f"# Verbatim log part 9 (Dec20 17:53 CST turn)\n\n## user 2026-12-20T17:53:08-06:00 chars={len(owner)} sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n"
open(f'{ROOT}/verbatim-part9.md','w').write(verb)
readme="""# Ep01 far-foot flip (NOT APPROVED pending verdict, owner Dec20 17:53 CST)
Owner: flip ONLY the foot furthest from Pantera on its axis, every frame;
shin/hip/upper leg exact same angle and place, nothing else moves.
Done at rig piece: leg_L lower piece foot below ankle (cut y524 piece px)
mirrored around ankle centreline axis x89.8; shin pixels above cut
identical (gate), hip/joint/pose/placement unchanged. Re-rendered same
8s proof (fight-v2 f48-239, 192 frames). Builder build_footflip.py.
"""
open(f'{ROOT}/README.md','w').write(readme)
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
base='production/ep01-immortal-qombat/next-scene-proof-dec20'
files=[(f'{base}/far-foot-flip/README.md',f'{ROOT}/README.md'),
(f'{base}/far-foot-flip/build_footflip.py',f'{ROOT}/build_footflip.py'),
(f'{base}/far-foot-flip/proof/ep01-arena-arrival-far-foot-flipped.mp4',f'{ROOT}/proof/ep01-arena-arrival-far-foot-flipped.mp4'),
(f'{base}/far-foot-flip/proof/contact-sheet.jpg',f'{ROOT}/proof/contact-sheet.jpg'),
(f'{base}/far-foot-flip/proof/foot-flip-piece-before-after.jpg',f'{ROOT}/proof/foot-flip-piece-before-after.jpg'),
(f'{base}/far-foot-flip/proof/jones-after-zoom.jpg',f'{ROOT}/proof/jones-after-zoom.jpg'),
(f'{base}/far-foot-flip/proof/gate.json',f'{ROOT}/proof/gate.json'),
('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-9-dec20-1753.md',f'{ROOT}/verbatim-part9.md')]
PING=("\n\n## 2026-12-20 17:53 CST - EP01 FAR FOOT FLIPPED ON AXIS\n"
"Owner: flip only foot furthest from Pantera, shin/hip/upper leg exact, every frame, nothing else moves. "
"Done rig-piece leg_L foot mirrored around ankle axis, shin identical gate, same 8s proof re-rendered "
"production/ep01-immortal-qombat/next-scene-proof-dec20/far-foot-flip/ NOT APPROVED pending verdict.\n")
for attempt in range(8):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 comms2=comms if 'EP01 FAR FOOT FLIPPED' in comms else comms.rstrip()+PING
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha'];tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']});print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':'Ep01 far foot flipped on ankle axis only, shin/hip exact, proof re-rendered\n\nOwner Dec20 17:53 CST. NOT APPROVED pending verdict.','tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit);print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  s=base64.b64decode(gh(f'repos/{REPO}/contents/{base}/far-foot-flip/README.md?ref={commit}')['content']).decode()
  assert 'far-foot flip' in s;print('READBACK OK');break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
