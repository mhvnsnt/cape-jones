#!/usr/bin/env python3
import base64, hashlib, json, os, subprocess
ROOT=os.path.expanduser('~/workspace/cape-ep1-arms-law-dec20'); REPO='mhvnsnt/cape-jones'
owner=("approve now remember that law when doing any rigs or moving any arms like that unless they're folding their arms behind their back like crossing their arms behind their back or doing a handcuffs or putting their arm behind their back or behind their head like relaxing or lounging or doing some type of you know a reason that they're putting their arm behind their back or their head that it should always be anatomically correct and layered correctly and never done on accident in the wrong way And make that a standard and a law for working on all the stuff and push that to the repo and then let's keep working What else do we need to get done? Because I know we're working on the immortal combat um episode one of cape jones with him flying into the tv and everything we have all the different cuts from the different agents you have all the most approved parts you have it in the documentation and the um discussion in the repo and everything which ones are most approved and what all the approved stuff is and we can keep working on that and then put it in the handoff documents for other agents to know as well when they pick up work on this.")
verb=f"# Verbatim log part 8 (Dec20 17:49 CST turn)\n\n## user 2026-12-20T17:49:13-06:00 chars={len(owner)} sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n"
open(f'{ROOT}/verbatim-part8.md','w').write(verb)

law_doc="""# ARMS-FRONT / ANATOMICAL LAYERING LAW (APPROVED owner Dec 20 17:49 CST)

Owner approved the dancers arms-front sweep and made it a standard/law for
ALL rigs and ALL arm movement, every character, every scene:

- Arms in front of the torso stay on the TOP layer. Upper arms/biceps,
  forearms and hands crossing in front of the body never phase beneath
  the torso (Cape Jones rule).
- Arms go behind ONLY for a stated anatomical reason, posed on purpose:
  folding/crossing arms behind the back, handcuffed, arm behind the back,
  arm behind the head relaxing/lounging, or an equivalent authored reason.
- Always anatomically correct and layered correctly; never wrong by
  accident, never a default z-order accident.
- Implementation (dancers, main 8782c1f3ce79): forearm z47 / upper_arm z48 /
  hand z50 via rig arm_zmap(pose), forearm behind bicep at elbow, whole
  chain in front of torso stack. Pose(arms_behind=True/L/R) is the only
  behind route (hand16/forearm17/upper18). Gate PASS crossed arms all
  three girls: front matches arm art, behind matches torso art.
- Every new rig/renderer must implement the same contract and gate it
  (crossed-front pose + intentional-behind pose) before showing.
"""
open(f'{ROOT}/ARMS-FRONT-LAYER-LAW.md','w').write(law_doc)

