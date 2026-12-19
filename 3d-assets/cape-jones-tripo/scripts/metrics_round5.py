"""Round5 metrics: cape-body penetration before/after shoulder push, morph
landmark mouth dimensions, weights-channel maxima, tangent/material checks.
Penetration = signed distance approx: dot(cape_vert - nearest_body_vert,
body_normal) < -5mm. Split attachment zone (cape bind y>=1.25, shoulder drape
that emerges from the torso) vs free cape (bind y<1.25)."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skin import Model
from scipy.spatial import cKDTree

OUT='/home/hatch/workspace/cape-pantera-round5/cape-tripo'
m=Model(OUT+'/cape-jones-tripo-rigged-round5.glb')
rig=m.rig
body_sub=np.arange(0,len(m.meshes[0]['pos']),2)
cape_sub=np.arange(0,len(m.meshes[1]['pos']),2)
cape_bind_y=m.meshes[1]['pos'][cape_sub,1]

def penetration(clip):
    times,data=rig.clip_frames(clip); N=len(times)-1
    step=3 if N>40 else 2
    rows=[]
    for fi in range(0,N,step):
        world,_=rig.pose(data,fi/30)
        JM=m.joint_matrices(world)
        bp,bn=m.skin_mesh(0,JM,subset=body_sub)
        cp,cn=m.skin_mesh(1,JM,subset=cape_sub)
        d,idx=cKDTree(bp).query(cp)
        sd=np.einsum('ij,ij->i',cp-bp[idx],bn[idx])
        row={}
        for zone,mask in [('attachment_bindy_ge_1.25',cape_bind_y>=1.25),
                          ('free_cape_bindy_lt_1.25',cape_bind_y<1.25),
                          ('all',np.ones(len(sd),bool))]:
            s=sd[mask]; pen=s[s<-0.005]
            row[zone]={'pen_frac_gt5mm':float((s<-0.005).mean()),
                       'max_depth_mm':float(-s.min()*1000) if s.min()<0 else 0.0,
                       'mean_depth_pen_mm':float(-pen.mean()*1000) if len(pen) else 0.0}
        rows.append(row)
    agg={}
    for zone in rows[0]:
        agg[zone]={'pen_frac_gt5mm_mean_pct':round(float(np.mean([r[zone]['pen_frac_gt5mm'] for r in rows]))*100,2),
                   'pen_frac_gt5mm_max_pct':round(float(np.max([r[zone]['pen_frac_gt5mm'] for r in rows]))*100,2),
                   'max_depth_mm':round(float(np.max([r[zone]['max_depth_mm'] for r in rows])),1),
                   'mean_depth_pen_mm':round(float(np.mean([r[zone]['mean_depth_pen_mm'] for r in rows])),1)}
    return {'frames_sampled':len(rows),**agg}

pairs={}
for src in ['idle_r4','talk_gesture_r4','wave_r4','react_laugh_r4','run_r4','walk_clean_r4',
            'bended up comedic arms and walk - fixed campy_r4','bended up comedic arms and walk_r4']:
    dst=src.replace('_r4','_r5_capepush')
    pairs[src]={'before':penetration(src),'after_capepush':penetration(dst)}
    print(src,'attach pen% ',pairs[src]['before']['attachment_bindy_ge_1.25']['pen_frac_gt5mm_mean_pct'],
          '->',pairs[src]['after_capepush']['attachment_bindy_ge_1.25']['pen_frac_gt5mm_mean_pct'],
          '| free pen%',pairs[src]['before']['free_cape_bindy_lt_1.25']['pen_frac_gt5mm_mean_pct'],
          '->',pairs[src]['after_capepush']['free_cape_bindy_lt_1.25']['pen_frac_gt5mm_mean_pct'],flush=True)

# morph landmark mouth dimensions (bind space)
pos=m.meshes[0]['pos']; names=m.meshes[0]['target_names']
def nearest(p): return int(np.argmin(np.linalg.norm(pos-np.array(p),axis=1)))
lm={'corner_L':nearest((0.033,1.560,-0.18)),'corner_R':nearest((-0.033,1.560,-0.18)),
    'upper':nearest((0,1.569,-0.185)),'lower':nearest((0,1.551,-0.185))}
morph_dims={}
for i,name in enumerate(names):
    d=m.meshes[0]['targets'][i]
    width0=abs(pos[lm['corner_L'],0]-pos[lm['corner_R'],0])
    width1=abs((pos[lm['corner_L']]+d[lm['corner_L']])[0]-(pos[lm['corner_R']]+d[lm['corner_R']])[0])
    height0=pos[lm['upper'],1]-pos[lm['lower'],1]
    height1=(pos[lm['upper']]+d[lm['upper']])[1]-(pos[lm['lower']]+d[lm['lower']])[1]
    morph_dims[name]={'mouth_width_mm':[round(width0*1000,1),round(width1*1000,1)],
                      'lip_height_mm':[round(height0*1000,1),round(height1*1000,1)],
                      'max_delta_mm':round(float(np.linalg.norm(d,axis=1).max())*1000,2)}
print(json.dumps(morph_dims,indent=1))

# weights maxima in new clips
weights_max={}
for clip in ['viseme_sequence_r5','talk_morphs_r5','smile_cheek_r5']+[f'viseme_{v}_r5' for v in ['A','E','I','O','U','MBP','FV','S']]:
    cw=m.clip_weights(clip)
    body_node=rig.name2idx['CapeJones_Body']
    v=cw[body_node][1]
    weights_max[clip]={names[i]:round(float(v[:,i].max()),3) for i in range(len(names)) if v[:,i].max()>0.01}
cape_prim=m.js['meshes'][1]['primitives'][0]
checks={'cape_material':m.js['materials'][cape_prim['material']],
        'cape_has_tangent':'TANGENT' in cape_prim['attributes'],
        'body_target_names':names,
        'animations_total':len(m.js['animations'])}
out={'cape_penetration':pairs,'morph_landmark_dimensions':morph_dims,
     'weights_channel_maxima':weights_max,'checks':checks,
     'method':'signed approx via nearest body vertex normal, cape/body subsampled x2, frames every 2-3'}
json.dump(out,open(OUT+'/reports/metrics.json','w'),indent=1)
print('saved metrics')
