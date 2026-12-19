#!/usr/bin/env python3
"""Bake cape cloth collision into a GLB: XPBD/PBD sim on the 11x8 cape bone
grid vs measured bone colliders (capsules/ellipsoids/spheres), baked as
cape-bone translation-channel edits. No new morphs, no structural change:
WARNING: source cape translation accessors are SHARED across clip families;
this in-place write is only safe for single-clip-family tests. Production
route: bake with --baked, then finalize_glb.py appends de-shared accessors.

Usage: apply_cape_cloth.py IN.glb OUT.glb [--clips idle,walk,...]
       [--inflate-mm N] [--gate gate.json] [--spec collider-spec.json]
       [--baked baked.npz]
"""
import sys, os, json, math, argparse, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cape_cloth import (GLB, Pose, CapeMesh, measure_colliders, colliders_world,
                        penetration, penetration_push, push_out, push_out_biased, bind_model_mats)

COLS, ROWS = 11, 8
PARAMS = dict(
    substeps=5, solver_rounds=2, gravity_z=-3.0, velocity_damping_per_s=2.0,
    guide_attract_per_row=[1.0,0.35,0.18,0.10,0.10,0.10,0.10,0.10],
    structural_stiffness=0.9, shear_stiffness=0.45, bend_stiffness=0.25,
    friction_mu=0.55, gate_margin_m=0.003, thickness_m=0.003,
    pin_row=0, back_bias=1.4,
    note='guide = authored cape bone animation (input-attract, cf. Maya nCloth '
         'input attract / UE cloth anim-drive); colliders override guide on contact')

def grid_constraints(rest):
    cons=[]  # (i,j,rest_len,stiffness,kind)
    def idx(c,r): return c*ROWS+r
    for c in range(COLS):
        for r in range(ROWS):
            if c+1<COLS: cons.append((idx(c,r),idx(c+1,r),PARAMS['structural_stiffness']))
            if r+1<ROWS: cons.append((idx(c,r),idx(c,r+1),PARAMS['structural_stiffness']))
            if c+1<COLS and r+1<ROWS:
                cons.append((idx(c,r),idx(c+1,r+1),PARAMS['shear_stiffness']))
                cons.append((idx(c+1,r),idx(c,r+1),PARAMS['shear_stiffness']))
            if c+2<COLS: cons.append((idx(c,r),idx(c+2,r),PARAMS['bend_stiffness']))
            if r+2<ROWS: cons.append((idx(c,r),idx(c,r+2),PARAMS['bend_stiffness']))
    I=np.array([c[0] for c in cons]); J=np.array([c[1] for c in cons])
    L=np.linalg.norm(rest[I]-rest[J],axis=1); K=np.array([c[2] for c in cons])
    return I,J,L,K

def solve_constraints(x,I,J,L,K,pinned):
    d=x[J]-x[I]; dist=np.maximum(np.linalg.norm(d,axis=1),1e-9)
    corr=(d/dist[:,None])*(((dist-L)/2.0)*K)[:,None]
    w=np.where(pinned,0.0,1.0)
    # Jacobi accumulation, pinned endpoints take no correction (other takes double)
    ci=corr*np.where(pinned[J],2.0,1.0)[:,None]*w[I][:,None]
    cj=-corr*np.where(pinned[I],2.0,1.0)[:,None]*w[J][:,None]
    dx=np.zeros_like(x); cnt=np.zeros(len(x))
    np.add.at(dx,I,ci); np.add.at(dx,J,cj)
    np.add.at(cnt,I,1); np.add.at(cnt,J,1)
    return x+dx/np.maximum(cnt,1)[:,None]*2.0

