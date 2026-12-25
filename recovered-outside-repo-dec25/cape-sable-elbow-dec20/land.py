import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-sable-elbow-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/sable/rig.py',f'{ROOT}/sable/rig.py'),
(f'{B}/scene-sable-elbow/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-sable-elbow/gate.json',f'{ROOT}/gate.json'),
(f'{B}/scene-sable-elbow/poses-elbow.jpg',f'{ROOT}/proof/poses-elbow.jpg'),
(f'{B}/scene-sable-elbow/sable-elbow-sweep.mp4',f'{ROOT}/proof/sable-elbow-sweep.mp4'),
('docs/HANDOFF-PICKUP-DEC20.md',f'{ROOT}/HANDOFF-PICKUP-DEC20.md'),
('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
for attempt in range(4):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 # re-append ping if AGENT_COMMS moved: refetch and ensure ping present once
 import urllib.request
 cur=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 ping=open(f'{ROOT}/AGENT_COMMS.md').read().split('## 2026-12-20 12:31 CST')[1]
 merged=cur if '12:31 CST — PING ALL AGENTS: pick up' in cur else cur.rstrip()+'\n\n## 2026-12-20 12:31 CST'+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(merged)
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in files:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg='Sable elbow/forearm upgrade: sensed elbow joints, forearm behind bicep, eye fix retained; ping all agents pickup handoff\n\nOwner Dec 20 12:31 CST. Elbow joints were 9.5/10.1px off distal centerline, forearm z45 in front of bicep; now sensed centroids, forearm z19 behind bicep at rig source every scene/clip. docs/HANDOFF-PICKUP-DEC20.md + AGENT_COMMS ping: pick up cold open/storyboard/Ep1/Immortal Kombat existing work, no new-direction drafts, nothing hostage.'
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0: print('LANDED',commit); break
 print('retry',r.stderr[:200])
