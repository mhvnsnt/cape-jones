#!/usr/bin/env python3
"""Wave-3: decode Pantera-base move data (kinmot.bin + kin.mvl) joined to clip banks.

Layout proven against held material (2026-12-18):
- kinmot.bin: string table at byte 744; section offsets in the header are
  relative to 744. Moves: header pair (959212, 2787) -> records of 176 B
  starting at 744+959212-40 (the offset points at the name field, +40).
  Record: +40 name_rel, +48 anim_rel (both rel. to 744), +56 anim_id,
  +136 hit_condition_idx. Hit conditions: header pair (165152, 838),
  24 B records at 744+165152, damage = u32 at +8.
  Cross-checks: stance Kg_sKAM00_ anim_id 0x4084 (own clip 132) and
  Kg_sWALKF 0x40CF (own clip 207) match t7_generic_slots/kin.json;
  attacks (damage>0) = 552 = 467 own + 71 common + 14 inline (inventory).
- Bank rule (t7_clipmap.py): anim_id & 0xC000: 0x4000 own kinrotsm.arc,
  0x8000 common.arc, 0x0000 inline (kinmot.bin first MOTA block);
  clip index = anim_id & 0x3FFF, first MOTA block of each file.
- Clip frames: 0xC8 header u32 BE at +4; 0x64 via held t7_anim64.Anim64.length.
  0x64 pose crumple defect is gated: frames/format only, no rotation shipped.
- kin.mvl: MVLT, 231 entries of 372 B at 105072; first 16 u32 are string
  offsets rel. to 32 (8 languages x name/command); English name = [1],
  English command = [5]. No motbin move_id field exists in the entry
  (rest is command-icon data), so the movelist is NOT joined by guess.
"""
import csv, json, os, re, struct, sys, collections, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BANKS_DIR = os.path.join(ROOT, 'landing2/production/animation/banks')
MOVE_DIR = os.path.join(ROOT, 'landing2/production/animation/move-data')
TOOLS = os.path.join(ROOT, 'landing/production/tools/anim-decode')
sys.path.insert(0, TOOLS)
from t7_anim64 import Anim64, mota_anims  # held decoder

def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

class Bank:
    def __init__(self, label, path):
        self.label, self.path = label, path
        self.d = open(path,'rb').read()
        self.m0 = re.search(b'MOTA', self.d).start()
        self.offs = mota_anims(self.d, self.m0)
    def clip(self, i):
        if i >= len(self.offs): return {'resolved': False, 'error': 'clip index out of range'}
        o = self.m0 + self.offs[i]
        t = self.d[o+1] if self.d[o] == 0 else self.d[o]
        try:
            if t == 0xC8:
                frames = struct.unpack_from('>I', self.d, o+4)[0]
                return {'resolved': True, 'clip_format': '0xC8', 'clip_frames': frames}
            if t == 0x64:
                return {'resolved': True, 'clip_format': '0x64', 'clip_frames': Anim64(self.d, o).length}
            return {'resolved': False, 'error': 'unknown clip type %#x' % t}
        except Exception as e:
            return {'resolved': False, 'error': str(e)}

