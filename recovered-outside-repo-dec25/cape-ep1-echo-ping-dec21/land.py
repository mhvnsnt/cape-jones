import subprocess, json, base64, pathlib, sys
REPO='mhvnsnt/cape-jones'
ping = pathlib.Path.home()/'workspace/cape-ep1-echo-ping-dec21/PING-ECHO-VOCAL-BEFORE-CUT-AGENT.md'
ping_text = ping.read_text()
short = """
## PING Dec 21 09:50 CST — EP01 ECHO VOCAL, BEFORE-CUT AGENT LAND IT
Owner: echo vocal/mixing/mastering must land; it came from the agent on
the BEFORE cut (3D episode, health bars). AFTER 2D cut is NOT Episode 1.
Checked main: landing-v19/v20 manifests claim echo at 2:02 baked in, but
no separate echo vocal, no build_v19_scream_echo.py, no scenes-v19/v20
README, no waveform/excerpt proof on main. Before-cut agent: land the
echo vocal separate + builder with exact chain numbers + promised
READMEs/proof, ping back here with commit/paths/sha256. Full ping:
production/ep01-immortal-qombat/owner-vocal-echo-ping-dec21/PING-ECHO-VOCAL-BEFORE-CUT-AGENT.md
NOT APPROVED pending owner verdict.
"""
def gh(*args, inp=None):
    r=subprocess.run(['gh','api',*args],input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(f'gh api {args} failed: {r.stderr[:500]}')
    return json.loads(r.stdout) if r.stdout.strip() else {}
def get_file(path):
    d=gh(f'repos/{REPO}/contents/{path}?ref=main')
    return base64.b64decode(d['content']).decode()
for attempt in range(3):
    head=gh(f'repos/{REPO}/git/ref/heads/main')['object']['sha']
    base_tree=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
    files={
      'production/ep01-immortal-qombat/owner-vocal-echo-ping-dec21/PING-ECHO-VOCAL-BEFORE-CUT-AGENT.md': ping_text,
      'AGENT_COMMS.md': get_file('AGENT_COMMS.md').rstrip()+'\n'+short,
      'AGENT-PING.md': get_file('AGENT-PING.md').rstrip()+'\n'+short,
      'WHERE-IS-EVERYTHING.md': get_file('WHERE-IS-EVERYTHING.md').rstrip()+'\n'+short,
    }
    tree=[]
    for path,content in files.items():
        blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
                inp=json.dumps({'content':base64.b64encode(content.encode()).decode(),'encoding':'base64'}))
        tree.append({'path':path,'mode':'100644','type':'blob','sha':blob['sha']})
    new_tree=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',
                inp=json.dumps({'base_tree':base_tree,'tree':tree}))['sha']
    commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',
              inp=json.dumps({'message':'PING Dec21 09:50 CST: EP01 echo vocal before-cut agent land separate track+builder+proof (v19/v20 manifests claim echo 2:02, files missing on main); before 3D cut is episode, after 2D cut is not',
                              'tree':new_tree,'parents':[head]}))['sha']
    r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],
                     input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
    if r.returncode==0:
        print('LANDED',commit); break
    print('ref update failed, retry',r.stderr[:300])
else:
    raise SystemExit('could not land after retries')
# read-back verify
d=gh('repos/'+REPO+'/contents/production/ep01-immortal-qombat/owner-vocal-echo-ping-dec21/PING-ECHO-VOCAL-BEFORE-CUT-AGENT.md?ref=main')
txt=base64.b64decode(d['content']).decode()
assert 'before-cut agent' in txt and '2:02' in txt
c=gh(f'repos/{REPO}/contents/AGENT_COMMS.md?ref=main')
assert 'ECHO VOCAL, BEFORE-CUT AGENT' in base64.b64decode(c['content']).decode()
print('READ-BACK VERIFIED ping file + AGENT_COMMS on main')