def simulate(glb,clip,colliders,Mb,inflate):
    pose=Pose(glb,clip); times=pose.key_times
    cape_joints=[glb.name2joint[f'cape_{c:02d}_{r}'] for c in range(COLS) for r in range(ROWS)]
    frames=[]
    for t in times:
        M,JM,W=pose.model_mats(t)
        guide=M[cape_joints][:,:3,3].copy()
        world=colliders_world(glb,colliders,M,Mb)
        # character back dir: bind front +Y carried by Hips delta, horizontal
        jh=glb.name2joint['Hips']; D=M[jh]@np.linalg.inv(Mb[jh])
        front=D[:3,:3]@np.array([0,1,0.]); front[2]=0
        front/=np.linalg.norm(front)+1e-9
        frames.append(dict(t=float(t),M=M,JM=JM,guide=guide,world=world,
                           back=-front,hips=M[jh][:3,3].copy(),weights=pose.weights(t),
                           parent_R=M[glb.name2joint['Spine2']][:3,:3].copy()))
    # rest grid from bind cape bone positions; init = bind grid carried by Spine2 delta
    rest=Mb[cape_joints][:,:3,3].copy()
    I,J,L,K=grid_constraints(rest)
    pinned=np.zeros(COLS*ROWS,bool); pinned[0::ROWS]=True  # row 0 (r=0) each column
    attract=np.array([PARAMS['guide_attract_per_row'][r] for c in range(COLS) for r in range(ROWS)])
    js2=glb.name2joint['Spine2']
    D0=frames[0]['M'][js2]@np.linalg.inv(Mb[js2])
    x=(D0[:3,:3]@rest.T).T+D0[:3,3]
    x[pinned]=frames[0]['guide'][pinned]
    vel=np.zeros_like(x); deltas=[]; stats=[]
    margin=PARAMS['gate_margin_m']+inflate
    frames=[frames[0]]*12+frames  # pre-roll settle (not recorded)
    for fi,fr in enumerate(frames):
        dt=(times[fi-12]-times[fi-13]) if fi>12 else (times[1]-times[0] if len(times)>1 else 1/30)
        dt=float(np.clip(dt,1/240,1/10)); h=dt/PARAMS['substeps']
        for s in range(PARAMS['substeps']):
            vel[:,2]+=PARAMS['gravity_z']*h
            vel*=max(0.0,1.0-PARAMS['velocity_damping_per_s']*h)
            x_prev=x.copy(); x=x+vel*h
            x[pinned]=fr['guide'][pinned]
            hit=np.zeros(len(x),bool); normals=np.zeros_like(x)
            for rnd in range(PARAMS['solver_rounds']):
                x=x+(fr['guide']-x)*attract[:,None]
                x[pinned]=fr['guide'][pinned]
                x=solve_constraints(x,I,J,L,K,pinned)
                x[pinned]=fr['guide'][pinned]
                x,hit,normals=push_out_biased(x,fr['world'],margin,fr['back'])
                # back-plane constraint: cape rows>=3 may not cross to the front
                # of the hips plane (prevents guide tunneling through thighs)
                rel=(x-fr['hips'])@fr['back']
                lim=np.array([-1,-0.04,-0.04,0,0,0,0,0]*COLS)
                bad=rel<lim
                if bad.any(): x[bad]+=fr['back'][None,:]*(lim[bad]-rel[bad])[:,None]
                x[pinned]=fr['guide'][pinned]
            vel=(x-x_prev)/h
            if hit.any():  # Coulomb-ish friction: damp tangential velocity on contact
                vn=np.sum(vel*normals,axis=1,keepdims=True)
                vt=vel-vn*normals
                vel=np.where(hit[:,None],vn*normals+vt*(1-PARAMS['friction_mu']),vel)
                vel=np.where(hit[:,None]& (vn>0),vel-vn*normals,vel)  # no inward vel
        if fi<12: continue
        deltas.append(x-fr['guide'])
        edge=np.linalg.norm(x[I]-x[J],axis=1)/np.maximum(L,1e-9)
        stats.append(dict(edge_p95=float(np.percentile(edge,95)),edge_max=float(edge.max()),
                          delta_max_mm=float(np.linalg.norm(x-fr['guide'],axis=1).max()*1000),
                          delta_mean_mm=float(np.linalg.norm(x-fr['guide'],axis=1).mean()*1000)))
    return pose,frames[12:],np.array(deltas),stats

def gate_clip(glb,cm,colliders,frames,deltas,step):
    """Mesh-vertex penetration before/after. After = JM translation += bone delta."""
    cape_joints=[glb.name2joint[f'cape_{c:02d}_{r}'] for c in range(COLS) for r in range(ROWS)]
    res={}
    for label,use_delta in [('before',False),('after',True)]:
        deps=[]; whichs=[]
        for fi in range(0,len(frames),step):
            fr=frames[fi]; JM=fr['JM'].copy()
            if use_delta: JM[cape_joints,:3,3]+=deltas[fi]
            sk=cm.skin(JM,fr['weights'])
            dep,which=penetration(sk,fr['world'],PARAMS['gate_margin_m'])
            deps.append(dep); whichs.append(which)
        dep=np.concatenate(deps); which=np.concatenate(whichs)
        free=np.tile(~cm.attachment,len(deps)); att=np.tile(cm.attachment,len(deps))
        def summ(mask):
            d=dep[mask]
            return dict(pen_pct=round(float(100*(d>0).mean()),3),
                        pen_gt5mm_pct=round(float(100*(d>0.005).mean()),3),
                        max_depth_mm=round(float(d.max()*1000),2),
                        p99_depth_mm=round(float(np.percentile(d,99)*1000),2),
                        mean_depth_mm=round(float(d.mean()*1000),3))
        top=collections.Counter([colliders[i]['name'] for i in which[dep>0.005]]).most_common(5)
        res[label]=dict(all=summ(np.ones(len(dep),bool)),free_cape=summ(free),
                        attachment=summ(att),top_colliders_gt5mm=top,
                        frames_gated=len(deps))
    return res


