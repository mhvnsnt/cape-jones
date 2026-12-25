import subprocess,json,base64,hashlib,os
R='mhvnsnt/cape-jones'
def gh(args,inp=None):
    r=subprocess.run(['gh','api']+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr+r.stdout)
    return json.loads(r.stdout) if r.stdout.strip() else {}
def get(path):
    d=gh([f'repos/{R}/contents/{path}']); return base64.b64decode(d['content'])
head=gh([f'repos/{R}/git/ref/heads/main'])['object']['sha']
tree=gh([f'repos/{R}/git/commits/{head}'])['tree']['sha']
print('head',head)
src=os.path.expanduser('~/workspace/browser_downloads/node-session-29db7865-6ea0-4351-bf91-296f53b920fc')
base='production/universal-rig-8dir/clean-sheets-dec22/sable/alternate-catsuit-dec23/'
mapping={
 'sable-alternate-catsuit-high+30-row-dec23.jpg':'browser-download-20261223T205836.465839407Z-0-Character_turnaround_row_of_Sable_e36d582b.jpg',
 'sable-alternate-catsuit-low-30-row-dec23.jpg':'browser-download-20261223T210159.252549883Z-1-Character_turnaround_row_illustr__1716af1d.jpg',
 'sable-alternate-catsuit-bottom-up-60-row-dec23.jpg':'browser-download-20261223T210542.162097379Z-2-Character_turnaround_row_creation_a9a3d9ff.jpg',
 'sable-alternate-catsuit-level-row-dec23.jpg':'browser-download-20261223T210857.995227516Z-3-Sable_character_turnaround_row_i__79d48f9e.jpg',
}
files={}
lines=[]
for name,fn in mapping.items():
    data=open(f'{src}/{fn}','rb').read(); files[base+name]=data
    lines.append(f'- `{name}` {len(data)} B sha256 `{hashlib.sha256(data).hexdigest()}`')
report=("# Sable ALTERNATE outfit (catsuit) clean rows Dec 23 2026\n\n"
"**ALTERNATE outfit sheets, NOT default outfit. Do not mix with default.**\n\n"
"Owner Dec 23 15:42 CST: save these as her alternate outfit sheets; a default-outfit version is still owed (one that does not get denied because of the original default outfit); keep alternate separate so they do not get mixed up with her default outfit.\n\n"
"Generated Dec 23 in Google Flow (Nano Banana 3, 16:9, 2K) as detailed rows; outfit came out catsuit, hence alternate classification. 5-figure clean rows, no joints/pivots.\n\n"+"\n".join(lines)+"\n\nDefault-outfit detailed rows still OWED: high +30, low -30, bottom-up -60, level.\n").encode()
files[base+'REPORT-SABLE-ALTERNATE-CATSUIT-DEC23.md']=report
verb=b"""# Sable alternate outfit verbatim Dec 23 2026

Owner 15:42 CST: Save that as her alternate outfit sheets but we need one with her default outfit. One that's not going to deny it because of the original default outfit but save this as her alternate outfit sheets. So they don't get mixed up with her default outfit.
"""
files['docs/verbatim-log/cape-jones-sable-alternate-catsuit-dec23-1542.md']=verb
marker=b"\n\n## Sable alternate catsuit rows Dec 23 2026\n4 detailed clean rows (high+30/low-30/bottom-up-60/level) landed production/universal-rig-8dir/clean-sheets-dec22/sable/alternate-catsuit-dec23/ as ALTERNATE outfit sheets, NOT default; default-outfit detailed rows still owed.\n"
for p in ['AGENT_COMMS.md','WHERE-IS-EVERYTHING.md']:
    try: files[p]=get(p)+marker
    except SystemExit: print('skip',p)
entries=[]
for path,data in files.items():
    b=gh([f'repos/{R}/git/blobs','-X','POST','--input','-'],json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
    entries.append({'path':path,'mode':'100644','type':'blob','sha':b['sha']})
    print(path,len(data),hashlib.sha256(data).hexdigest()[:12])
t=gh([f'repos/{R}/git/trees','-X','POST','--input','-'],json.dumps({'base_tree':tree,'tree':entries}))
c=gh([f'repos/{R}/git/commits','-X','POST','--input','-'],json.dumps({'message':'Sable alternate catsuit clean rows Dec23 (not default, default still owed)','tree':t['sha'],'parents':[head]}))
gh([f'repos/{R}/git/refs/heads/main','-X','PATCH','--input','-'],json.dumps({'sha':c['sha']}))
print('commit',c['sha'])
head2=gh([f'repos/{R}/git/ref/heads/main'])['object']['sha']; print('head2',head2); assert head2==c['sha']
# verify sizes via tree (contents API truncates >1MB)
tr=gh([f'repos/{R}/git/trees/{t["sha"]}?recursive=1'])
sizes={e['path']:e.get('size') for e in tr['tree']}
for path,data in files.items():
    assert sizes.get(path)==len(data),(path,sizes.get(path),len(data)); print('verified',path,len(data))
