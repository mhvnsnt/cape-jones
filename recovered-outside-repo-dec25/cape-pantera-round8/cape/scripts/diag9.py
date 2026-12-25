"""Diagnose residual penetration: where (bind), how deep, which frames."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver3 import Solver3
from plan8 import PLAN, make_basis
import numpy as np

t0=time.time(); core=Core(); J,W=core.reskin(fmax=0.5)
BASES={f:make_basis(core,f) for f in ('hunched','upright')}
z=np.load(OUT+'/reports/solution_partial.npz')
totals={k:z[k] for k in z.files if not k.startswith('bw__')}
bw={k[4:]:z[k] for k in z.files if k.startswith('bw__')}
meta=json.load(open(OUT+'/reports/solution_meta.json'))['meta']
def key(c): return c.replace(' ','_')
p=core.pos[core.att]
neck_d=np.linalg.norm(core.pos[:,[0,2]]-np.array([0.0,-0.007]),axis=1)
pin=np.clip((neck_d-0.025)/0.045,0,1); pin=np.where(core.pos[:,1]>1.40,pin,1.0)
pin*=np.clip((core.pos[:,1]-0.90)/0.35,0,1)
pin_att=pin[core.att]
print('att verts',len(core.att),'cape verts',len(core.pos),'pin<0.5 att',(pin_att<0.5).sum(),'pin=0',(pin_att==0).sum(),flush=True)
CLIPS=['walk_clean_r6_clothsim','talk_gesture_r6_clothsim','campy walk','run_r6_clothsim',
       'wave_r7','campy walk_r7','stance_heroic_hands_on_hips_r7','walk_default_r7',
       'stance_jojo_leanback_armsfolded_r7']
for clip in CLIPS:
    init,phases,alpha,wf,family=PLAN[clip]; mk=key(clip)
    phases=meta[mk]['phases']; centers=meta[mk]['centers']
    deltas=[totals[mk]] if phases==1 else [totals[f'{mk}__ph{i}'] for i in range(phases)]
    def dframe(k):
        if phases==1: return deltas[0]
        if k<=centers[0]: return deltas[0]
        if k>=centers[-1]: return deltas[-1]
        for ph in range(phases-1):
            if centers[ph]<=k<=centers[ph+1]:
                f=(k-centers[ph])/(centers[ph+1]-centers[ph]); return deltas[ph]*(1-f)+deltas[ph+1]*f
    ship,_=core.shipped_delta(init); S=Solver3(core,ship.copy(),J,W); cd=S.clipdata(clip)
    nf=len(cd.frames); basis=BASES[family]
    sds=[]; edges=[]; edges_nob=[]
    for k in range(nf):
        d=dframe(k)+np.tensordot(bw[mk][k],basis,axes=1)
        sds.append(cd.sd_frame(cd.frames[k],d[core.att])[0])
        edges.append(core.edge_stats(d)['p95']); edges_nob.append(core.edge_stats(dframe(k))['p95'])
    sd=np.array(sds)*1000; pen=sd<-5
    print(f"\n== {clip} nf={nf} ph={phases} pen%={pen.mean()*100:.2f} worstframe={pen.mean(1).max()*100:.2f} "
          f"edge max={max(edges):.3f} nobasis={max(edges_nob):.3f} bw|w|max={np.abs(bw[mk]).max():.2f} mean={np.abs(bw[mk]).mean():.3f} t={round(time.time()-t0)}",flush=True)
    # depth distribution of pen entries
    dpth=-sd[pen]
    if len(dpth): print('  depth mm pct 50/75/90/99/max',np.round(np.percentile(dpth,[50,75,90,99]),1),round(dpth.max(),1),
                         ' shallow 5-10mm frac',round(float(((dpth>=5)&(dpth<10)).mean()),3),
                         ' 10-20',round(float(((dpth>=10)&(dpth<20)).mean()),3),' >20',round(float((dpth>=20).mean()),3))
    # where: pen entries by bind bins
    pf=pen.mean(0)  # per vert freq
    for name,mask in [('y1.25-1.35',(p[:,1]>=1.25)&(p[:,1]<1.35)),('y1.35-1.42',(p[:,1]>=1.35)&(p[:,1]<1.42)),
                      ('y>1.42 collar',p[:,1]>1.42),('|x|<0.10',np.abs(p[:,0])<0.10),
                      ('|x|0.10-0.20',(np.abs(p[:,0])>=0.10)&(np.abs(p[:,0])<0.20)),
                      ('|x|0.20-0.30',(np.abs(p[:,0])>=0.20)&(np.abs(p[:,0])<0.30)),
                      ('|x|>0.30',np.abs(p[:,0])>=0.30),
                      ('z<0 front?',p[:,2]<0),('z0-0.08',(p[:,2]>=0)&(p[:,2]<0.08)),('z>0.08 back',p[:,2]>=0.08),
                      ('x<0',p[:,0]<0),('x>0',p[:,0]>0),('pin<0.5',pin_att<0.5),('pin>=0.5',pin_att>=0.5)]:
        if mask.sum(): print(f"   {name:14s} verts={mask.sum():5d} pen%={pen[:,mask].mean()*100:5.2f} share_of_pen={pen[:,mask].sum()/max(pen.sum(),1)*100:5.1f}%")
    # worst frames
    wf_idx=np.argsort(-pen.mean(1))[:5]
    print('  worst frames k/fi/pen%',[(int(k),int(cd.frames[k]['fi']),round(float(pen[k].mean()*100),2)) for k in wf_idx])
    # verts pen in >50% frames
    print('  verts pen>50% frames',(pf>0.5).sum(),' >25%',(pf>0.25).sum(),' ever',(pf>0).sum())
    if (pf>0.5).any():
        q=p[pf>0.5]; print('   chronic bind mean xyz',np.round(q.mean(0),3),'x range',np.round([q[:,0].min(),q[:,0].max()],3),
                           'y',np.round([q[:,1].min(),q[:,1].max()],3),'z',np.round([q[:,2].min(),q[:,2].max()],3))
    del S,cd
print('DONE',round(time.time()-t0))
