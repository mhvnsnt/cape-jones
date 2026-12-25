import base64,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-sable-eye-fix-dec20'); REPO='mhvnsnt/cape-jones'
B='production/cold-open-pensive-window'
files=[(f'{B}/rigs-golden/sable/rig.py',f'{ROOT}/sable/rig.py'),
(f'{B}/rigs-golden/sable/parts/eye_open.png',f'{ROOT}/sable/parts/eye_open.png'),
(f'{B}/rigs-golden/sable/parts/eye_closed.png',f'{ROOT}/sable/parts/eye_closed.png'),
(f'{B}/rigs-golden/sable/parts/eye_wink.png',f'{ROOT}/sable/parts/eye_wink.png'),
(f'{B}/rigs-golden/sable/parts/eye_side.png',f'{ROOT}/sable/parts/eye_side.png'),
(f'{B}/scene-sable-eye-fix/README.md',f'{ROOT}/README.md'),
(f'{B}/scene-sable-eye-fix/gate.json',f'{ROOT}/gate.json'),
(f'{B}/scene-sable-eye-fix/fix_eyes.py',f'{ROOT}/fix_eyes.py'),
(f'{B}/scene-sable-eye-fix/zoom-eyes-old-vs-new.jpg',f'{ROOT}/proof/zoom-eyes-old-vs-new.jpg')]
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
for attempt in range(4):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for dest,src in files:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg='Sable eye auto-placement fix: computed native-centroid joints, feature-only eye pieces, no four eyes\n\nOwner Dec 20 12:10 CST. Old swap rendered 7.2px below native eye line. Pipeline answer + honest v6 builder hole in scene-sable-eye-fix/README.md.'
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0: print('LANDED',commit); break
 print('retry',r.stderr[:200])
