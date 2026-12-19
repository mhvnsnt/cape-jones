#!/usr/bin/env python3
"""Dance / movement library for Velvet, Roxie, Sable (golden rigs).

Every dance made for the girls is saved here by name with approval status.
Movements are data (joint-angle functions of beat time), retargeted onto
whichever golden rig renders them -- rig upgrades never change a dance.

Library (2026-12-19):
  original-party-dance  V1/V2 movement (dancers.py dance_pose, Dec 18).
                        Owner Dec 19 05:02: keep, moving good. APPROVED.
                        Styles: Velvet 0 hip-sway arms-up, Roxie 1 hand-on-hip
                        shimmy, Sable 2 bounce arm-waves; phase offsets
                        0 / 0.5 / 1.0 beats; record-scratch freeze beat.
  golden-keyframe-dance Velvet golden keyframes (dance/dance.py K table),
                        phase-offset + mirrored. Velvet + Roxie rigs APPROVED
                        perfect Dec 19 05:00-05:01; dance NOT APPROVED yet.
  arms-up-sway          style 0 in unison. NOT APPROVED (new, library add).
  hand-on-hip-shimmy    style 1 in unison. NOT APPROVED.
  bounce-arm-waves      style 2 in unison. NOT APPROVED.
"""
import math

LIBRARY = {
    'original-party-dance': dict(
        status='APPROVED', source='V1/V2 dancers.py dance_pose (2026-12-18)',
        owner_words='keep V1/V2 dance movements, moving good (2026-12-19 05:02 CST)',
        styles={'velvet': 0, 'roxie': 1, 'sable': 2},
        phases={'velvet': 0.0, 'roxie': 0.5, 'sable': 1.0}, freeze_beat=(14.0, 15.0)),
    'golden-keyframe-dance': dict(
        status='NOT APPROVED', source='golden dance.py keyframe table K (2026-12-19)',
        styles={'velvet': 'K', 'roxie': 'K', 'sable': 'K'},
        phases={'velvet': 0.5, 'roxie': 0.0, 'sable': 1.0}),
    'arms-up-sway': dict(status='NOT APPROVED', source='original style 0 unison',
                         styles={'velvet': 0, 'roxie': 0, 'sable': 0},
                         phases={'velvet': 0.0, 'roxie': 0.0, 'sable': 0.0}),
    'hand-on-hip-shimmy': dict(status='NOT APPROVED', source='original style 1 unison',
                               styles={'velvet': 1, 'roxie': 1, 'sable': 1},
                               phases={'velvet': 0.0, 'roxie': 0.0, 'sable': 0.0}),
    'bounce-arm-waves': dict(status='NOT APPROVED', source='original style 2 unison',
                             styles={'velvet': 2, 'roxie': 2, 'sable': 2},
                             phases={'velvet': 0.0, 'roxie': 0.0, 'sable': 0.0}),
}

def dance_pose(t, phase=0.0, style=0, energy=1.0, freeze=None):
    """Verbatim V1/V2 movement (dancers.py). t in beats, 2 beats/sec."""
    if freeze is not None:
        return dict(freeze)
    b = (t + phase) * math.pi
    sway = math.sin(b) * 34 * energy
    bounce = (abs(math.sin(b)) * -18 + 9) * energy
    p = dict(hip_x=sway, bounce=bounce, lean=-math.sin(b) * 5 * energy,
             head=math.sin(b + 0.6) * 8,
             hair_swing=math.sin(b - 0.8) * 22 * energy, smile=0.8)
    if style == 0:
        p.update(uaL=-150 + math.sin(b) * 15, faL=-25, uaR=150 + math.sin(b) * 15, faR=25)
    elif style == 1:
        p.update(uaL=-35, faL=110, uaR=165 + math.sin(b * 2) * 10, faR=20 + math.sin(b * 2) * 25)
    else:
        p.update(uaL=-80 + math.sin(b * 2) * 40, faL=-40, uaR=80 + math.sin(b * 2 + 1) * 40, faR=40)
    p.update(thL=8 + math.sin(b) * 6, shLk=-4 - max(0, math.sin(b)) * 14,
             thR=-6 + math.sin(b) * 6, shRk=6 + max(0, -math.sin(b)) * 14)
    return p

def retarget(mod, p, pelvis):
    """Original dance_pose dict -> golden rig Pose. Feet planted (ankle IK
    targets at neutral), hips sway/bounce over them, arms FK by the
    original joint angles (golden angles: positive clockwise, arms drawn
    hanging; V1/V2 ua/fa use the same convention)."""
    spec = mod.SPEC
    pose = mod.Pose(pelvis=(pelvis[0] + p['hip_x'] / spec['scale'] * 0.55,
                            pelvis[1] + p['bounce'] / spec['scale'] * 0.55),
                    angles=dict(lower_torso=p['lean'] * 0.6,
                                upper_torso=p['lean'],
                                neck=p['head'] * 0.4, head=p['head'],
                                back_hair=-p['hair_swing'] * 0.35,
                                front_hair=p['hair_swing'] * 0.18,
                                necklace=p['hair_swing'] * 0.5,
                                upper_arm_L=p['uaL'], forearm_L=p['faL'], upper_arm_R=p['uaR'], forearm_R=p['faR'],
                                thigh_L=p['thL'], calf_L=p['shLk'],
                                thigh_R=p['thR'], calf_R=p['shRk']),
                    hand_L='open', hand_R='open',
                    hand_ang_L=-20, hand_ang_R=20, mouth='E')
    if 'E' not in spec['mouth_swaps']:
        pose.mouth = 'smile' if 'smile' in spec['mouth_swaps'] else 'rest'
    # wrist IK targets from the original joint angles: hand placement is
    # exactly the V1/V2 movement, elbow solved by the golden rig
    W, _ = mod.transforms(pose)
    for side, ua, fa in (('L', p['uaL'], p['faL']), ('R', p['uaR'], p['faR'])):
        sh = mod.apply(W['upper_torso'], spec['pieces']['upper_torso']['joints'][f'shoulder_{side}'])
        l1 = mod.SEG[f'upper_arm_{side}->elbow']; l2 = mod.SEG[f'forearm_{side}->wrist']
        d1 = (math.sin(math.radians(ua)), math.cos(math.radians(ua)))
        d2 = (math.sin(math.radians(ua + fa)), math.cos(math.radians(ua + fa)))
        setattr(pose, f'wrist_{side}',
                (sh[0] + l1 * d1[0] + l2 * d2[0], sh[1] + l1 * d1[1] + l2 * d2[1]))
    # planted heels: ankle targets under the neutral pelvis, not the sway
    adx, ady = spec.get('ankle_dx', 92), spec.get('ankle_dy', 446)  # Velvet golden values
    pose.ankle_L = (pelvis[0] - adx, pelvis[1] + ady)
    pose.ankle_R = (pelvis[0] + adx, pelvis[1] + ady)
    return pose
