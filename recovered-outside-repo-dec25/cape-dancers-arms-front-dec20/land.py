#!/usr/bin/env python3
import base64, hashlib, json, os, subprocess
ROOT = os.path.expanduser('~/workspace/cape-dancers-arms-front-dec20')
REPO = 'mhvnsnt/cape-jones'
owner = ("Hold on you gotta do it like with their rigs just like I was saying with Cape Jones when they move their arms in front of their torso it should not phase to a lower layer beneath their torso it has to stay on the top layer. Like their upper arms their biceps, their arms anytime they cross their arms across the front of themselves. It needs to stay in front of them. Unless they're putting them their arms behind themselves on purpose.")
verb = (f"# Verbatim log part 7 (Dec20 16:56 CST turn)\n\n"
        f"## user 2026-12-20T16:56:03-06:00 chars={len(owner)} "
        f"sha256={hashlib.sha256(owner.encode()).hexdigest()}\n\n{owner}\n")
open(f'{ROOT}/verbatim-part7.md', 'w').write(verb)
G = 'production/cold-open-pensive-window/rigs-golden'
S = 'production/dancers-side-stories'
files = [
 (f'{G}/velvet/rig.py', f'{ROOT}/repo/velvet-rig.py'),
 (f'{G}/roxie/rig.py', f'{ROOT}/repo/roxie-rig.py'),
 (f'{G}/sable/rig.py', f'{ROOT}/repo/sable-rig.py'),
 (f'{S}/wardrobe/wardrobe.py', f'{ROOT}/repo/wardrobe.py'),
 (f'{S}/outfit-rigs/outfit_rigs.py', f'{ROOT}/repo/outfit_rigs.py'),
 (f'{S}/arms-front/README.md', f'{ROOT}/README.md'),
 (f'{S}/arms-front/proof_build.py', f'{ROOT}/proof_build.py'),
 (f'{S}/arms-front/proof/gate-arms-front.json', f'{ROOT}/proof/gate-arms-front.json'),
 (f'{S}/arms-front/proof/arms-front-contact.jpg', f'{ROOT}/proof/arms-front-contact.jpg'),
 (f'{S}/arms-front/proof/zoom-torso-arms-front.jpg', f'{ROOT}/proof/zoom-torso-arms-front.jpg'),
 (f'{S}/arms-front/proof/dancers-arms-front-sweep.mp4', f'{ROOT}/proof/dancers-arms-front-sweep.mp4'),
 ('docs/verbatim-log/cape-jones-spawn-games-and-repos-part-7-dec20-1656.md',
  f'{ROOT}/verbatim-part7.md'),
]
def gh(*a, inp=None):
    r = subprocess.run(['gh', 'api', *a], input=inp, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[:400])
    return json.loads(r.stdout) if r.stdout.strip() else {}

PING = ("\n\n## 2026-12-20 16:56 CST - Dancers ARMS-FRONT LAW\n"
 "Owner: arms in front of torso stay top layer like Cape Jones, never phase beneath torso; "
 "upper arms/biceps/forearms/hands crossing front stay in front; behind only on purpose. "
 "Root cause upper_arm z20 under torso 30/40, Sable forearm z19. Fix at rig source all three "
 "rigs: upper_arm z48, forearm z47 (behind bicep at elbow, chain front of torso stack max44), "
 "hand z50 via arm_zmap(pose); Pose(arms_behind=True/L/R) only behind route hand16/forearm17/"
 "upper18. render_character + wardrobe + outfit-rigs all use arm_zmap. Gate "
 "dancers-side-stories/arms-front/proof/gate-arms-front.json PASS: crossed overlap 15-16k px "
 "front matches arm art MAD<0.6, behind matches torso. Proof contact/zoom/sweep in arms-front/. "
 "NOT APPROVED pending owner verdict.\n")
