#!/usr/bin/env python3
"""Decode dnc (Lucky Chloe) move data dncmot.bin + dnc.mvl joined to clip banks.
Same layout proven for kin/Pantera (production/animation/move-data/decode_pantera_moves.py):
string table at 744, header section pairs at 336 (16B each), moves sec12 176B records
(offset points at +40 name field), hit conditions sec2 24B (damage u32 +8).
Bank rule: anim_id & 0xC000 -> 0x4000 own dncrotsm.arc / 0x8000 common.arc / 0 inline.
Clip frames: 0xC8 BE u32 +4; 0x64 via held t7_anim64.Anim64.length. No guessed rotation.
Usage: decode_dnc_moves.py <src_dir> <tools_dir> <out_dir>"""
import csv, json, os, re, struct, sys, collections, hashlib
SRC, TOOLS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, TOOLS)
from t7_anim64 import Anim64, mota_anims
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
class Bank:
    def __init__(s, path):
        s.d=open(path,'rb').read(); s.m0=re.search(b'MOTA',s.d).start(); s.offs=mota_anims(s.d,s.m0)
    def clip(s,i):
        if i>=len(s.offs): return {'resolved':False,'error':'clip index out of range'}
        o=s.m0+s.offs[i]; t=s.d[o+1] if s.d[o]==0 else s.d[o]
        try:
            if t==0xC8: return {'resolved':True,'clip_format':'0xC8','clip_frames':struct.unpack_from('>I',s.d,o+4)[0],'clip_offset':o}
            if t==0x64: return {'resolved':True,'clip_format':'0x64','clip_frames':Anim64(s.d,o).length,'clip_offset':o}
            return {'resolved':False,'error':'unknown clip type %#x'%t}
        except Exception as e: return {'resolved':False,'error':str(e)}
mot=open(os.path.join(SRC,'dncmot.bin'),'rb').read(); STR=744
def s(rel):
    o=STR+rel; e=mot.find(b'\0',o); return mot[o:e].decode('utf-8','replace')
secs=[struct.unpack_from('<QQ',mot,336+16*i) for i in range(19)]
hc_off,hc_count=secs[2]; mv_off,mv_count=secs[12]
banks={'own':Bank(os.path.join(SRC,'dncrotsm.arc')),'common':Bank(os.path.join(SRC,'common.arc')),'inline':Bank(os.path.join(SRC,'dncmot.bin'))}
bank_file={'own':'dncrotsm.arc','common':'common.arc','inline':'dncmot.bin (first MOTA block)'}
moves=[]
for i in range(mv_count):
    o=STR+mv_off-40+i*176; u=struct.unpack_from('<22Q',mot,o)
    anim_id=u[7]&0xFFFF; bank={0x4000:'own',0x8000:'common',0x0000:'inline'}.get(anim_id&0xC000,'other')
    hc=u[17]; damage=struct.unpack_from('<I',mot,STR+hc_off+hc*24+8)[0] if hc<hc_count else None
    row={'id':i,'move':s(u[5]),'anim':s(u[6]),'anim_id':'0x%04X'%anim_id,'bank':bank,
         'bank_file':bank_file.get(bank),'clip_index':anim_id&0x3FFF,'damage':damage,'hit_condition_idx':hc}
    row.update(banks[bank].clip(row['clip_index']) if bank in banks else {'resolved':False,'error':'unknown bank bits'})
    moves.append(row)
atk=[m for m in moves if m['damage']]
d=banks['own'].d; seen=set(); census=collections.Counter(); fr64=0; errs=0
for mm in re.finditer(b'MOTA',d):
    try: offs=mota_anims(d,mm.start())
    except Exception: continue
    for oo in offs:
        p=mm.start()+oo
        if p in seen or p+2>len(d): continue
        seen.add(p); t=d[p+1] if d[p]==0 else d[p]; census[hex(t)]+=1
        if t==0x64:
            try: fr64+=Anim64(d,p).length
            except Exception: errs+=1
summary={'moves_total':len(moves),'resolved':sum(m['resolved'] for m in moves),
 'unresolved':sum(not m['resolved'] for m in moves),
 'by_bank':dict(collections.Counter(m['bank'] for m in moves)),
 'by_format':dict(collections.Counter(m.get('clip_format') for m in moves if m['resolved'])),
 'attacks_damage_gt_0':len(atk),'attacks_by_bank':dict(collections.Counter(m['bank'] for m in atk)),
 'attacks_resolved':sum(m['resolved'] for m in atk),
 'unique_clips_referenced':len({(m['bank'],m['clip_index']) for m in moves}),
 'bank_first_mota_clips':{k:len(v.offs) for k,v in banks.items()},
 'own_bank_unique_clips_all_blocks':{'total':len(seen),'by_format':dict(census),'frames_0x64':fr64,'decode_errors':errs}}
os.makedirs(OUT,exist_ok=True)
out={'schema':'cape-jones-dnc-move-table/1','bank':'dncrotsm.arc','cast_code':'dnc',
 'sources':{f:sha(os.path.join(SRC,f)) for f in ['dncmot.bin','dnc.mvl','dncrotsm.arc','common.arc']},
 'summary':summary,'moves':moves}
json.dump(out,open(os.path.join(OUT,'dnc-move-table.json'),'w'),indent=1)
with open(os.path.join(OUT,'dnc-move-table.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['id','move','anim','anim_id','bank','bank_file','clip_index','clip_format','clip_frames','clip_offset','damage','hit_condition_idx','resolved','error'])
    w.writeheader(); w.writerows({k:m.get(k,'') for k in w.fieldnames} for m in moves)
mvl=open(os.path.join(SRC,'dnc.mvl'),'rb').read(); assert mvl[:4]==b'MVLT'
count=struct.unpack_from('<I',mvl,8)[0]; entries_off=struct.unpack_from('<I',mvl,20)[0]
# entry size from file: derive like kin (372) verified by string offsets sanity
def ms(rel):
    o=32+rel; e=mvl.find(b'\0',o); return mvl[o:e].decode('utf-8','replace')
lst=[]
for i in range(count):
    vals=struct.unpack_from('<16I',mvl,entries_off+i*372)
    lst.append({'mvl_index':i,'display_name_en':ms(vals[1]),'command_en':ms(vals[5]),
                'display_name_jp':ms(vals[0]),'command_jp':ms(vals[4])})
json.dump({'schema':'cape-jones-dnc-movelist-mvl/1','count':count,
 'note':'Display name+command as in dnc.mvl; no motbin move_id field, not joined by guess.','entries':lst},
 open(os.path.join(OUT,'dnc-movelist-mvl.json'),'w'),indent=1,ensure_ascii=False)
with open(os.path.join(OUT,'dnc-movelist-mvl.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['mvl_index','display_name_en','command_en','display_name_jp','command_jp'])
    w.writeheader(); w.writerows(lst)
print(json.dumps(summary,indent=1)); print('mvl entries',count)
print('mvl sample',lst[:3])
# 0xC8 own-bank candidates for clean bake
c8=[m for m in moves if m.get('clip_format')=='0xC8']
print('0xC8 moves',len(c8))
for m in c8[:40]: print(m['id'],m['move'],m['anim'],m['bank'],m['clip_index'],m['clip_frames'],'dmg',m['damage'])
