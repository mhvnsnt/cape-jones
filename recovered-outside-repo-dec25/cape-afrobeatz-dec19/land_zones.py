#!/usr/bin/env python3
import subprocess, json, base64, os, urllib.request
tok=subprocess.check_output(['gh','auth','token']).decode().strip()
H={'Authorization':f'Bearer {tok}','Accept':'application/vnd.github+json'}
REPO='mhvnsnt/cape-jones'; BASE=os.path.expanduser('~/workspace/cape-afrobeatz-dec19')
def api(method,path,data=None):
 req=urllib.request.Request(f'https://api.github.com/repos/{REPO}/{path}',method=method,
  data=json.dumps(data).encode() if data else None,headers={**H,'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=120) as r: return json.load(r)
files=[
 ('production/music/took-all-my-hoes/took-all-my-hoes-mix-pop-smoke-zone.mp3','audio/took-all-my-hoes-mix-pop-smoke-zone.mp3'),
 ('production/music/took-all-my-hoes/took-all-my-hoes-mix-rza-zone.mp3','audio/took-all-my-hoes-mix-rza-zone.mp3'),
 ('production/music/took-all-my-hoes/afrobeatz-speaking-pop-smoke-zone.mp3','audio/afrobeatz-speaking-pop-smoke-zone.mp3'),
 ('production/music/took-all-my-hoes/afrobeatz-speaking-rza-zone.mp3','audio/afrobeatz-speaking-rza-zone.mp3'),
 ('production/music/took-all-my-hoes/afrobeatz-voice-pop-smoke-zone-stem.wav','audio/afrobeatz-voice-pop-smoke-zone-stem.wav'),
 ('production/music/took-all-my-hoes/afrobeatz-voice-rza-zone-stem.wav','audio/afrobeatz-voice-rza-zone-stem.wav'),
 ('production/music/took-all-my-hoes/afrobeatz-voice-zones-report.json','audio/afrobeatz-voice-zones-report.json'),
 ('production/music/took-all-my-hoes/make_voice_zones.py','make_voice_zones.py'),
 ('production/music/took-all-my-hoes/AFROBEATZ-VOICE-REGISTRY.md','AFROBEATZ-VOICE-REGISTRY.md'),
]
for attempt in range(3):
 ref=api('GET','git/ref/heads/main'); head=ref['object']['sha']
 commit=api('GET',f'git/commits/{head}'); base_tree=commit['tree']['sha']
 tree=[]
 for dest,src in files:
  data=open(os.path.join(BASE,src),'rb').read()
  blob=api('POST','git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']})
  print(dest,len(data),blob['sha'][:8])
 new_tree=api('POST','git/trees',{'base_tree':base_tree,'tree':tree})
 new_commit=api('POST','git/commits',{'message':'AfroBeatz selectable Pop Smoke zone + RZA zone voice options, draft song voice kept (owner Dec 20 00:52 CST), NOT APPROVED pending ear pick','tree':new_tree['sha'],'parents':[head]})
 try:
  api('PATCH','git/refs/heads/main',{'sha':new_commit['sha'],'force':False})
  print('LANDED',new_commit['sha']); break
 except Exception as e:
  print('ref update retry',e)
else: raise SystemExit('landing failed')
# verify
ref=api('GET','git/ref/heads/main'); print('origin/main',ref['object']['sha'])
for dest,_ in files:
 c=api('GET',f'contents/{dest}?ref=main'); print('verify',dest,c['size'])
