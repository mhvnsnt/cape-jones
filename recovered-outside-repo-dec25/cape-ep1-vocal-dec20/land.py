#!/usr/bin/env python3
import base64,json,os,subprocess,glob
ROOT=os.path.expanduser('~/workspace/cape-ep1-vocal-dec20');REPO='mhvnsnt/cape-jones'
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:400])
 return json.loads(r.stdout) if r.stdout.strip() else {}
base='production/ep01-immortal-qombat/owner-vocal-dec20'
names=['README.md','EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.mp3']+[os.path.basename(p) for p in sorted(glob.glob(ROOT+'/EP01-*.wav.part-*'))]+['proof/title-card-vocal-start-frame.jpg']+[('proof/'+os.path.basename(p)) for p in sorted(glob.glob(ROOT+'/proof/*.mp4.part-*'))]
files=[(f'{base}/{n}',f'{ROOT}/{n}') for n in names]
PING=("\n\n## 2026-12-20 23:58 CST - EP01 OWNER VOCAL TRACK LANDED, ATTACH THIS\n"
"Owner Cape Jones Ep1 lines, performed to picture, vocal t=0 = title card "
"(end of cold open, says Cape Jones title intro first). Mixed/mastered + raw "
"exact + attach proof landed production/ep01-immortal-qombat/owner-vocal-dec20/ "
"file EP01-Cape-Jones-OWNER-VOCAL-MIXED-MASTERED-starts-at-title-card.wav "
"(chunked, sha in README). Episode agent: reassemble, place t=0 at title-card "
"start of final cut, duck music/SFX, never trim/re-time/synthesize Cape. "
"NOT APPROVED pending owner ear verdict.\n")
for attempt in range(8):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 comms=base64.b64decode(gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref={head}')['content']).decode()
 comms2=comms if 'EP01 OWNER VOCAL TRACK LANDED' in comms else comms.rstrip()+PING
 open(f'{ROOT}/AGENT_COMMS.md','w').write(comms2)
 allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md')]
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha'];tree=[]
 for dest,src in allf:
  data=open(src,'rb').read()
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']});print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':'Ep01 owner vocal track mixed/mastered starts at title card + raw + attach proof\n\nOwner Dec20 23:58 CST. NOT APPROVED pending ear verdict.','tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit);print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  s=base64.b64decode(gh(f'repos/{REPO}/contents/{base}/README.md?ref={commit}')['content']).decode()
  assert 'OWNER VOCAL TRACK' in s;print('READBACK OK');break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
