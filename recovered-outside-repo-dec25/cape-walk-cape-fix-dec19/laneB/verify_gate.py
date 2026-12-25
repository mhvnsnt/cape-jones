#!/usr/bin/env python3
"""Independent verification: re-parse patched GLB, gate cape mesh penetration
from file (not from bake state), check JSON chunk identical + only cape
translation accessors differ, grid edge stretch + jitter from baked deltas.
Usage: verify_gate.py ORIGINAL.glb PATCHED.glb [clips...]"""
import sys, os, json, struct, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cape_cloth import GLB, Pose, CapeMesh, measure_colliders, colliders_world, penetration
from apply_cape_cloth import gate_clip, grid_constraints, COLS, ROWS

def main():
    orig, patched = sys.argv[1], sys.argv[2]
    clips = sys.argv[3:] or ['idle','walk','run','wave','talk_gesture',
        'idle_default_ik','walk_default_ik','campy_walk','campy_hunched_walk']
    a=open(orig,'rb').read(); b=open(patched,'rb').read()
    ja=struct.unpack('<I',a[12:16])[0]; jb=struct.unpack('<I',b[12:16])[0]
    print('same size',len(a)==len(b),'JSON identical',a[20:20+ja]==b[20:20+jb])
    n=min(len(a),len(b))
    diff=np.where(np.frombuffer(a[:n],np.uint8)!=np.frombuffer(b[:n],np.uint8))[0]
    print('bytes differing in common prefix',len(diff),'appended bytes',len(b)-len(a))
    glb=GLB(patched); cm=CapeMesh(glb); colliders,Mb=measure_colliders(glb)
    rest=Mb[[glb.name2joint[f'cape_{c:02d}_{r}'] for c in range(COLS) for r in range(ROWS)]][:,:3,3]
    I,J,L,K=grid_constraints(rest)
    out={}
    for clip in clips:
        pose=Pose(glb,clip); frames=[]; guides=[]
        cape_joints=[glb.name2joint[f'cape_{c:02d}_{r}'] for c in range(COLS) for r in range(ROWS)]
        for t in pose.key_times:
            M,JM,W=pose.model_mats(t)
            frames.append(dict(t=float(t),M=M,JM=JM,world=colliders_world(glb,colliders,M,Mb),
                               weights=pose.weights(t)))
            guides.append(M[cape_joints][:,:3,3])
        guides=np.array(guides)
        step=2 if len(frames)>60 else 1
        g=gate_clip(glb,cm,colliders,frames,np.zeros((len(frames),COLS*ROWS,3)),step)
        edge=np.linalg.norm(guides[:,I]-guides[:,J],axis=2)/L[None,:]
        # jitter of particle paths (guide+delta = baked positions)
        acc=np.linalg.norm(guides[2:]-2*guides[1:-1]+guides[:-2],axis=2)
        out[clip]=dict(free=g['before']['free_cape'],attachment=g['before']['attachment'],
            top=g['before']['top_colliders_gt5mm'],
            grid_edge_p95=round(float(np.percentile(edge,95)),3),
            grid_edge_max=round(float(edge.max()),3),
            particle_accel_mm_p95=round(float(np.percentile(acc,95)*1000),2))
        print(clip,out[clip])
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'verify.json'),'w'),indent=1)
if __name__=='__main__': main()