def main():
    mot = open(os.path.join(MOVE_DIR,'kinmot.bin'),'rb').read()
    STR = 744
    def s(rel):
        o = STR + rel; e = mot.find(b'\0', o)
        return mot[o:e].decode('utf-8','replace')
    # header section pairs (offset,count) from byte 336, 16 B each
    secs = [struct.unpack_from('<QQ', mot, 336 + 16*i) for i in range(19)]
    hc_off, hc_count = secs[2]; mv_off, mv_count = secs[12]
    assert (hc_off, hc_count) == (165152, 838), secs[2]
    assert (mv_off, mv_count) == (959212, 2787), secs[12]
    banks = {
        'own':    Bank('own',    os.path.join(BANKS_DIR,'kinrotsm.arc')),
        'common': Bank('common', os.path.join(BANKS_DIR,'common.arc')),
        'inline': Bank('inline', os.path.join(MOVE_DIR,'kinmot.bin')),
    }
    bank_file = {'own':'kinrotsm.arc','common':'common.arc','inline':'kinmot.bin (first MOTA block)'}
    moves = []
    for i in range(mv_count):
        o = STR + mv_off - 40 + i*176
        u = struct.unpack_from('<22Q', mot, o)
        anim_id = u[7] & 0xFFFF
        bank = {0x4000:'own', 0x8000:'common', 0x0000:'inline'}.get(anim_id & 0xC000, 'other')
        hc = u[17]
        damage = struct.unpack_from('<I', mot, STR + hc_off + hc*24 + 8)[0] if hc < hc_count else None
        row = {'id': i, 'move': s(u[5]), 'anim': s(u[6]),
               'anim_id': '0x%04X' % anim_id, 'bank': bank, 'bank_file': bank_file.get(bank),
               'clip_index': anim_id & 0x3FFF, 'damage': damage, 'hit_condition_idx': hc}
        if bank in banks: row.update(banks[bank].clip(row['clip_index']))
        else: row.update({'resolved': False, 'error': 'unknown bank bits'})
        moves.append(row)
    # summary / validation
    atk = [m for m in moves if m['damage']]
    summary = {
        'moves_total': len(moves),
        'resolved': sum(m['resolved'] for m in moves),
        'unresolved': sum(not m['resolved'] for m in moves),
        'by_bank': dict(collections.Counter(m['bank'] for m in moves)),
        'by_bank_resolved': dict(collections.Counter(m['bank'] for m in moves if m['resolved'])),
        'by_format': dict(collections.Counter(m.get('clip_format') for m in moves if m['resolved'])),
        'attacks_damage_gt_0': len(atk),
        'attacks_by_bank': dict(collections.Counter(m['bank'] for m in atk)),
        'attacks_resolved': sum(m['resolved'] for m in atk),
        'unique_clips_referenced': len({(m['bank'], m['clip_index']) for m in moves}),
        'bank_first_mota_clips': {k: len(v.offs) for k,v in banks.items()},
    }
    # own-bank unique clip census across all MOTA blocks (inventory check)
    d = banks['own'].d; seen = set(); census = collections.Counter(); fr64 = 0
    for mm in re.finditer(b'MOTA', d):
        try: offs = mota_anims(d, mm.start())
        except Exception: continue
        for oo in offs:
            p = mm.start() + oo
            if p in seen or p + 2 > len(d): continue
            seen.add(p); t = d[p+1] if d[p] == 0 else d[p]
            census[hex(t)] += 1
            if t == 0x64:
                try: fr64 += Anim64(d, p).length
                except Exception: pass
    summary['own_bank_unique_clips_all_blocks'] = {'total': len(seen), 'by_format': dict(census), 'frames_0x64': fr64}
    out = {'schema': 'cape-jones-pantera-move-table/1',
           'sources': {os.path.basename(p): sha(p) for p in
                       [os.path.join(MOVE_DIR,'kinmot.bin'), os.path.join(MOVE_DIR,'kin.mvl'),
                        os.path.join(BANKS_DIR,'kinrotsm.arc'), os.path.join(BANKS_DIR,'common.arc')]},
           'summary': summary, 'moves': moves}
    json.dump(out, open(os.path.join(HERE,'pantera-move-table.json'),'w'), indent=1)
    with open(os.path.join(HERE,'pantera-move-table.csv'),'w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=['id','move','anim','anim_id','bank','bank_file','clip_index','clip_format','clip_frames','damage','hit_condition_idx','resolved','error'])
        w.writeheader()
        for m in moves: w.writerow({k: m.get(k,'') for k in w.fieldnames})
    # kin.mvl display movelist (no guessed join to motbin ids)
    mvl = open(os.path.join(MOVE_DIR,'kin.mvl'),'rb').read()
    assert mvl[:4] == b'MVLT'
    count = struct.unpack_from('<I', mvl, 8)[0]
    entries_off = struct.unpack_from('<I', mvl, 20)[0]
    def ms(rel):
        o = 32 + rel; e = mvl.find(b'\0', o)
        return mvl[o:e].decode('utf-8','replace')
    lst = []
    for i in range(count):
        vals = struct.unpack_from('<16I', mvl, entries_off + i*372)
        lst.append({'mvl_index': i, 'display_name_en': ms(vals[1]), 'command_en': ms(vals[5]),
                    'display_name_jp': ms(vals[0]), 'command_jp': ms(vals[4])})
    json.dump({'schema':'cape-jones-pantera-movelist-mvl/1','count':count,
               'note':'English/Japanese display name+command as in kin.mvl; no motbin move_id field in file, not joined by guess.',
               'entries':lst}, open(os.path.join(HERE,'pantera-movelist-mvl.json'),'w'), indent=1, ensure_ascii=False)
    with open(os.path.join(HERE,'pantera-movelist-mvl.csv'),'w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=['mvl_index','display_name_en','command_en','display_name_jp','command_jp'])
        w.writeheader(); w.writerows(lst)
    print(json.dumps(summary, indent=1))
    print('mvl entries', count)

if __name__ == '__main__':
    main()