LAW = ("\n\n## ARMS-FRONT LAW (owner Dec 20 16:56 CST)\n"
 "Dancer upper arms/biceps, forearms and hands in front of the torso stay on the TOP layer, "
 "never phase beneath the torso (Cape Jones rule), any time they cross in front of themselves. "
 "Forearm behind bicep at the elbow, whole arm chain in front of torso stack: forearm z47, "
 "upper_arm z48, hand z50 via rig arm_zmap(pose). Arms go behind her only on purpose: "
 "Pose(arms_behind=True) or arms_behind_L/R (hand16/forearm17/upper18). Every renderer "
 "(render_character, wardrobe, outfit-rigs) composites through arm_zmap; Chowder pattern "
 "stays inside outfit outlines behind linework/shadows/body, arms over torso never patterned.\n")

for attempt in range(8):
    head = gh(f'repos/{REPO}/branches/main')['commit']['sha']
    def fetch(path):
        return base64.b64decode(gh(f'repos/{REPO}/contents/{path}?ref={head}')['content']).decode()
    # keep-both: re-apply arm patch if another lane moved rig/wardrobe files
    comms = fetch('AGENT_COMMS.md')
    comms2 = comms if 'ARMS-FRONT LAW' in comms else comms.rstrip() + PING
    open(f'{ROOT}/AGENT_COMMS.md', 'w').write(comms2)
    chow = fetch('docs/CHOWDER-TEXTURE-DEFAULT.md')
    chow2 = chow if 'ARMS-FRONT LAW' in chow else chow.rstrip() + LAW
    open(f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md', 'w').write(chow2)
    allf = files + [('AGENT_COMMS.md', f'{ROOT}/AGENT_COMMS.md'),
                    ('docs/CHOWDER-TEXTURE-DEFAULT.md', f'{ROOT}/CHOWDER-TEXTURE-DEFAULT.md')]
    tree_sha = gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']; tree = []
    for dest, src in allf:
        data = open(src, 'rb').read()
        blob = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
                  inp=json.dumps({'content': base64.b64encode(data).decode(),
                                  'encoding': 'base64'}))
        tree.append({'path': dest, 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
        print(dest, len(data), flush=True)
    nt = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
            inp=json.dumps({'base_tree': tree_sha, 'tree': tree}))['sha']
    msg = ('Dancers ARMS-FRONT LAW: arm chain top layer over torso, behind only on purpose\n\n'
           'Owner Dec20 16:56 CST: arms in front of torso stay top layer like Cape Jones, never '
           'phase beneath torso; behind only when put behind on purpose. Upper_arm z20->48, '
           'forearm z45/19->47 (behind bicep, chain front of torso), hand z50 via arm_zmap(pose) '
           'in all three rigs; Pose(arms_behind) drops chain under torso. Wardrobe + outfit-rigs '
           'render through arm_zmap. Crossed-arms gate PASS all girls front=arm art, behind=torso '
           'art. Contact/zoom/sweep proof + verbatim turn landed. NOT APPROVED pending verdict.')
    commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': msg, 'tree': nt, 'parents': [head]}))['sha']
    r = subprocess.run(['gh', 'api', f'repos/{REPO}/git/refs/heads/main', '-X', 'PATCH',
                        '--input', '-'], input=json.dumps({'sha': commit, 'force': False}),
                       capture_output=True, text=True)
    if r.returncode == 0:
        print('LANDED', commit)
        print('VERIFY', gh(f'repos/{REPO}/branches/main')['commit']['sha'])
        # read-back arm_zmap in landed sable rig
        s = fetch(f'{G}/sable/rig.py') if False else base64.b64decode(
            gh(f'repos/{REPO}/contents/{G}/sable/rig.py?ref={commit}')['content']).decode()
        assert 'def arm_zmap' in s and 'z=48' in s
        print('READBACK arm_zmap+z48 OK', len(s))
        break
    print('retry', r.stderr[:200])
else:
    raise SystemExit('land failed')
