import math
import numpy as np

def q(axis, deg):
    a = math.radians(deg) / 2
    v = np.zeros(3); v[axis] = math.sin(a)
    return np.array([*v, math.cos(a)])

# Node map from GLB audit:
# L: Shoulder(clavicle/scapula)=113 Helper(deltoid/trap)=112 Arm=111 ForeArm=110 Hand=109
# R: Shoulder=135 Helper=134 Arm=133 ForeArm=132 Hand=131 ; Spine2=136 Neck=116 Head=115
# Fingers L index98/97/96 middle101/100/99 pinky103/102 ring106/105/104 thumb108/107
# Fingers R index119/118/117 middle122/121/120 pinky123/124? (123 pinky1,122? see audit) ring126/125/124 thumb130/129/128
L_FING = [(98,97,96),(101,100,99),(106,105,104),(103,102)]
R_FING = [(119,118,117),(122,121,120),(126,125,124),(123,124)]
# NOTE R pinky/ring share check in report; curl applied once via dict overwrite-safe list below
R_FING = [(119,118,117),(122,121,120),(127,126,125),(124,123)]

def arm_pose(rot, scale, side, elev, fore=0.0, hand=0.0, curl=0.0, thumb=0.0):
    """elev: total arm elevation deg (negative = raise, as original dance keys).
    Scapulohumeral rhythm: clavicle/scapula 30%, deltoid helper 20%, humerus 50%.
    Trapezius/deltoid corrective scale + biceps bulge scale on forearm flex."""
    if side == 'L':
        sh, hp, arm, fa, hd = 113, 112, 111, 110, 109
        fing, th = L_FING, (108,107)
    else:
        sh, hp, arm, fa, hd = 135, 134, 133, 132, 131
        fing, th = R_FING, (130,129,128)
    rot[sh] = q(2, elev * 0.30)          # clavicle + scapula upward rotation
    rot[hp] = q(2, elev * 0.20)          # deltoid/trapezius helper follows
    rot[arm] = q(2, elev * 0.50)         # humerus remainder
    rot[fa] = q(2, fore)
    rot[hd] = q(2, hand)
    lift = min(1.0, abs(elev) / 150.0)
    scale[hp] = [1 + 0.10*lift, 1 + 0.06*lift, 1 + 0.10*lift]   # deltoid/trap corrective
    flex = min(1.0, abs(fore) / 90.0)
    scale[arm] = [1 + 0.13*flex, 1.0, 1 + 0.13*flex]            # biceps bulge on flex
    scale[fa] = [1 + 0.06*flex, 1.0, 1 + 0.06*flex]
    for chain in fing:
        for j, node in enumerate(chain):
            rot[node] = q(0, curl * (1.0 if j == 0 else 0.8 if j == 1 else 0.55))
    for j, node in enumerate(th):
        # thumb opposition: rotate toward palm (Z) + curl (X) combined via Z primary
        rot[node] = q(2, thumb * (0.7 if j == 0 else 0.45)) if j < 2 else q(0, thumb*0.4)
    return rot, scale

def body_follow(rot, l_elev, r_elev, hips=0.0, head=0.0):
    # spine side-flex toward raised side, neck/head counter so head stays readable
    lean = (abs(r_elev) - abs(l_elev)) * 0.045
    rot[136] = q(2, lean)                # Spine2 / trapezius base
    rot[116] = q(2, -lean * 0.7)         # Neck counter
    rot[139] = q(2, hips)
    rot[115] = q(2, head)
    return rot
