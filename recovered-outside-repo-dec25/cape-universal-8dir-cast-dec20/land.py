#!/usr/bin/env python3
import os, json, base64, subprocess, glob
LANE=os.path.expanduser('~/workspace/cape-universal-8dir-cast-dec20')
REPO='mhvnsnt/cape-jones'
def gh(*args,inp=None):
    r=subprocess.run(['gh','api']+list(args),input=inp,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(f"{args} {r.stderr[:500]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(data_bytes):
    return gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
      inp=json.dumps({'content':base64.b64encode(data_bytes).decode(),'encoding':'base64'}))['sha']
files={}
base='production/universal-rig-8dir/cape-jones'
for p in sorted(glob.glob(f'{LANE}/directions/*.png')+glob.glob(f'{LANE}/grease-pencil/*.jpg')):
    files[f"{base}/{'directions' if '/directions/' in p else 'grease-pencil'}/{os.path.basename(p)}"]=open(p,'rb').read()
for src,dst in [('proof/cape-jones-8dir-contact-sheet.jpg',f'{base}/proof/cape-jones-8dir-contact-sheet.jpg'),
 ('proof/cape-jones-8dir-turntable.mp4',f'{base}/proof/cape-jones-8dir-turntable.mp4'),
 ('proof/gate-8dir.json',f'{base}/proof/gate-8dir.json'),
 ('README.md',f'{base}/README.md'),('build.py',f'{base}/build.py'),
 ('docs/UNIVERSAL-8-DIRECTION-RIG.md','docs/UNIVERSAL-8-DIRECTION-RIG.md'),
 ('registry/universal-8dir-registry.json','docs/universal-8dir-registry.json')]:
    files[dst]=open(f'{LANE}/{src}','rb').read()
print(len(files),'files',sum(len(v) for v in files.values()),'bytes')
entry='''
## Dec 20 2026 19:25 CST — universal 8-direction rig (cast lane)
Owner verbatim (relayed): BROTHERMAN side v8 perfect approved; wants same rig
facing other direction (mirror across vertical axis), back rig, approved front,
both sides, 3/4 front/back both directions = 8 directions on ONE universal rig
like Gumball/Foster's, for BROTHERMAN, Cape Jones and all other characters,
industry mapping/targeting, automatic computing, Grease Pencil, accurate first
time, push approved.
Landed: docs/UNIVERSAL-8-DIRECTION-RIG.md + docs/universal-8dir-registry.json +
production/universal-rig-8dir/cape-jones/ (8 directions, GP skeleton/full/
combined overlays, contact sheet, turntable, gate). Status NOT APPROVED pending
verdict; approved source rigs unchanged. Defects named in spec: Jones 3q-back
angle/cape tucked (regenerate), generated cowl near-black vs approved purple,
back belt-plate cleanup. Velvet/Roxie/Sable/AfroBeatz front-only approved,
7 directions missing each; Jerome front pending verdict, 7 missing.
BROTHERMAN directions are parent lane, untouched here.
'''
for attempt in range(4):
    ref=gh(f'repos/{REPO}/git/ref/heads/main'); head=ref['object']['sha']
    commit=gh(f'repos/{REPO}/git/commits/{head}'); tree_sha=commit['tree']['sha']
    entries=[]
    for path,data in files.items():
        entries.append({'path':path,'mode':'100644','type':'blob','sha':blob(data)})
    for path in ['AGENT_COMMS.md','WHERE-IS-EVERYTHING.md','docs/RIG-APPROVAL-STATUS-DEC20.md']:
        try:
            cur=gh(f'repos/{REPO}/contents/{path}?ref={head}')
            text=base64.b64decode(cur['content']).decode()
        except Exception as e:
            print('skip append',path,e); continue
        if 'universal 8-direction rig (cast lane)' in text and path=='AGENT_COMMS.md':
            print('already appended'); continue
        entries.append({'path':path,'mode':'100644','type':'blob','sha':blob((text.rstrip()+'\n'+entry).encode())})
    tree=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',
        inp=json.dumps({'base_tree':tree_sha,'tree':entries}))
    new=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',
        inp=json.dumps({'message':'Universal 8-direction rig system + Cape Jones 8-dir pack (NOT APPROVED pending verdict)','tree':tree['sha'],'parents':[head]}))
    try:
        gh(f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-',
           inp=json.dumps({'sha':new['sha'],'force':False}))
        print('LANDED',new['sha'],'parent',head); break
    except RuntimeError as e:
        print('race, keep-both retry',attempt,e)
else: raise SystemExit('landing failed after retries')
# verify read-back
for p in ['docs/UNIVERSAL-8-DIRECTION-RIG.md','docs/universal-8dir-registry.json',
          'production/universal-rig-8dir/cape-jones/proof/cape-jones-8dir-contact-sheet.jpg',
          'production/universal-rig-8dir/cape-jones/directions/cape-jones-side-left.png']:
    c=gh(f'repos/{REPO}/contents/{p}')
    print('verify',p,c['size'],c['sha'][:12])
print('main head',gh(f'repos/{REPO}/git/ref/heads/main')['object']['sha'])
