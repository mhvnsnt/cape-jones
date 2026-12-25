#!/usr/bin/env python3
import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-ep1-assembly-dec20/build');REPO='mhvnsnt/cape-jones'
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
base='production/ep01-immortal-qombat/approved-mix-assembly-dec20'
files=[(f'{base}/README.md',f'{ROOT}/README.md'),
(f'{base}/contact-sheet.jpg',f'{ROOT}/contact-sheet.jpg'),
(f'{base}/portal-check.jpg',f'{ROOT}/portal-check.jpg'),
(f'{base}/ep01-approved-mix-assembly-69s.mp4.part-00',f'{ROOT}/ep01-approved-mix-assembly-69s.mp4.part-00'),
(f'{base}/ep01-approved-mix-assembly-69s.mp4.part-01',f'{ROOT}/ep01-approved-mix-assembly-69s.mp4.part-01')]
PING=("\n\n## 2026-12-20 18:45 CST - EP01 APPROVED-MIX ASSEMBLY + PICKUP\n"
"Cold-open v4 video NOT in repo/machine and DISAPPROVED, never build on it. "
"Long v5 cut + scenes v8 videos still owed landing. Approved-mix 69s assembly "
"(cold open titlecard-fade, title card, portal fly-in, fight-v2 placeholder, "
"approved arena arrival) + mix-and-match pickup landed "
"production/ep01-immortal-qombat/approved-mix-assembly-dec20/ NOT APPROVED, "
"not finished episode. Pick up from its README, no new-direction drafts.\n")
for attempt in range(8):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 comms2=comms if 'EP01 APPROVED-MIX ASSEMBLY' in comms else comms.rstrip()+PING
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha'];tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']});print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':'Ep01 approved-mix assembly 69s + pickup handoff, v4 disapproved/no video\n\nOwner Dec20 18:45 CST. NOT APPROVED, not finished episode.','tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit);print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  s=base64.b64decode(gh(f'repos/{REPO}/contents/{base}/README.md?ref={commit}')['content']).decode()
  assert 'approved-mix assembly' in s;print('READBACK OK');break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
