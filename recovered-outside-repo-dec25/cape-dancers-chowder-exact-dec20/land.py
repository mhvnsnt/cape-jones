import base64,json,os,subprocess
RIG=os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-exact-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/velvet/rig.py',f'{RIG}/velvet/rig.py'),
(f'{B}/rigs-golden/roxie/rig.py',f'{RIG}/roxie/rig.py'),
(f'{B}/rigs-golden/sable/rig.py',f'{RIG}/sable/rig.py'),
(f'{B}/scene-dancers-chowder-exact/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-dancers-chowder-exact/gate.json',f'{ROOT}/proof/gate.json'),
(f'{B}/scene-dancers-chowder-exact/cold-open-exact-pattern-layer.png',f'{ROOT}/proof/cold-open-exact-pattern-layer.png'),
(f'{B}/scene-dancers-chowder-exact/compare-coldopen-vs-random-vs-exact.jpg',f'{ROOT}/proof/compare-coldopen-vs-random-vs-exact.jpg'),
(f'{B}/scene-dancers-chowder-exact/zoom-outfits-exact.jpg',f'{ROOT}/proof/zoom-outfits-exact.jpg'),
(f'{B}/scene-dancers-chowder-exact/dancers-chowder-exact-dance.mp4',f'{ROOT}/proof/dancers-chowder-exact-dance.mp4')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 13:07 CST - Chowder exact cold-open pattern identity lock\n"
 "Owner: actual cold-open patterns, not random; never change pattern under mask or outfit color unless he orders it. "
 "Exact layer restored in rigs-golden/{velvet,roxie,sable}/rig.py: seed19 count300 rx7-16 ry5-11 x0.93, identity_locked, "
 "Velvet yellow cheetah / Roxie orange tiger / Sable white snow-leopard unchanged. Dense random x0.80 layer rejected/superseded. "
 "Proof scene-dancers-chowder-exact/, NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Chowder exact cold-open pattern identity lock' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Dancers Chowder exact cold-open pattern identity lock\n\n'
 'Owner Dec 20 13:07 CST: actual cold-open patterns not random, never change pattern/color unless ordered. '
 'Restored exact layer seed19 count300 rx7-16 ry5-11 x0.93 in all dancer rigs, identity_locked, outfit prints unchanged '
 '(Velvet yellow cheetah, Roxie orange tiger, Sable white snow-leopard). Gate layer exact, outside-outfit 0. '
 'Proof dance/compare/zoom landed, NOT APPROVED pending owner verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit)
  print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
