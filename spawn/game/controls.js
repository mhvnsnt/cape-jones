const colors=['#bd8aff','#ffb555','#6dffd2','#ff638d']
function piece(style){return spawn({style:`position:absolute;pointer-events:none;${style}`})}
const white='#f8f5ff',ink='#18142a'
const remote=[piece(`width:21px;height:34px;left:25px;top:25px;border:3px solid ${ink};border-radius:6px`),piece(`top:31px;left:32px;width:7px;height:7px;background:${ink};border-radius:50%`),... [0,1].map(i=>piece(`top:${42+5*i}px;left:31px;width:9px;height:2px;background:${ink}`)),...[0,1].map(i=>piece(`width:${14+11*i}px;height:${13+10*i}px;top:${16-6*i}px;left:${29-5.5*i}px;border-radius:50%;border-top:3px solid ${ink}`))]
const cycle=colors.map((c,i)=>piece(`left:${12+14*(i%2)}px;top:${12+14*Math.floor(i/2)}px;background:${c};width:11px;height:11px;border-radius:9px`))
const couch=[piece(`left:12px;top:14px;width:25px;height:16px;border-radius:5px;background:${white}`),piece(`left:8px;top:23px;width:33px;height:13px;border-radius:4px;background:${white};border-top:3px solid ${ink}`),...[11,34].map(x=>piece(`left:${x}px;top:34px;width:4px;height:5px;background:${white}`))]
export const buttons=[remote,cycle,couch].map(children=>spawn({press:{},children,style:'position:absolute'}))
let last=''
export function panel(pick,seated){
 if(!cleared){clearPrevious();cleared=true}
 const next=pick+':'+seated+':'+pointer.touch
 if(next===last)return
 last=next
 buttons.forEach((b,i)=>{const d=i?54:76;b.style=`position:absolute;right:calc(env(safe-area-inset-right) + ${i===2?104:i===1?26:15}px);bottom:calc(env(safe-area-inset-bottom) + ${i===1?101:i===2?20:14}px);width:${d}px;height:${d}px;border-radius:50%;border:2px solid ${i?i===2&&seated?colors[pick]:'#ffffff66':'#ffffffba'};background:${i?ink+'ed':colors[pick]};box-shadow:0 3px 8px #08051566;&:active{transform:scale(.91)}`})
}
// A lounge already open when the old text controls were replaced can keep its old boxes.
const oldLines=['i’ll take it from here.','my couch is inside.','the cape needs a minute.',"ah, that's better.",'just like the brochure.','too heroic.']
function clearPrevious(){
 for(const b of having('text','style')){
  const txt=b.text
  if(txt&&(txt.startsWith('LOUNGE    lot')||txt.startsWith('LOT    ← home')||oldLines.includes(txt)||txt.includes('Remote\n')||txt.endsWith('Next color')||txt==='E · Sit'||txt==='E · Stand'))destroy(b)
 }
}
let cleared=false
