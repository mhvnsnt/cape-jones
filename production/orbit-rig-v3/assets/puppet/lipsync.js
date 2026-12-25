// Cape Jones lip-sync viseme map (lane puppet-systems, Dec 22)
// Bank mouths (assets/banks/bank.json, 144 labels) -> phonemes.
// Mouth centre (239,154) head canvas, stern width 52px (placement.json).
// Lip colour standard v2 (75% toward tan) already baked in bank pieces;
// this map only selects labels, never recolours. Default mouth stern-default.
export const VISEME_MAP = { // ARPAbet -> bank label (base / small / wide intensity)
  AA:{base:'viseme-ah',small:'viseme-ah-small',wide:'viseme-ah-wide'},
  AE:{base:'viseme-ah',small:'viseme-eh-small',wide:'viseme-ah-wide'},
  AH:{base:'viseme-eh',small:'viseme-eh-small',wide:'viseme-ah'},
  AO:{base:'viseme-oh',small:'viseme-oh-small',wide:'viseme-oh-wide'},
  AW:{base:'viseme-ah',small:'viseme-w-small',wide:'viseme-ah-wide'},
  AY:{base:'viseme-ah',small:'viseme-ee-small',wide:'viseme-ah-wide'},
  B:{base:'viseme-mbp',small:'viseme-mbp-small',wide:'viseme-mbp-tight'},
  CH:{base:'viseme-sz',small:'viseme-sz-small',wide:'viseme-sz-clench'},
  D:{base:'viseme-l',small:'viseme-l-small',wide:'viseme-gk-open'},
  DH:{base:'viseme-th',small:'viseme-th-small',wide:'viseme-th-bite'},
  EH:{base:'viseme-eh',small:'viseme-eh-small',wide:'viseme-eh-wide'},
  ER:{base:'viseme-r',small:'viseme-r-small',wide:'viseme-r-growl'},
  EY:{base:'viseme-ee',small:'viseme-ee-small',wide:'viseme-ee-wide'},
  F:{base:'viseme-fv',small:'viseme-fv-small',wide:'viseme-fv-bite'},
  G:{base:'viseme-gk',small:'viseme-gk-small',wide:'viseme-gk-open'},
  HH:{base:'viseme-ah',small:'viseme-eh-small',wide:'viseme-ah'},
  IH:{base:'viseme-ee',small:'viseme-ee-small',wide:'viseme-eh'},
  IY:{base:'viseme-ee',small:'viseme-ee-small',wide:'viseme-ee-wide'},
  JH:{base:'viseme-sz',small:'viseme-sz-small',wide:'viseme-sz-clench'},
  K:{base:'viseme-gk',small:'viseme-gk-small',wide:'viseme-gk-open'},
  L:{base:'viseme-l',small:'viseme-l-small',wide:'viseme-l-curl'},
  M:{base:'viseme-mbp',small:'viseme-mbp-small',wide:'viseme-mbp-tight'},
  N:{base:'viseme-l',small:'viseme-l-small',wide:'viseme-eh'},
  NG:{base:'viseme-gk',small:'viseme-gk-small',wide:'viseme-gk'},
  OW:{base:'viseme-oh',small:'viseme-oh-small',wide:'viseme-oh-wide'},
  OY:{base:'viseme-oh',small:'viseme-oo-small',wide:'viseme-oh-wide'},
  P:{base:'viseme-mbp',small:'viseme-mbp-small',wide:'viseme-mbp-tight'},
  R:{base:'viseme-r',small:'viseme-r-small',wide:'viseme-r-growl'},
  S:{base:'viseme-sz',small:'viseme-sz-small',wide:'viseme-sz-clench'},
  SH:{base:'viseme-sz',small:'viseme-sz-small',wide:'viseme-w'},
  T:{base:'viseme-l',small:'viseme-l-small',wide:'viseme-gk-small'},
  TH:{base:'viseme-th',small:'viseme-th-small',wide:'viseme-th-bite'},
  UH:{base:'viseme-oo',small:'viseme-oo-small',wide:'viseme-oh-small'},
  UW:{base:'viseme-oo',small:'viseme-oo-small',wide:'viseme-oo-wide'},
  V:{base:'viseme-fv',small:'viseme-fv-small',wide:'viseme-fv-bite'},
  W:{base:'viseme-w',small:'viseme-w-small',wide:'viseme-w-pucker'},
  Y:{base:'viseme-ee',small:'viseme-ee-small',wide:'viseme-ee'},
  Z:{base:'viseme-sz',small:'viseme-sz-small',wide:'viseme-sz-clench'},
  ZH:{base:'viseme-sz',small:'viseme-sz-small',wide:'viseme-w'},
  SIL:{base:'stern-default'}, REST:{base:'stern-default'},
};
export const TALK_CYCLE = ['talk-1','talk-2','talk-3','talk-4','talk-5','talk-6'];
/** Timing rules (24fps master): min hold 2f, MBP closure held 3f,
 *  1f anticipation (mouth leads audio), wide on stressed vowels (stress=1/2),
 *  small on unstressed, coarticulation: identical neighbours merge. */
export function buildTrack(phonemes, fps=24) { // [{ph:'K',dur:0.08,stress:0}...]
  const track=[]; let t=0;
  for (const p of phonemes) {
    const v = VISEME_MAP[p.ph] || VISEME_MAP.REST;
    const label = p.stress>=1 && v.wide ? v.wide
                : p.stress===0 && v.small ? v.small : v.base;
    const minHold = (label.startsWith('viseme-mbp')?3:2)/fps;
    const dur = Math.max(p.dur||0.09, minHold);
    const start = Math.max(0, t - 1/fps); // anticipation
    if (track.length && track[track.length-1].label===label)
      track[track.length-1].end = start+dur;         // merge coarticulated
    else track.push({label, phoneme:p.ph, start, end:start+dur});
    t += dur;
  }
  return track;
}
export const labelAt = (track,t) =>
  (track.find(s=>t>=s.start && t<s.end)||{}).label || 'stern-default';
