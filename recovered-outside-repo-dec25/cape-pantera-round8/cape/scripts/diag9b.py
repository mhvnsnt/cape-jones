import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core8 import *
import numpy as np
from scipy.spatial import cKDTree
core=Core(); cape=core.cape; body=core.body
p=core.pos; att=core.att
# bind sd to body (full body subsample as metrics: bsub then bmask? use all body y>0.8 ::1 for diag)
bsel=np.where(body['pos'][:,1]>0.80)[0]
tree=cKDTree(body['pos'][bsel]); dist,ii=tree.query(p[att])
bn=body['nor'][bsel][ii]; sd=np.einsum('ij,ij->i',p[att]-body['pos'][bsel][ii],bn)*1000
print('bind att sd mm pct',np.round(np.percentile(sd,[1,5,25,50,75,95,99]),1),'pen<-5 %',round(float((sd<-5).mean()*100),2))
for name,m in [('collar y>1.42',p[att,1]>1.42),('|x|.1-.2',(np.abs(p[att,0])>=.1)&(np.abs(p[att,0])<.2)),
               ('z0-.08',(p[att,2]>=0)&(p[att,2]<.08)),('x>0',p[att,0]>0)]:
    print(name,'bind pen%',round(float((sd[m]<-5).mean()*100),2),'median sd',round(float(np.median(sd[m])),1))
# cape normals vs body outward at nearest
cn=cape['nor'][att]; dot=np.einsum('ij,ij->i',cn,bn)
print('cape normal . body normal pct',np.round(np.percentile(dot,[5,25,50,75,95]),2),'dot<0 frac',round(float((dot<0).mean()),3))
print('bind pen% where dot<0',round(float((sd[dot<0]<-5).mean()*100),2),'dot>=0',round(float((sd[dot>=0]<-5).mean()*100),2))
# duplicate / near-duplicate positions in att (double shell)
t2=cKDTree(p[att]); dd,ii2=t2.query(p[att],k=2)
print('nearest other att vert mm pct',np.round(np.percentile(dd[:,1]*1000,[5,25,50,75,95]),2),
      'frac <1mm',round(float((dd[:,1]<0.001).mean()),3),'<3mm',round(float((dd[:,1]<0.003).mean()),3))
# shipped delta bind+delta sd
for clip in ['idle_r6_clothsim','talk_gesture_r6_clothsim']:
    ship,_=core.shipped_delta(clip)
    q=p[att]+ship[att]; dist,ii=tree.query(q); bn2=body['nor'][bsel][ii]
    sd2=np.einsum('ij,ij->i',q-body['pos'][bsel][ii],bn2)*1000
    print(clip,'shipped delta |d| att mm pct',np.round(np.percentile(np.linalg.norm(ship[att],axis=1)*1000,[50,90,99]),1),
          'bind+ship pen%',round(float((sd2<-5).mean()*100),2))
# current shared+corr magnitude
z=np.load(OUT+'/reports/solution_partial.npz')
for k in ['walk_clean_r6_clothsim__ph1','talk_gesture_r6_clothsim__ph1','wave_r7__ph4','stance_heroic_hands_on_hips_r7']:
    if k in z.files:
        d=z[k]; print(k,'|delta| att mm pct',np.round(np.percentile(np.linalg.norm(d[att],axis=1)*1000,[50,90,99,100]),1),
                      'edge',core.edge_stats(d))
# edge length stats att zone
e=core.edges; print('edge len mm pct',np.round(np.percentile(core.el0*1000,[5,25,50,75,95,99]),2))
# how many edges drive p95: ratio>1.6 share for wave delta
