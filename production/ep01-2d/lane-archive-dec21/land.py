import subprocess, json, base64, os, hashlib
from concurrent.futures import ThreadPoolExecutor
W=os.path.expanduser('~/workspace')
audit=json.load(open(f'{W}/lane-sweep-dec21/audit.json'))
missing=[m[0] for m in audit['missing']]
def api(repo,path,method='GET',data=None):
    cmd=['gh','api',f'repos/mhvnsnt/{repo}/{path}','-X',method]
    if data is not None: cmd+=['--input','-']
    r=subprocess.run(cmd,input=json.dumps(data) if data else None,text=True,capture_output=True)
    if r.returncode: raise RuntimeError(f"{repo} {path}: {r.stderr[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(arg):
    repo,local,dest=arg
    data=open(local,'rb').read()
    b=api(repo,'git/blobs','POST',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    print(repo,dest,len(data),flush=True)
    return {'path':dest,'mode':'100644','type':'blob','sha':b['sha']}
def land(repo,files,msg):
    with ThreadPoolExecutor(8) as ex:
        tree=list(ex.map(blob,[(repo,l,d) for l,d in files]))
    for attempt in range(5):
        ref=api(repo,'git/ref/heads/main'); base=ref['object']['sha']
        basetree=api(repo,f'git/commits/{base}')['tree']['sha']
        t=api(repo,'git/trees','POST',{'base_tree':basetree,'tree':tree})
        c=api(repo,'git/commits','POST',{'message':msg,'tree':t['sha'],'parents':[base]})
        try:
            api(repo,'git/refs/heads/main','PATCH',{'sha':c['sha']})
            print('COMMIT',repo,c['sha'],'parent',base,flush=True); return c['sha']
        except Exception as e:
            print('ref race retry',e,flush=True)
    raise RuntimeError('ref update failed')
cape=[];soreal=[]
for rel in missing:
    local=f'{W}/{rel}'
    if rel=='higgsfield-anime-pipeline/so-real-ep1-2d/shot_manifest.csv':
        soreal.append((local,'production/ep01-2d-ice-bath-brain/shot_manifest.csv'))
    elif rel.startswith('higgsfield-anime-pipeline/'):
        cape.append((local,'docs/higgsfield-anime-pipeline/worklog-dec16/'+rel[len('higgsfield-anime-pipeline/'):]))
    elif rel.startswith('cape-jones-ep1-genready/'):
        cape.append((local,'production/ep01-2d/lane-archive-dec21/genready/'+rel[len('cape-jones-ep1-genready/'):]))
    elif rel.startswith('cape-jones-ep01-roughcut/'):
        cape.append((local,'production/ep01-2d/lane-archive-dec21/roughcut/'+rel[len('cape-jones-ep01-roughcut/'):]))
log=f'{W}/lane-sweep-dec21/CONVERSATION_DECISION_LOG_DEC16-21.md'
cape.append((log,'production/ep01-2d/CONVERSATION_DECISION_LOG_DEC16-21.md'))
soreal.append((log,'docs/higgsfield-anime-pipeline/CONVERSATION_DECISION_LOG_DEC16-21.md'))
c1=land('cape-jones',cape,'Lane sweep Dec21: land missing Dec16 pipeline/genready/roughcut material + conversation decision log (2D Purple Lot = 2D scene material, Ep1 is 3D temple BEFORE cut)')
c2=land('so-real',soreal,'Lane sweep Dec21: land missing shot_manifest.csv + conversation decision log')
json.dump({'cape':c1,'soreal':c2,'cape_files':cape,'soreal_files':soreal},open(f'{W}/lane-sweep-dec21/landed.json','w'),indent=1)
print('ALL DONE')
