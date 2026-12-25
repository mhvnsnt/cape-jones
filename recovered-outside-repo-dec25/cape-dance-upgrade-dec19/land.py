#!/usr/bin/env python3
"""Land upgraded cold-open cut to mhvnsnt/cape-jones main via gh git-data API."""
import base64, json, os, subprocess
ROOT=os.path.dirname(os.path.abspath(__file__)); REPO='mhvnsnt/cape-jones'
BASE='production/cold-open-pensive-window'
files=[(f'{BASE}/cold-open-pensive-window-upgraded.mp4',f'{ROOT}/cold-open-pensive-window-upgraded.mp4'),
       (f'{BASE}/upgraded-cut/README.md',f'{ROOT}/README.md'),
       (f'{BASE}/upgraded-cut/render_upgrade.py',f'{ROOT}/render_upgrade.py'),
       (f'{BASE}/upgraded-cut/upgrade-contact-sheet.png',f'{ROOT}/upgrade-contact-sheet.png')]
def gh(*args,inp=None):
    r=subprocess.run(['gh','api',*args],input=inp,capture_output=True,text=True)
    if r.returncode!=0: raise RuntimeError(f'gh api {args} failed: {r.stderr[:500]}')
    return json.loads(r.stdout) if r.stdout.strip() else {}
for attempt in range(4):
    head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
    base_tree=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    tree=[]
    for dest,src in files:
        data=open(src,'rb').read()
        blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
                inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
        tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print('blob',dest,len(data),flush=True)
    new_tree=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',
                inp=json.dumps({'base_tree':base_tree,'tree':tree}))['sha']
    msg=('Cold open pensive window UPGRADED cut: same placements/camera/timing, '
         'golden dancers + Jones steeple, upgraded room/post\n\n'
         'Owner Dec 19 05:59 CST supplied original cut; upgraded version of THAT '
         'cut per SCENE.md beat sheet. Original audio carried over.')
    commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',
              inp=json.dumps({'message':msg,'tree':new_tree,'parents':[head]}))['sha']
    r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],
                     input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
    if r.returncode==0:
        print('LANDED',commit,'parent',head); break
    print('ref moved, retry',r.stderr[:200])
