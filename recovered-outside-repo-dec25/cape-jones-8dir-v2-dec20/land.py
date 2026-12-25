#!/usr/bin/env python3
import os, json, base64, subprocess, glob
L=os.path.expanduser('~/workspace/cape-jones-8dir-v2-dec20'); REPO='mhvnsnt/cape-jones'
def gh(*a,inp=None):
    r=subprocess.run(['gh','api']+list(a),input=inp,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(f"{a} {r.stderr[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(b): return gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
    inp=json.dumps({'content':base64.b64encode(b).decode(),'encoding':'base64'}))['sha']
base='production/universal-rig-8dir/cape-jones-v2'; files={}
for pat in ['directions/*.png','grease-pencil/*.jpg','proof/*','refs/*.webp','refs/*.jpg','pieces/**/*.png','pieces/**/*.json']:
    for p in glob.glob(f'{L}/{pat}',recursive=True):
        files[f"{base}/{os.path.relpath(p,L)}"]=open(p,'rb').read()
files[f'{base}/README.md']=open(f'{L}/README.md','rb').read()
files[f'{base}/build.py']=open(f'{L}/build.py','rb').read()
print(len(files),'files',sum(len(v) for v in files.values()),'bytes')
entry='''
## Dec 20 2026 19:41 CST — Cape Jones 8-direction rig v2 (previous SUPERSEDED)
Owner direction (relayed verbatim intent): rebuild Cape Jones 8-direction rig
CORRECTLY v16-level; previous rejected as slop/guessing (cowl/cape near-black
instead of approved purple cowl, design drift, 3Q-back straight back ~15deg
not 45, cape tucked, back fists grey, proportions/style drift). Use exact
approved reference colors/design, whole-figure identity-locked references per
missing angle eye-checked before cutting, dual GP overlays, exploded FLA
pieces clean alpha border 0, canonical height/baseline within 1%, arms-front
law, cape behind front/side, full cape back. Additional: 3Q-back cape on TOP
layer (covers back/body, only arms/legs/head edges peek, never tucked);
head 360 TURNABLE separate unit (front/3Q/side/3Q-back/back on neck pivot);
Gumball/Foster's method from repo files (turnaround sheet, head turn chart,
layered symbols, peg/pivot hierarchy); proof 3Q-back cape-top zoom + head
360 strip/video. No actual Gumball/Foster production files held (searched;
only repo standard docs naming the method) — documented method applied,
not claimed as held files.
Landed: production/universal-rig-8dir/cape-jones-v2/ (8 directions canonical
1400px <0.4% dev border alpha 0, cowl purple sampled ~(95,35,113) vs approved
(86,40,105), cape black per approved ref, 88 FLA pieces border 0, head-360
units+pivots, 24 GP GUIDE overlays, contact/zoom/GP/head-strip proof,
turntable+head-turn video, gate JSON). Back v1 knee-pads-on-cape rejected
and regenerated before landing. Status NOT APPROVED pending owner verdict;
previous cape-jones 8dir pack SUPERSEDED, approved front rig unchanged.
'''
for attempt in range(4):
    head=gh(f'repos/{REPO}/git/ref/heads/main')['object']['sha']
    tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    entries=[{'path':p,'mode':'100644','type':'blob','sha':blob(d)} for p,d in files.items()]
    for path in ['AGENT_COMMS.md','WHERE-IS-EVERYTHING.md','docs/RIG-APPROVAL-STATUS-DEC20.md']:
        try:
            cur=gh(f'repos/{REPO}/contents/{path}?ref={head}')
            text=base64.b64decode(cur['content']).decode()
        except Exception as e:
            print('skip',path,e); continue
        if 'Cape Jones 8-direction rig v2 (previous SUPERSEDED)' in text: continue
        entries.append({'path':path,'mode':'100644','type':'blob','sha':blob((text.rstrip()+'\n'+entry).encode())})
    tree=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':entries}))
    new=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps(
        {'message':'Cape Jones 8-direction rig v2 rebuilt (purple cowl, cape-top 3Q-back, 360 head) NOT APPROVED pending verdict; previous superseded','tree':tree['sha'],'parents':[head]}))
    try:
        gh(f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-',inp=json.dumps({'sha':new['sha'],'force':False}))
        print('LANDED',new['sha'],'parent',head); break
    except RuntimeError as e: print('race retry',attempt,e)
else: raise SystemExit('landing failed')
for p in [f'{base}/proof/cape-jones-8dir-v2-contact-sheet.jpg',f'{base}/proof/gate-8dir-v2.json',
          f'{base}/directions/cape-jones-3q-back-right.png',f'{base}/pieces/head-360/head-back.png','AGENT_COMMS.md']:
    c=gh(f'repos/{REPO}/contents/{p}'); print('verify',p,c['size'],c['sha'][:12])
print('main head',gh(f'repos/{REPO}/git/ref/heads/main')['object']['sha'])
