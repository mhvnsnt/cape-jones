import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-dancers-chowder-scale-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/velvet/rig.py',f'{ROOT}/velvet/rig.py'),
(f'{B}/rigs-golden/roxie/rig.py',f'{ROOT}/roxie/rig.py'),
(f'{B}/rigs-golden/sable/rig.py',f'{ROOT}/sable/rig.py'),
(f'{B}/scene-dancers-chowder-scale/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-dancers-chowder-scale/gate.json','/tmp/chowder-scale-proof/gate.json'),
(f'{B}/scene-dancers-chowder-scale/compare-old-big-vs-coldopen-scale.jpg','/tmp/chowder-scale-proof/compare-old-big-vs-coldopen-scale.jpg'),
(f'{B}/scene-dancers-chowder-scale/zoom-outfits-coldopen-scale.jpg','/tmp/chowder-scale-proof/zoom-outfits-coldopen-scale.jpg'),
(f'{B}/scene-dancers-chowder-scale/dancers-chowder-scale-dance.mp4','/tmp/chowder-scale-proof/dancers-chowder-scale-dance.mp4')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,head):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 # safety: repo rigs must still be the base we patched (pattern step=62), else stop
 for g in ('velvet','roxie','sable'):
  cur=fetch(f'{B}/rigs-golden/{g}/rig.py',head)
  if '_CHOWDER_SCALE' in cur: print(g,'already scaled on main'); continue
  assert 'step = 62' in cur, f'{g} rig changed on main, reapply patch manually'
 comms=fetch('AGENT_COMMS.md',head)
 ping=("\n\n## 2026-12-20 15:13 CST - Chowder pattern SCALE cold-open fix\n"
 "Owner: pattern too big, must be same scale as cold open, correct for any texture/pattern/colour/outfit. "
 "Measured baked cold-open print (Velvet spot ~12px, Roxie stripe ~10px, Sable spot ~8-9px rig units); old absolute-canvas spots 16-34px were 2.5x too big. "
 "Fix in rigs-golden/{velvet,roxie,sable}/rig.py: _CHOWDER_SCALE features in rig units x SPEC scale (cheetah step30 rx3.5-7, snow step27 rx3-6, tiger period34 width9), "
 "screen-space masked to outfit, shadows/linework over print, identity unchanged. Scenes pass scale=scene_scale. "
 "Gate spot med width 11px rig scale / 5px scene, pattern screen-fixed, outside-outfit 0. Proof scene-dancers-chowder-scale/, NOT APPROVED pending owner verdict.\n")
 comms2=comms if 'Chowder pattern SCALE cold-open fix' in comms else comms.rstrip()+ping
 open('/tmp/chowder-scale-proof/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md','/tmp/chowder-scale-proof/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Dancers Chowder pattern cold-open scale fix\n\n'
 'Owner Dec 20 15:13 CST: pattern too big, same scale as cold open for any texture/pattern/colour/outfit. '
 'Measured baked print ~8-12px rig units; pattern features now rig units x SPEC scale in all dancer rigs, '
 'screen-space masked to outfit, shadows/linework kept, identity unchanged. Gate PASS spot med 11px rig / 5px scene, '
 'pattern screen-fixed, outside-outfit 0. Proof landed, NOT APPROVED pending owner verdict.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha']); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
