import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-sable-chowder-default-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/sable/rig.py',f'{ROOT}/sable/rig.py'),
(f'{B}/scene-sable-chowder-default/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-sable-chowder-default/gate.json',f'{ROOT}/proof/gate.json'),
(f'{B}/scene-sable-chowder-default/compare-sable-coldopen-old-new.jpg',f'{ROOT}/proof/compare-sable-coldopen-old-new.jpg'),
(f'{B}/scene-sable-chowder-default/zoom-sable-rosette.jpg',f'{ROOT}/proof/zoom-sable-rosette.jpg'),
(f'{B}/scene-sable-chowder-default/sable-chowder-rosette-dance.mp4',f'{ROOT}/proof/sable-chowder-rosette-dance.mp4'),
('docs/CHOWDER-TEXTURE-DEFAULT.md',f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 cur=fetch(f'{B}/rigs-golden/sable/rig.py',head)
 base=open(f'{ROOT}/rig-main.py').read()
 if cur!=base and 'rosette step40' not in cur:
  raise SystemExit('sable rig changed on main since patch base, reapply manually')
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 15:40 CST - Sable Chowder rosette fix + DEFAULT pixel sizing\n"
 "Owner: Velvet/Roxie patterns perfect, Sable pattern scale/pattern mismatched cold open, fix hers only; "
 "save Chowder method as DEFAULT pixel sizing unless owner says bigger/smaller/different. "
 "Measured baked Sable marks ~3px pale mauve-grey rosette dots rgb141,129,130; old solid 11px dark ellipses replaced with "
 "pale rosette clusters step40 ring4.4-6.4 dot0.9-1.6 rig units x SPEC scale, screen-space masked to outfit, shadows/linework over print. "
 "Velvet/Roxie rigs untouched. Default locked docs/CHOWDER-TEXTURE-DEFAULT.md. Gate dot med 3px rig/2px scene, screen-fixed, outside-outfit 0. "
 "Proof scene-sable-chowder-default/, Sable NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Sable Chowder rosette fix' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Sable Chowder rosette fix + default pixel sizing locked\n\n'
 'Owner Dec 20 15:40 CST: Velvet/Roxie patterns perfect, Sable pattern mismatched cold-open scale/pattern. '
 'Sable only: solid dark ellipses replaced with measured pale snow-leopard rosette clusters (baked dots ~3px), '
 'rig units x SPEC scale, screen-space masked to outfit, shadows/linework kept. Velvet/Roxie untouched. '
 'Chowder method saved as DEFAULT pixel sizing in docs/CHOWDER-TEXTURE-DEFAULT.md, never bigger/smaller/different unless owner orders. '
 'Gate PASS dot med 3px, screen-fixed, outside-outfit 0. Sable NOT APPROVED pending owner verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