audit="""# EP01 IMMORTAL QOMBAT - approved cuts audit + pickup (Dec 20 17:49 CST)

Owner: keep working Ep1, Cape flying INTO the TV, use most approved parts
from all agents, documented in repo + handoff so agents pick up here.
No new-direction drafts. Fighters never come out of the TV.

## Most approved / use these (verified on main)
| Part | Path | Status |
|---|---|---|
| Shooting script | docs/story/EP01-IMMORTAL-QOMBAT-SHOOTING-SCRIPT.md | OWNER-APPROVED 2026-10-24 |
| Portal beats | docs/story/TV-PORTAL.md | canon: couch, pull_in, arrival |
| Title card | docs/story/ep01-title-card/ | landed |
| Correct-cuts inventory | production/immortal-kombat-correct-cuts-20261220/ | inventory, v4 DISAPPROVED |
| Fight v2 Jones 2D vs Pantera 3D | production/pantera-show/fight-v2-tekken2d/ | proof, Tekken moves |
| Choreography | anims/show/EP01-FIGHT-CHOREOGRAPHY.md | paired f0-235 |
| Cold open v6 | production/cold-open-pensive-window/scene-upgraded-v6/ | APPROVED base, separate scene |
| Intro v5 / BROTHERMAN v16 / AfroBeatz v7 | production/scenes/afrobeatz-intro-v5/ etc | APPROVED Dec20 12:56 |
| Dancers outfit rigs + arms-front | production/dancers-side-stories/ | APPROVED Dec20 16:55/17:49 |

## Do NOT use
- immortal-kombat-cold-open-v4: DISAPPROVED Dec20 12:29, not storyboard.
- EP01 2D Purple Lot and Pensive Window are separate, not Immortal Qombat.
- Sunset Punch separate short/segment, dialogue landed, attach pending.

## Next scene proof landed with this audit
production/ep01-immortal-qombat/next-scene-proof-dec20/
8s arena-arrival proof cut from existing fight-v2 material (existing
material first, no redraw), subtitle script line only, owner VO pending
(never synthesize Cape). NOT APPROVED pending owner verdict.

## What else needs done, ranked
1. Owner verdict next-scene proof; owner VO lines for Cape (script marked).
2. Scene 1-2 living room + Scene 5 through-screen on approved rigs,
   arms-front law, clean alpha, no crop window.
3. Pantera voice source decision (script: pulled game audio only, blocked).
4. Arena from T7 extraction (not T3), full fight paired source-exact.
5. Cold-open v6 builder recovery/rebuild, Sunset Punch dialogue attach.
6. Jerome verdict/voice, BROTHERMAN angle pack verdict, CI workflow scope.
"""
open(f'{ROOT}/EP01-AUDIT.md','w').write(audit)
readme="""# Ep01 next-scene proof Dec20 (NOT APPROVED pending verdict)
8s arena-arrival proof from existing fight-v2 material, subtitle only.
Owner VO pending, never synthesize Cape. See docs/story/EP01-APPROVED-CUTS-AUDIT-DEC20.md
"""
open(f'{ROOT}/README.md','w').write(readme)

def gh(*a,inp=None):
    r=subprocess.run(['gh','api',*a],input=inp,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[:400])
    return json.loads(r.stdout) if r.stdout.strip() else {}

PING=("\n\n## 2026-12-20 17:49 CST - ARMS-FRONT LAW APPROVED + EP01 PICKUP\n"
"Owner approved dancers arms-front sweep; law for ALL rigs/arm movement: arms front of torso "
"top layer, behind only authored reason (behind back/head, handcuff, relaxing/lounging), "
"anatomically/layered correct never accident. docs/ARMS-FRONT-LAYER-LAW.md. Ep1 Immortal "
"Qombat audit docs/story/EP01-APPROVED-CUTS-AUDIT-DEC20.md: approved script/portal/title/"
"fight-v2, v4 DISAPPROVED, Purple Lot/Pensive separate. Next-scene proof "
"production/ep01-immortal-qombat/next-scene-proof-dec20/ NOT APPROVED. Pick up there, "
"no new-direction drafts.\n")
LAW=("\n\n## ARMS-FRONT / ANATOMICAL LAYERING LAW (APPROVED owner Dec 20 17:49 CST)\n"
"All rigs, all arm movement: arms in front of torso stay TOP layer, never phase beneath torso. "
"Behind only authored anatomical reason: arms folded/crossed behind back, handcuffed, arm behind "
"back, arm behind head relaxing/lounging, equivalent reason. Always anatomically correct and "
"layered correctly, never wrong by accident. Full law docs/ARMS-FRONT-LAYER-LAW.md; dancers "
"implementation arm_zmap forearm47/upper48/hand50, arms_behind only behind route, gate PASS.\n")
HAND=("\n\n## EP01 PICKUP Dec20 17:49 CST\nSee docs/story/EP01-APPROVED-CUTS-AUDIT-DEC20.md for most approved "
"parts, disapproved v4, separate episodes, ranked next. Next-scene proof in "
"production/ep01-immortal-qombat/next-scene-proof-dec20/ pending verdict. Arms-front law approved all rigs.\n")

