import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-sable-chowder-moving-visible-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'; D=f'{B}/scene-sable-chowder-moving-visible'
files=[(f'{B}/rigs-golden/sable/rig.py',f'{ROOT}/sable/rig.py'),
(f'{D}/README.md',f'{ROOT}/README.md'),(f'{D}/gate.json',f'{ROOT}/proof/gate.json'),
(f'{D}/sable-chowder-moving-visible.mp4',f'{ROOT}/proof/sable-chowder-moving-visible.mp4'),
(f'{D}/slide-strip-left-center-right.jpg',f'{ROOT}/proof/slide-strip-left-center-right.jpg'),
(f'{D}/zoom-sable-torso-moving.jpg',f'{ROOT}/proof/zoom-sable-torso-moving.jpg')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
base=open(f'{ROOT}/rig-main-current.py').read()
for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 cur=fetch(f'{B}/rigs-golden/sable/rig.py',head)
 if cur!=base and 'blotch clusters step46' not in cur:
  raise SystemExit('sable rig changed on main since patch base, reapply manually')
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 15:56 CST - Sable Chowder pattern actually moving, visible slide\n"
 "Owner: pattern not moving like Chowder. Root cause measured: baked large grey blotches were never removed by median clean plate, "
 "so visible print moved WITH body; tiny pale rosettes screen-space on top invisible. Fix Sable rig only (Velvet/Roxie untouched perfect): "
 "percentile clean plate removes baked blotches, same-scale blotch clusters step46 rig units rgb130,126,134 seed19 laid screen-fixed final-frame, "
 "masked outfit only behind linework/shadows/body. Gate: outfit travel 680px, pattern shift 0, hash identical, Jaccard left/right 0.0, "
 "contrast ~90 grey, outside-outfit 0. Proof scene-sable-chowder-moving-visible/. NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Sable Chowder pattern actually moving' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Sable Chowder pattern actually moving: baked blotches removed, screen-fixed print\n\n'
 'Owner Dec 20 15:56 CST pattern not moving like Chowder. Baked large grey blotches survived median clean plate so visible print moved with body. '
 'Percentile clean plate + same-scale blotch clusters step46 screen-fixed masked to outfit, shadow/linework over print. Velvet/Roxie untouched. '
 'Gate travel 680px pattern shift 0 Jaccard 0.0 contrast ~90 outside-outfit 0. NOT APPROVED pending owner verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
