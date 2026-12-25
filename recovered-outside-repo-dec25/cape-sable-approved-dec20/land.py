import base64,json,os,subprocess
REPO='mhvnsnt/cape-jones'
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(p,head): return base64.b64decode(gh(f'repos/{REPO}/contents/{p}?ref={head}')['content']).decode()

OWNER=('Owner Dec 20 16:30 CST: "Yep that pattern movement is good. You can save that as her pattern scale and pattern movement '
'how we can do when we replace the color or pattern for her cut to her outfits just like how we did with Roxy and Velvet and then '
'that movement that motion was a little weird that might have just been a test motion it was still kind of a little weird we would '
'need to make better walks and that it was a little fast and a little stiff not really a good walk but either way it\'s good for '
'the test for the movement of the texture and the scale and everything. So it did good on what it did but we need to improve the '
'walks going forward and now we can keep working on the rest of the stuff. This is approved"')

for attempt in range(5):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 chow=fetch('docs/CHOWDER-TEXTURE-DEFAULT.md',head)
 reg=fetch('docs/RIG-APPROVAL-STATUS-DEC20.md',head)
 readme=fetch('production/cold-open-pensive-window/scene-sable-chowder-moving-visible/README.md',head)
 comms=fetch('AGENT_COMMS.md',head)

 # 1. Chowder default: Sable approved scale/movement replaces stale rosette sizing
 chow=chow.replace(
  "Sable snow-leopard rosette step40 ring4.4-6.4\ndot0.9-1.6, mark rgb158,144,148 alpha0.66.",
  "Sable snow-leopard APPROVED Dec 20 16:30 CST: irregular blotch clusters\nstep46 rig units, rgb130,126,134, seed19 (scene-sable-chowder-moving-visible,\nmain 4381093dc255). Tiny pale rosette sizing SUPERSEDED (invisible in motion).")
 if 'Sable pattern movement APPROVED' not in chow:
  chow=chow.rstrip()+f"""

## Sable pattern movement APPROVED (owner Dec 20 16:30 CST)
{OWNER}
Saved as Sable's pattern scale AND pattern movement default, same standing
as Velvet/Roxie perfect: screen-fixed Unmoving Plaid in final-frame
coordinates, masked inside outfit only behind linework/shadows/body,
percentile clean plate (no baked print moving with body), blotch step46
rig units x SPEC scale. When colour/pattern is replaced on her outfit
cuts, keep this scale and movement unless owner orders bigger/smaller/
different. Test traverse motion itself is NOT an approved walk: a little
fast, a little stiff, not a good walk. Improve dancer walks going
forward (natural speed, loose, feminine, floor-planted) before walk
scenes; pattern approval does not approve that walk.
"""
 # 2. Approval registry
 if 'Sable Chowder pattern movement APPROVED' not in reg:
  reg=reg.rstrip()+f"""

## Update Dec 20 16:30 CST - Sable pattern APPROVED, walks to improve
- Sable Chowder pattern movement APPROVED (scene-sable-chowder-moving-visible,
  main 4381093dc255): save blotch step46 scale + screen-fixed movement as her
  default for any colour/pattern replacement on her outfit cuts, same as
  Velvet/Roxie perfect. Rosette sizing superseded.
- Traverse test motion NOT approved as a walk (fast, stiff, weird): improve
  dancer walks next/going forward. Keep working on rest of stuff.
- {OWNER}
"""
 # 3. Scene README status
 readme=readme.replace('NOT APPROVED pending owner verdict.',
  'APPROVED owner Dec 20 16:30 CST: pattern scale + movement saved as Sable default (any colour/pattern replacement on her cuts, same as Velvet/Roxie). Traverse motion is test-only, NOT an approved walk: fast/stiff, improve dancer walks going forward.')
 # 4. Comms ping
 if 'Sable pattern movement APPROVED 16:30' not in comms:
  comms=comms.rstrip()+f"""

## 2026-12-20 16:30 CST - Sable pattern movement APPROVED, walks to improve
{OWNER}
Registry: docs/CHOWDER-TEXTURE-DEFAULT.md + docs/RIG-APPROVAL-STATUS-DEC20.md updated; Sable blotch step46 scale/movement is her default for colour/pattern swaps like Velvet/Roxie. Walk in test clip fast/stiff, NOT approved walk; improve dancer walks going forward, keep working rest.
"""
 files={'docs/CHOWDER-TEXTURE-DEFAULT.md':chow,'docs/RIG-APPROVAL-STATUS-DEC20.md':reg,
 'production/cold-open-pensive-window/scene-sable-chowder-moving-visible/README.md':readme,'AGENT_COMMS.md':comms}
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
 for p,c in files.items():
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(c.encode()).decode(),'encoding':'base64'}))
  tree.append({'path':p,'mode':'100644','type':'blob','sha':blob['sha']}); print(p,len(c))
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 msg=('Sable Chowder pattern movement APPROVED Dec20 16:30: scale/movement default saved\n\n'
 'Owner approved visible screen-fixed pattern movement; save blotch step46 scale+movement as Sable default for colour/pattern '
 'replacement on outfit cuts, same as Velvet/Roxie. Traverse motion test-only fast/stiff, not approved walk; improve dancer '
 'walks going forward. Rosette sizing superseded in CHOWDER-TEXTURE-DEFAULT.')
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit); print('VERIFY_HEAD',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  print('VERIFY_DOC','APPROVED Dec 20 16:30' in fetch('docs/CHOWDER-TEXTURE-DEFAULT.md',commit)); break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