def smooth_field(d):
    """Grid + temporal smoothing of delta field (F,88,3)."""
    g=d.reshape(len(d),COLS,ROWS,3).copy()
    for _ in range(2):
        avg=g.copy(); cnt=np.ones(g.shape[:3])
        avg[:,:-1]+=g[:,1:]; avg[:,1:]+=g[:,:-1]; avg[:,:,:-1]+=g[:,:,1:]; avg[:,:,1:]+=g[:,:,:-1]
        cnt[:,:-1]+=1; cnt[:,1:]+=1; cnt[:,:,:-1]+=1; cnt[:,:,1:]+=1
        g=0.8*g+0.2*(avg/cnt[:,:,:,None])
    d=g.reshape(len(d),COLS*ROWS,3)
    for _ in range(2):
        if len(d)>2: d[1:-1]=0.5*d[1:-1]+0.25*(d[:-2]+d[2:])
    d[:,0::ROWS]=0.0
    return d

def mesh_correction(glb,cm,frames,deltas,step,iters=5):
    """Iteratively add per-bone correction from actual skinned mesh push-out.
    Bone particles sit ~10cm from mesh surface (morphs/skin rotation), so the
    sim alone cannot clear the mesh; this drives mesh penetration to ~0."""
    cape_joints=[glb.name2joint[f'cape_{c:02d}_{r}'] for c in range(COLS) for r in range(ROWS)]
    joint_to_particle={j:i for i,j in enumerate(cape_joints)}
    gated=list(range(0,len(frames),step))
    corr=np.zeros_like(deltas)
    # per-vert influence list restricted to cape joints
    sub=np.where(~cm.attachment)[0][::2]
    infl=[]
    for k in range(4):
        infl.append((cm.joints[sub,k],cm.weights[sub,k]))
    for it in range(iters):
        upd=np.zeros((len(gated),COLS*ROWS,3)); wsum=np.zeros((len(gated),COLS*ROWS))
        worst=0.0
        for gi,fi in enumerate(gated):
            fr=frames[fi]; JM=fr['JM'].copy(); JM[cape_joints,:3,3]+=deltas[fi]+corr[fi]
            sk=cm.skin(JM,fr['weights'],idx=sub)
            dep,push,which=penetration_push(sk,fr['world'],PARAMS['gate_margin_m']+0.004,back_dir=fr['back'])
            m=dep>0; worst=max(worst,float(dep.max()))
            if not m.any(): continue
            for joints_k,weights_k in infl:
                pidx=np.array([joint_to_particle.get(j,-1) for j in joints_k[m]])
                ok=pidx>=0
                if not ok.any(): continue
                w=weights_k[m][ok]*(1.0+dep[m][ok]/0.02)
                np.add.at(upd[gi],pidx[ok],push[m][ok]*w[:,None]*1.6)
                np.add.at(wsum[gi],pidx[ok],w)
        step_upd=np.where(wsum[:,:,None]>1e-6,upd/np.maximum(wsum,1e-6)[:,:,None],0.0)
        # cap per-iteration step 70mm
        n=np.linalg.norm(step_upd,axis=2,keepdims=True)
        step_upd*=np.minimum(1.0,0.10/np.maximum(n,1e-9))
        # interpolate gated updates to all frames
        full=np.zeros_like(corr)
        for fi in range(len(frames)):
            if fi in gated: full[fi]=step_upd[gated.index(fi)]
            else:
                lo=max([g for g in gated if g<fi],default=gated[0])
                hi=min([g for g in gated if g>fi],default=gated[-1])
                u=0.0 if hi==lo else (fi-lo)/(hi-lo)
                full[fi]=step_upd[gated.index(lo)]*(1-u)+step_upd[gated.index(hi)]*u
        corr=corr+smooth_field(full)
        corr[:,0::ROWS]=0.0
        print(f'  correction iter {it}: worst free depth before update {worst*1000:.1f}mm',flush=True)
        if worst<0.004: break
    return corr

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--clips',default='idle,walk,run,wave,talk_gesture,idle_default_ik,walk_default_ik,campy_walk,campy_hunched_walk')
    ap.add_argument('--inflate-mm',type=float,default=6.0,
                    help='extra particle collision margin beyond gate margin (mesh between bones)')
    ap.add_argument('--gate'); ap.add_argument('--spec'); ap.add_argument('--baked')
    args=ap.parse_args()
    glb=GLB(args.inp); cm=CapeMesh(glb)
    colliders,Mb=measure_colliders(glb)
    clips=args.clips.split(',')
    inflate=args.inflate_mm/1000.0
    gate={'params':PARAMS,'inflate_mm':args.inflate_mm,'clips':{}}
    baked={}
    # collect channel edits: (accessor index) -> new values
    edits={}
    for clip in clips:
        pose,frames,deltas,stats=simulate(glb,clip,colliders,Mb,inflate)
        deltas=smooth_field(deltas)
        step=2 if len(frames)>60 else 1
        corr=mesh_correction(glb,cm,frames,deltas,step)
        deltas=smooth_field(deltas+corr)
        deltas=deltas+mesh_correction(glb,cm,frames,deltas,step,iters=2)
        g=gate_clip(glb,cm,colliders,frames,deltas,step)
        # jitter: frame-to-frame delta acceleration
        if len(deltas)>2:
            acc=np.linalg.norm(deltas[2:]-2*deltas[1:-1]+deltas[:-2],axis=2)
            g['delta_accel_mm_p95']=round(float(np.percentile(acc,95)*1000),2)
            g['delta_accel_mm_max']=round(float(acc.max()*1000),2)
        g['edge_p95_max']=round(max(s['edge_p95'] for s in stats),3)
        g['delta_max_mm']=round(max(s['delta_max_mm'] for s in stats),1)
        g['delta_mean_mm']=round(float(np.mean([s['delta_mean_mm'] for s in stats])),1)
        g['attachment_row_delta_mm']=round(float(np.linalg.norm(deltas[:,0::ROWS],axis=2).max()*1000),4)
        gate['clips'][clip]=g; baked[clip]=deltas
        print(clip,'free pen% before/after',g['before']['free_cape']['pen_pct'],'->',g['after']['free_cape']['pen_pct'],
              'maxmm',g['before']['free_cape']['max_depth_mm'],'->',g['after']['free_cape']['max_depth_mm'],
              'delta_max',g['delta_max_mm'],'edge_p95',g['edge_p95_max'],flush=True)
        # build translation edits
        anim=[a for a in glb.g['animations'] if a['name']==clip][0]
        chan={(c['target']['node'],c['target']['path']):c for c in anim['channels']}
        for ci in range(COLS):
            for r in range(ROWS):
                if r==0: continue
                node=glb.name2node[f'cape_{ci:02d}_{r}']
                c=chan[(node,'translation')]; s=anim['samplers'][c['sampler']]
                acc_i=s['output']; vals=glb.accessor(acc_i).astype(np.float64).copy()
                assert len(vals)==len(frames),(clip,ci,r,len(vals),len(frames))
                local=np.array([frames[fi]['parent_R'].T@deltas[fi,ci*ROWS+r]
                                for fi in range(len(frames))])
                edits[acc_i]=vals+local
    # write patched GLB: same bytes except edited accessor payloads
    out=bytearray(glb.data); changed=0
    for acc_i,vals in edits.items():
        off=glb.accessor_offset(acc_i)
        raw=vals.astype('<f4').tobytes()
        changed+=sum(1 for a,b in zip(out[off:off+len(raw)],raw) if a!=b)
        out[off:off+len(raw)]=raw
    open(args.out,'wb').write(out)
    gate['output']=dict(path=args.out,bytes=len(out),
        sha256=hashlib.sha256(bytes(out)).hexdigest(),
        input_sha256=hashlib.sha256(bytes(glb.data)).hexdigest(),
        accessors_edited=len(edits),bytes_changed=changed,
        structural_change='none: JSON chunk identical, only cape translation accessor float32 payloads rewritten')
    print('wrote',args.out,len(out),'accessors edited',len(edits),'bytes changed',changed)
    if args.gate: json.dump(gate,open(args.gate,'w'),indent=1)
    if args.baked: np.savez_compressed(args.baked,**baked)
    if args.spec:
        spec=dict(version=1,space='model space (Z-up, bind front +Y); runtime: transform '
                  'bind_center by bone delta D=world(bone)@inv(world_bind(bone)), capsules '
                  'endpoints are the two joint world positions',
                  cloth=dict(grid=[COLS,ROWS],bone_pattern='cape_{col:02d}_{row}',**PARAMS),
                  colliders=colliders)
        json.dump(spec,open(args.spec,'w'),indent=1)
    return gate

if __name__=='__main__':
    main()
