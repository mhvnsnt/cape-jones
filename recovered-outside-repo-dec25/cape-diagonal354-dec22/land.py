import subprocess,json,base64,os
R='repos/mhvnsnt/cape-jones'
def gh(*a,inp=None): return subprocess.check_output(['gh','api',*a],input=inp)
head=json.loads(gh(f'{R}/git/ref/heads/main'))['object']['sha']
commit=json.loads(gh(f'{R}/git/commits/{head}')); tree=commit['tree']['sha']
DST='production/universal-rig-8dir/outfit-swap-dec21/diagonal160'
files={f'{DST}/DIAGONAL-354-TIER-ADDENDUM-DEC22.md':os.path.expanduser('~/workspace/cape-diagonal354-dec22/DIAGONAL-354-TIER-ADDENDUM-DEC22.md'),f'{DST}/proof/diagonal354-proof.jpg':os.path.expanduser('~/workspace/cape-diagonal354-dec22/proof/diagonal354-proof.jpg')}
# append pings
for path,note in [('AGENT_COMMS.md','\n- Dec22 23:35 CST 354 tier added to diagonal graph: 40/80/160/354, 354=59x6 proposed, proof diagonal354-proof.jpg, layout pick pending, no cells faked.\n'),('WHERE-IS-EVERYTHING.md','\n- Diagonal 354 tier addendum + proof: production/universal-rig-8dir/outfit-swap-dec21/diagonal160/DIAGONAL-354-TIER-ADDENDUM-DEC22.md\n')]:
 cur=base64.b64decode(json.loads(gh(f'{R}/contents/{path}'))['content'])
 files[path]=cur+note.encode()
entries=[]
for path,src in files.items():
 data=open(src,'rb').read() if isinstance(src,str) else src
 blob=json.loads(gh(f'{R}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}).encode()))
 entries.append({'path':path,'mode':'100644','type':'blob','sha':blob['sha']}); print(path,len(data))
newtree=json.loads(gh(f'{R}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree,'tree':entries}).encode()))['sha']
newcommit=json.loads(gh(f'{R}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':'Diagonal 354 cell tier added to 40/80/160 graph','tree':newtree,'parents':[head]}).encode()))['sha']
gh(f'{R}/git/refs/heads/main','-X','PATCH','--input','-',inp=json.dumps({'sha':newcommit}).encode())
print('commit',newcommit)
for path in files:
 info=json.loads(gh(f'{R}/contents/{path}')); print('verify',path,info['size'])
print('head',json.loads(gh(f'{R}/git/ref/heads/main'))['object']['sha'])
