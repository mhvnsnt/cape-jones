import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-chowder-zoom-slow-proof-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window/scene-chowder-zoom-slow-proof'
files=[(f'{B}/README.md',f'{ROOT}/README.md'),
(f'{B}/gate.json',f'{ROOT}/proof/gate.json'),
(f'{B}/zoom-slow-contact.jpg',f'{ROOT}/proof/zoom-slow-contact.jpg'),
(f'{B}/chowder-zoom-slow-proof.mp4',f'{ROOT}/proof/chowder-zoom-slow-proof.mp4'),
(f'{B}/proof_render.py',f'{ROOT}/proof_render.py')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 15:57 CST - Chowder ZOOM + SLOW proof gate\n"
 "Owner: stop worrying about size, zoom in and slow it down to prove the Chowder movement; "
 "slow/zoom is proof-only inspection, never finished product. Gate from now on: every Chowder proof ships "
 ">=2x screen-fixed outfit zoom crop + <=1/4 speed proof video + measured pattern identity/travel/outside-outfit 0. "
 "Proof scene-chowder-zoom-slow-proof/ (Sable 2x, Velvet/Roxie 2.7x, 1/4 speed, 18s, screen-fixed guides proof only). "
 "Pattern scale/identity unchanged. NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Chowder ZOOM + SLOW proof gate' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 doc=fetch('docs/CHOWDER-TEXTURE-DEFAULT.md',head)
 add=("\n\n## Zoom + slow proof gate (owner Dec 20 15:57 CST)\n"
 "To prove Chowder movement, zoom in (>=2x screen-fixed outfit crop) and slow the proof to <=1/4 speed. "
 "Proof-only inspection: finished scenes keep normal speed/framing and default pixel sizing. "
 "Never judge movement from a small full-frame normal-speed clip alone.\n")
 doc2=doc if 'Zoom + slow proof gate' in doc else doc.rstrip()+add
 open(f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md','w').write(doc2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md'),
             ('docs/CHOWDER-TEXTURE-DEFAULT.md',f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Chowder zoom+slow movement proof gate\n\n'
 'Owner Dec 20 15:57 CST: zoom in and slow down to prove Chowder movement, proof only not finished product. '
 'Gate: >=2x screen-fixed outfit zoom + <=1/4 speed proof + measured pattern identity/travel/outside-outfit 0, '
 'written into docs/CHOWDER-TEXTURE-DEFAULT.md. Proof video Sable 2x Velvet/Roxie 2.7x at 1/4 speed, 18s, '
 'screen-fixed guides proof only. Pattern scale/identity unchanged. NOT APPROVED pending owner verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
