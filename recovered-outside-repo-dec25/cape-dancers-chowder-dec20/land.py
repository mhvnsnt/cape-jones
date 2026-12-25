import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/velvet/rig.py',f'{ROOT}/velvet/rig.py'),
(f'{B}/rigs-golden/roxie/rig.py',f'{ROOT}/roxie/rig.py'),
(f'{B}/rigs-golden/sable/rig.py',f'{ROOT}/sable/rig.py'),
(f'{B}/scene-dancers-chowder/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-dancers-chowder/gate.json',f'{ROOT}/proof/gate.json'),
(f'{B}/scene-dancers-chowder/contact.jpg',f'{ROOT}/proof/contact.jpg'),
(f'{B}/scene-dancers-chowder/dancers-chowder-attached-dance.mp4',f'{ROOT}/proof/dancers-chowder-attached-dance.mp4')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(4):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 reg=fetch('docs/RIG-APPROVAL-STATUS-DEC20.md',head)
 add=("\n## Dec 20 12:44 CST update\n"
 "- Sable elbow rig APPROVED PERFECT, ONLY Sable rig from now on "
 "(rigs-golden/sable/rig.py: sensed elbows, forearm behind bicep, eye fix exact); older Sable rigs SUPERSEDED.\n"
 "- Chowder outfit texture ATTACHED TO MODEL default always for Sable/Velvet/Roxie "
 "(SPEC chowder_outfit default=True, render_character auto screen-space pattern any canvas, outfit-masked; "
 "chowder=False owner-order opt-out only). Never re-attach per scene.\n")
 reg2=reg if '12:44 CST update' in reg else reg.rstrip()+'\n'+add
 reg2=reg2.replace("- Sable golden rig neck fix (matched to Velvet/Roxie, proportions kept)\n","")
 open(f'{ROOT}/RIG-APPROVAL-STATUS-DEC20.md','w').write(reg2)
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 12:44 CST — Sable only rig + Chowder attached\n"
 "Owner: Sable elbow rig perfect, only rig for her. Chowder clothes texture attached to model "
 "always for Sable/Velvet/Roxie in rig SPEC/render, no per-scene attach. Pickup: rigs-golden/{sable,velvet,roxie}/rig.py.\n")
 comms2=comms if 'Sable only rig + Chowder attached' in comms else comms.rstrip()+ping
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('docs/RIG-APPROVAL-STATUS-DEC20.md',f'{ROOT}/RIG-APPROVAL-STATUS-DEC20.md'),
             ('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Sable only rig approved + Chowder outfit attached to all dancers\n\n'
 'Owner Dec 20 12:44 CST: Sable elbow rig perfect, only rig for her; Chowder texture '
 'attached to model always Sable/Velvet/Roxie like cold open, no per-scene attach. '
 'SPEC chowder_outfit default=True, render_character auto screen-space Unmoving Plaid '
 'any canvas outfit-masked, gate outside-outfit 0. Registry + AGENT_COMMS updated.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0: print('LANDED',commit); break
 print('retry',r.stderr[:200])