files=[('docs/ARMS-FRONT-LAYER-LAW.md',f'{ROOT}/ARMS-FRONT-LAYER-LAW.md'),
('docs/story/EP01-APPROVED-CUTS-AUDIT-DEC20.md',f'{ROOT}/EP01-AUDIT.md'),
('production/ep01-immortal-qombat/next-scene-proof-dec20/README.md',f'{ROOT}/README.md'),
('production/ep01-immortal-qombat/next-scene-proof-dec20/proof/ep01-arena-arrival-next-scene-proof.mp4',f'{ROOT}/proof/ep01-arena-arrival-next-scene-proof.mp4'),
('production/ep01-immortal-qombat/next-scene-proof-dec20/proof/contact-sheet.jpg',f'{ROOT}/proof/contact-sheet.jpg'),
('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-8-dec20-1749.md',f'{ROOT}/verbatim-part8.md')]

for attempt in range(8):
    head=gh(f'repos/{REPO}/branches/main')['commit']['sha']
    def fetch(p): return base64.b64decode(gh(f'repos/{REPO}/contents/{p}?ref={head}')['content']).decode()
    comms=fetch('AGENT_COMMS.md'); comms2=comms if 'ARMS-FRONT LAW APPROVED' in comms else comms.rstrip()+PING
    agents=fetch('AGENTS.md'); agents2=agents if 'ANATOMICAL LAYERING LAW (APPROVED' in agents else agents.rstrip()+LAW
    try: hand=fetch('docs/HANDOFF-PICKUP-DEC20.md')
    except Exception: hand='# HANDOFF PICKUP DEC20\n'
    hand2=hand if 'EP01 PICKUP Dec20 17:49' in hand else hand.rstrip()+HAND
    rig=fetch('docs/RIG-APPROVAL-STATUS-DEC20.md')
    rig2=rig if 'arms-front APPROVED Dec20 17:49' in rig else rig.rstrip()+("\n\n## Update Dec20 17:49 CST - arms-front APPROVED\n"
      "- Dancers arms-front sweep APPROVED; ARMS-FRONT/ANATOMICAL LAYERING LAW all rigs "
      "(docs/ARMS-FRONT-LAYER-LAW.md). Behind only authored reason.\n"
      "- Ep1 audit docs/story/EP01-APPROVED-CUTS-AUDIT-DEC20.md, next-scene proof pending verdict.\n")
    for name,txt in [('AGENT_COMMS.md',comms2),('AGENTS.md',agents2),('HANDOFF.md',hand2),('RIG.md',rig2)]:
        open(f'{ROOT}/{name}','w').write(txt)
    allf=files+[('AGENT_COMMS.md',f'{ROOT}/AGENT_COMMS.md'),('AGENTS.md',f'{ROOT}/AGENTS.md'),
                ('docs/HANDOFF-PICKUP-DEC20.md',f'{ROOT}/HANDOFF.md'),
                ('docs/RIG-APPROVAL-STATUS-DEC20.md',f'{ROOT}/RIG.md')]
    tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree=[]
    for dest,src in allf:
        data=open(src,'rb').read()
        blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
        tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']}); print(dest,len(data),flush=True)
    nt=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',inp=json.dumps({'base_tree':tree_sha,'tree':tree}))['sha']
    msg=("ARMS-FRONT LAW APPROVED all rigs + Ep1 Immortal Qombat audit/next-scene proof\n\n"
         "Owner Dec20 17:49 CST approved arms-front sweep, law anatomical layering behind only "
         "authored reason. Ep1 approved cuts audit, handoff pickup, 8s arena proof from fight-v2 "
         "NOT APPROVED, verbatim turn.")
    commit=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',inp=json.dumps({'message':msg,'tree':nt,'parents':[head]}))['sha']
    r=subprocess.run(['gh','api',f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-'],input=json.dumps({'sha':commit,'force':False}),capture_output=True,text=True)
    if r.returncode==0:
        print('LANDED',commit); print('VERIFY',gh(f'repos/{REPO}/branches/main')['commit']['sha'])
        s=base64.b64decode(gh(f'repos/{REPO}/contents/docs/ARMS-FRONT-LAYER-LAW.md?ref={commit}')['content']).decode()
        assert 'APPROVED owner Dec 20 17:49' in s; print('READBACK OK',len(s)); break
    print('retry',r.stderr[:200])
else: raise SystemExit('land failed')
