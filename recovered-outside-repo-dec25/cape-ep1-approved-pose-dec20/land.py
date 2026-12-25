import base64,hashlib,json,os,subprocess
ROOT=os.path.expanduser('~/workspace/cape-ep1-approved-pose-dec20');REPO='mhvnsnt/cape-jones'
owner="Now this looks anatomically correct and this looks perfect save this as the way he should fight with his rig and how his limbs and stuff should be posed so you're not getting it wrong. And then save that so you don't regress and then save that as this the approved ones and the other ones as the not approved ones. This one is the one that's done right and log why it's done right, log what had to be changed, log what's corrected and log what all was the defects and what all we fixed. and put it in the handoff documents and near these videos and things so um all the agents that work on this shit know going forward and then let's keep working."
def gh(*a,inp=None):
 r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def fetch(path,ref):
 return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={ref}')['content']).decode()
doc="""# Ep01 Cape Jones fight pose APPROVED (owner Dec20 18:11 CST)

Owner verdict on far-foot-flipped arena-arrival proof: "anatomically
correct... perfect... save this as the way he should fight with his rig
and how his limbs and stuff should be posed... approved ones and the
other ones as the not approved ones... log why it's done right, what had
to be changed, what's corrected, defects and what we fixed."

## APPROVED (use only this)
- `far-foot-flip/proof/ep01-arena-arrival-far-foot-flipped.mp4`
  (main 396449573599) = approved fight-pose/limb standard.
- Companion near-foot clean piece
  `nearfoot-clean-fix/` (main 810c044fc8e5) applies going forward so
  the approved pose never reintroduces the square-cut toe.

## NOT APPROVED / SUPERSEDED (do not use as pose base)
- Arena-arrival proof before far-foot flip (far foot facing wrong way).
- Any render using cropped Leg_Back.png near toe.
- Ep01 v4 DISAPPROVED (prior audit).

## Why it is right
- Far foot (furthest from Pantera, leg_L) toe faces anatomically correct
  direction for stance/fight facing; knees/feet/facing agree.
- Nothing else moved: shin pixels above ankle cut identical (gate),
  hip_L (470,740) and knee joint unchanged, poses/placement/timing
  unchanged all 192 frames (fight-v2 f48-239).
- Clean shaped alpha, border alpha 0, no square crop/invisible window.

## Defects found and fixed
1. Far foot facing wrong direction. Fix: mirror ONLY foot below ankle
   cut y524 piece px around ankle centreline axis x89.8; foot band
   x0-119 -> x60-179. Shin/hip/upper leg exact same angle and place.
2. Near foot square crop cutting toe (Leg_Back.png 168x637, toe x166,
   1px margin, 37-row straight alpha run). Fix: grafted full-toe piece
   padded 234x647, margins 20/10, border alpha 0, straight run 4 rows,
   anchor/pose/scale unchanged.

## Going forward (no regression)
Every Ep01 fight render: far-foot orientation as approved, near-foot
clean piece, arms-front layer law, clean alpha gate (border 0, straight
run check incl. toes) before showing. Gate files beside each proof.
Next: living-room/through-screen scenes on approved rigs/pose, owner VO.
"""
verb=f"# Verbatim log part 11 (Dec20 18:11 CST turn)\n\n## user 2026-12-20T18:11:11-06:00 chars={len(owner)} sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n"
base='production/ep01-immortal-qombat/next-scene-proof-dec20'
for attempt in range(8):
 head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
 files={}
 files[f'{base}/APPROVED-FIGHT-POSE.md']=doc
 files[f'{base}/far-foot-flip/README.md']="# Ep01 far-foot flip APPROVED PERFECT (owner Dec20 18:11 CST)\n\n"+doc
 files['docs/verbatim-log/cape-jones-spawn-games-and-repos-part-11-dec20-1811.md']=verb
 for path,marker,add in [
  ('AGENT_COMMS.md','EP01 FIGHT POSE APPROVED',"\n\n## 2026-12-20 18:11 CST - EP01 FIGHT POSE APPROVED PERFECT\nFar-foot-flipped arena arrival is approved fight/limb pose standard; pre-flip and cropped-toe renders NOT APPROVED/superseded. Why/defects/fixes: production/ep01-immortal-qombat/next-scene-proof-dec20/APPROVED-FIGHT-POSE.md. Near-foot clean piece applies going forward. No regression.\n"),
  ('docs/HANDOFF-PICKUP-DEC20.md','APPROVED-FIGHT-POSE',"\n\n## Ep01 approved fight pose (Dec20 18:11 CST)\nUse far-foot-flip proof + nearfoot-clean-fix piece only; see production/ep01-immortal-qombat/next-scene-proof-dec20/APPROVED-FIGHT-POSE.md for why/defects/fixes. Pre-flip/cropped-toe = NOT APPROVED.\n"),
  ('docs/RIG-APPROVAL-STATUS-DEC20.md','Ep01 fight pose APPROVED',"\n\n- Ep01 fight pose APPROVED PERFECT Dec20 18:11 CST (far-foot flip 396449573599 + near-foot clean 810c044fc8e5 going forward); pre-flip/cropped-toe NOT APPROVED. Detail: production/ep01-immortal-qombat/next-scene-proof-dec20/APPROVED-FIGHT-POSE.md\n"),
  ('WHERE-IS-EVERYTHING.md','APPROVED-FIGHT-POSE',"\n\n- Ep01 approved fight pose: `production/ep01-immortal-qombat/next-scene-proof-dec20/APPROVED-FIGHT-POSE.md` (far-foot-flip/ approved, nearfoot-clean-fix/ companion)\n")]:
  try: cur=fetch(path,head)
  except Exception: cur=''
  files[path]=cur if marker in cur else cur.rstrip()+add
 tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha'];tree=[]
 for dest,content in files.items():
  data=content.encode();open(f'{ROOT}/'+dest.replace('/','_'),'wb').write(data)
  blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
  tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']});print(dest,len(data),flush=True)
 nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
 commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':'Ep01 fight pose APPROVED perfect, defects/fixes logged, handoffs updated\n\nOwner Dec20 18:11 CST.','tree':nt,'parents':[head]}))['sha']
 r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
 if r.returncode==0:
  print('LANDED',commit);print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
  assert 'APPROVED PERFECT' in fetch(f'{base}/APPROVED-FIGHT-POSE.md',commit);print('READBACK OK');break
 print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
