import base64,json,os,subprocess
RIG=os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-moving-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/velvet/rig.py',f'{RIG}/velvet/rig.py'),
(f'{B}/rigs-golden/roxie/rig.py',f'{RIG}/roxie/rig.py'),
(f'{B}/rigs-golden/sable/rig.py',f'{RIG}/sable/rig.py'),
(f'{B}/scene-dancers-chowder-moving/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-dancers-chowder-moving/gate.json',f'{ROOT}/proof/gate.json'),
(f'{B}/scene-dancers-chowder-moving/slide-strip-grid.jpg',f'{ROOT}/proof/slide-strip-grid.jpg'),
(f'{B}/scene-dancers-chowder-moving/zoom-outfits-moving.jpg',f'{ROOT}/proof/zoom-outfits-moving.jpg'),
(f'{B}/scene-dancers-chowder-moving/dancers-chowder-moving-dance.mp4',f'{ROOT}/proof/dancers-chowder-moving-dance.mp4')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 14:46 CST - Chowder MOVING pattern on clothes\n"
 "Owner: moving Chowder pattern on their clothes, shadows/linework kept; previous x0.93 overlay over baked print missed the mark. "
 "Fix in rigs-golden/{velvet,roxie,sable}/rig.py: baked print removed to clean plate (base+shadow+linework), identity print "
 "(Velvet yellow cheetah / Roxie orange tiger / Sable white snow-leopard, seed19) laid SCREEN-SPACE masked to outfit, shaded by clean plate. "
 "Body moves through pattern. Scenes pass spots=chowder_pattern(final_canvas) slice. Gate pattern layer identical while outfit travels 171-202px, outside-outfit 0. "
 "Proof scene-dancers-chowder-moving/, NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Chowder MOVING pattern on clothes' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Dancers Chowder moving pattern on clothes (Unmoving Plaid print)\n\n'
 'Owner Dec 20 14:46 CST: moving Chowder pattern on clothes, shadows/linework kept. '
 'Baked print removed to clean plate, identity print screen-space masked to outfit in all dancer rigs, '
 'body moves through pattern. Gate pattern identical, outfit travel 171-202px, outside-outfit 0. '
 'Proof dance/slide-strip/zoom landed, NOT APPROVED pending owner verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
