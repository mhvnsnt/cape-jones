// Cape Jones Lane B — lip-sync phoneme mapping + audio sync automation.
// Selects existing bank labels only (assets/puppet/lipsync.js VISEME_MAP);
// never recolours/redraws. Exact drawn mouth per exposure, no crossfade.
import { VISEME_MAP } from '../assets/puppet/lipsync.js';
export { VISEME_MAP };
export const REST='stern-default';
/** IPA -> ARPAbet (aligners: MFA, WhisperX, Gentle IPA output). */
export const IPA_MAP={'ɑ':'AA','æ':'AE','ʌ':'AH','ɔ':'AO','aʊ':'AW','aɪ':'AY','b':'B',
 'tʃ':'CH','d':'D','ð':'DH','ɛ':'EH','ɝ':'ER','eɪ':'EY','f':'F','ɡ':'G','h':'HH',
 'ɪ':'IH','i':'IY','dʒ':'JH','k':'K','l':'L','m':'M','n':'N','ŋ':'NG','oʊ':'OW',
 'ɔɪ':'OY','p':'P','ɹ':'R','s':'S','ʃ':'SH','t':'T','θ':'TH','ʊ':'UH','u':'UW',
 'v':'V','w':'W','j':'Y','z':'Z','ʒ':'ZH','ə':'AH','ɾ':'D'};
/** Rhubarb Lip Sync mouth cues A-H -> bank labels ( Preston Blair set). */
export const RHUBARB_MAP={A:'viseme-mbp',B:'viseme-sz',C:'viseme-eh',D:'viseme-ah',
  E:'viseme-oh',F:'viseme-oo',G:'viseme-fv',H:'viseme-l',X:REST};
/** Grapheme fallback when no aligner: digraphs first, rough but timed. */
const GRAPHEME=[['sh','SH'],['ch','CH'],['th','TH'],['ph','F'],['wh','W'],['ng','NG'],
 ['ck','K'],['oo','UW'],['ee','IY'],['ea','IY'],['ai','EY'],['ay','EY'],['ow','AW'],
 ['ou','AW'],['oi','OY'],['oy','OY'],['au','AO'],['aw','AO'],['a','AE'],['e','EH'],
 ['i','IH'],['o','OW'],['u','AH'],['y','IY'],['b','B'],['c','K'],['d','D'],['f','F'],
 ['g','G'],['h','HH'],['j','JH'],['k','K'],['l','L'],['m','M'],['n','N'],['p','P'],
 ['q','K'],['r','R'],['s','S'],['t','T'],['v','V'],['w','W'],['x','K'],['z','Z']];
export function graphemePhonemes(text){ const s=text.toLowerCase().replace(/[^a-z ]/g,'');
  const out=[]; for(let i=0;i<s.length;){ if(s[i]===' '){out.push('SIL');i++;continue;}
    const hit=GRAPHEME.find(([g])=>s.startsWith(g,i));
    if(hit){out.push(hit[1]);i+=hit[0].length;}else i++; } return out; }
/** Amplitude 0..1 -> intensity tier; stress bumps one tier. */
export const intensity=(amp=0.5,stress=0)=>
  (amp>0.72||stress>=2)?'wide':(amp<0.3&&stress===0)?'small':'base';
export function labelFor(ph,{amp=0.5,stress=0}={}){ const key=IPA_MAP[ph]||ph;
  if(key==='SIL'||key==='SP'||!VISEME_MAP[key]) return REST;
  return VISEME_MAP[key][intensity(amp,stress)]; }
/** Timed phonemes [{ph,start,end,amp?,stress?}] -> exposure sheet.
 *  Rules: anticipation = mouth leads audio by 1 frame (industry standard);
 *  bilabial closure (M/B/P) held at least 2 frames; holds quantised to
 *  ones/twos (hold=2 default dialogue twos); silence -> REST. */
export function buildExposureSheet(timed,{fps=24,hold=2,anticipate=1}={}){
  const total=timed.length?Math.ceil(timed[timed.length-1].end*fps):0;
  const frames=new Array(total).fill(REST);
  for(const p of timed){ const s=Math.max(0,Math.round(p.start*fps)-anticipate);
    let e=Math.max(s+1,Math.round(p.end*fps)-anticipate);
    if(['M','B','P'].includes(IPA_MAP[p.ph]||p.ph)) e=Math.max(e,s+2);
    for(let f=s;f<Math.min(e,total);f++) frames[f]=labelFor(p.ph,p); }
  if(hold>1) for(let f=0;f<total;f++) if(f%hold!==0) frames[f]=frames[f-(f%hold)];
  // bilabial closure must survive twos quantisation (never held over)
  for(const p of timed) if(['M','B','P'].includes(IPA_MAP[p.ph]||p.ph)){
    const s=Math.max(0,Math.round(p.start*fps)-anticipate);
    for(let f=s;f<Math.min(total,s+2);f++) frames[f]=labelFor(p.ph,p); }
  const cues=[]; frames.forEach((label,f)=>{ if(f===0||label!==frames[f-1])
    cues.push({frame:f,time:f/fps,label}); });
  return {fps,hold,totalFrames:total,frames,cues,
    drawings:new Set(frames).size}; // held frames != new drawings (law 11)
}
/** Whisper/Gentle word timings [{word,start,end}] -> timed phonemes
 *  (grapheme split, duration weighted: vowels 1.6x consonants). */
export function fromWordTimings(words){ const out=[];
  for(const w of words){ const phs=graphemePhonemes(w.word).filter(p=>p!=='SIL');
    if(!phs.length) continue;
    const wt=phs.map(p=>/[AEIOU]/.test(p[0])&&p.length===2?1.6:1);
    const sum=wt.reduce((a,b)=>a+b,0); let t=w.start;
    phs.forEach((ph,i)=>{ const d=(w.end-w.start)*wt[i]/sum;
      out.push({ph,start:t,end:t+d}); t+=d; }); }
  return out; }
/** Rhubarb JSON {mouthCues:[{start,end,value}]} -> exposure sheet. */
export function fromRhubarb(json,opts={}){ const fps=opts.fps||24;
  const timed=(json.mouthCues||[]).map(c=>({ph:c.value,start:c.start,end:c.end,rhubarb:true}));
  const total=timed.length?Math.ceil(timed[timed.length-1].end*fps):0;
  const frames=new Array(total).fill(REST);
  for(const c of timed) for(let f=Math.round(c.start*fps);f<Math.min(total,Math.round(c.end*fps));f++)
    frames[f]=RHUBARB_MAP[c.ph]||REST;
  return {fps,totalFrames:total,frames,drawings:new Set(frames).size}; }
/** RMS envelope of PCM samples -> per-frame amplitude 0..1 (normalised),
 *  for intensity tiers when aligner gives no stress. */
export function amplitudeEnvelope(samples,sampleRate,fps=24){
  const per=Math.floor(sampleRate/fps), out=[];
  for(let i=0;i+per<=samples.length;i+=per){ let s=0;
    for(let j=i;j<i+per;j++) s+=samples[j]*samples[j];
    out.push(Math.sqrt(s/per)); }
  const peak=Math.max(...out,1e-9); return out.map(v=>v/peak); }
// — Muse Cape (complete rig lane B)
