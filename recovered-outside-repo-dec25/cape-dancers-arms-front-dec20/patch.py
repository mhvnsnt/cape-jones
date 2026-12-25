#!/usr/bin/env python3
"""ARMS-FRONT LAW (owner Dec20 16:56 CST): dancer upper arms/biceps,
forearms and hands crossing in front of the torso stay on the TOP layer,
never phase to a lower layer beneath the torso (Cape Jones rule). Only
exception: arms put behind herself ON PURPOSE via Pose(arms_behind=True)
or arms_behind_L/R. Forearm stays behind bicep at the elbow (Sable
standard Dec20 12:44) while the whole arm chain stays in front of torso.
Front z: forearm 47, upper_arm 48, hand 50 (torso stack max 44).
Behind z: hand 16, forearm 17, upper_arm 18 (under torso 30/40, legs)."""
import re, os
ROOT = os.path.expanduser('~/workspace/cape-dancers-arms-front-dec20/repo')

HELPER = '''
# ARMS-FRONT LAW (owner Dec20 16:56 CST, Cape Jones rule): upper arms/
# biceps, forearms and hands in front of the torso stay TOP layer, never
# phase beneath the torso. Forearm behind bicep at elbow (Sable standard)
# but whole arm chain in front of torso stack (max z44): forearm 47,
# upper_arm 48, hand 50. Only Pose(arms_behind=True / arms_behind_L/R)
# puts an arm behind her on purpose: hand 16, forearm 17, upper_arm 18.
ARM_Z_FRONT = dict(forearm=47, upper_arm=48, hand=50)
ARM_Z_BEHIND = dict(hand=16, forearm=17, upper_arm=18)
def arm_zmap(pose, zmap=None):
    zmap = dict(zmap) if zmap else {n: p['z'] for n, p in SPEC['pieces'].items()}
    for side in ('L', 'R'):
        behind = getattr(pose, f'arms_behind_{side}', None)
        if behind is None: behind = getattr(pose, 'arms_behind', False)
        z = ARM_Z_BEHIND if behind else ARM_Z_FRONT
        zmap[f'upper_arm_{side}'] = z['upper_arm']
        zmap[f'forearm_{side}'] = z['forearm']
        zmap[f'hand_{side}'] = z['hand']
    return zmap

'''

for fn in ('velvet-rig.py', 'roxie-rig.py', 'sable-rig.py'):
    p = f'{ROOT}/{fn}'; s = open(p).read(); orig = s
    # SPEC z: upper_arm 20 -> 48, forearm 45/19 -> 47 (all specs in file)
    s = re.sub(r"('upper_arm_[LR]': dict\([^)]*?z=)20", r"\g<1>48", s)
    s = re.sub(r"('forearm_[LR]': dict\([^)]*?z=)(45|19)", r"\g<1>47", s)
    s = s.replace('# sensed prox centroid x; BEHIND bicep z20 (owner Dec20)',
                  '# sensed prox centroid x; behind bicep, arm chain front of torso (owner Dec20 16:56)')
    # Pose flags
    s = s.replace("self.wrist_L = kw.get('wrist_L'); self.wrist_R = kw.get('wrist_R')",
        "self.wrist_L = kw.get('wrist_L'); self.wrist_R = kw.get('wrist_R')\n"
        "        # arms front of torso top layer default; behind only on purpose\n"
        "        self.arms_behind = kw.get('arms_behind', False)\n"
        "        self.arms_behind_L = kw.get('arms_behind_L')\n"
        "        self.arms_behind_R = kw.get('arms_behind_R')")
    # helper before render_character
    assert 'def arm_zmap' not in s
    s = s.replace('\ndef render_character(', HELPER + 'def render_character(', 1)
    # render_character zmap
    s = s.replace("    zmap = {n: p['z'] for n, p in SPEC['pieces'].items()}\n"
                  "    zmap.update(hand_L=46, hand_R=46, mouth=65)",
                  "    zmap = arm_zmap(pose)\n    zmap.update(mouth=65)")
    assert s != orig and 'arm_zmap(pose)' in s, fn
    # no arm piece left under torso in any SPEC
    for m in re.finditer(r"'(upper_arm|forearm)_[LR]': dict\([^)]*?z=(\d+)", s):
        assert int(m.group(2)) > 44, (fn, m.group(0))
    open(p, 'w').write(s); print(fn, 'patched')

for fn in ('wardrobe.py', 'outfit_rigs.py'):
    p = f'{ROOT}/{fn}'; s = open(p).read(); orig = s
    s = s.replace("    zmap = {n: p['z'] for n, p in mod.SPEC['pieces'].items()}\n"
                  "    zmap.update(hand_L=46, hand_R=46, mouth=65)",
                  "    # ARMS-FRONT LAW owner Dec20 16:56: arm chain top layer over\n"
                  "    # torso unless Pose arms_behind on purpose (rig arm_zmap)\n"
                  "    zmap = mod.arm_zmap(pose)\n    zmap.update(mouth=65)")
    assert s != orig and 'mod.arm_zmap(pose)' in s, fn
    open(p, 'w').write(s); print(fn, 'patched')
print('OK')
