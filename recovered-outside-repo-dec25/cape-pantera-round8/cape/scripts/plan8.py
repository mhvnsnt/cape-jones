import numpy as np
from core8 import OUT
PLAN={
 'idle_r6_clothsim':('idle_r6_clothsim',1,3.0,0.15,'hunched'),
 'walk_clean_r6_clothsim':('walk_clean_r6_clothsim',1,3.5,0.3,'hunched'),
 'run_r6_clothsim':('run_r6_clothsim',1,3.5,0.6,'hunched'),
 'talk_gesture_r6_clothsim':('talk_gesture_r6_clothsim',4,6.0,0.3,'hunched'),
 'walk_default_r6':('walk_default_r6',1,3.5,0.15,'hunched'),
 'idle_default_r6':('idle_default_r6',1,3.5,0.15,'hunched'),
 'campy walk':('campy walk',1,3.5,0.15,'hunched'),
 'walk_default_r7':('walk_default_r6',1,3.0,0.15,'upright'),
 'campy walk_r7':('campy walk',1,3.0,0.15,'upright'),
 'idle_default_r7':('idle_default_r6',1,3.0,0.15,'upright'),
 'wave_r7':('talk_gesture_r6_clothsim',4,6.0,0.3,'hunched'),
 'react_laugh_r7':('talk_gesture_r6_clothsim',4,6.0,0.3,'hunched'),
 'stance_jojo_leanback_armsfolded_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
 'stance_hunchforward_armsfolded_r7':('idle_r6_clothsim',1,4.0,0.2,'hunched'),
 'stance_hand_on_hip_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
 'stance_heroic_hands_on_hips_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
 'stance_jojo_point_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
}
def make_basis(core,family):
    dirs=np.load(f'{OUT}/reports/dirs_{family}.npy')
    centers=[]
    for xx in (-0.29,-0.20,0.20,0.29):
        for y in (1.30,1.40,1.49): centers.append([xx,y,0.07])
    for xx in (-0.12,0.0,0.12):
        centers.append([xx,1.46,0.10]); centers.append([xx,1.36,0.12])
    centers=np.array(centers); sigma=0.075; amp=0.05
    taper=np.clip((core.pos[:,1]-0.90)/0.35,0,1); taper=taper*taper*(3-2*taper)
    return np.array([(np.exp(-(np.linalg.norm(core.pos-c,axis=1)/sigma)**2)*taper*amp)[:,None]*dirs
                     for c in centers])
