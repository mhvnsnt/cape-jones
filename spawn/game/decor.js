import {build,material} from 'lib/mesh'
export {attributes} from 'lib/mesh'
export const schema='bool',bounds=100
export const surfaces={oak:'cdn/texture-walnut-floorboards.png.pbr.json',road:'cdn/texture-dark-cracked-asphalt.png.pbr.json',wall:'cdn/texture-muted-blue-plaster.png.pbr.json',cloth:'cdn/texture-burnt-orange-velvet.png.pbr.json'}
export const shader=material(surfaces)
export function mesh(m){build(m,g=>{
let black=[.2,.034,285],wood=[.42,.08,42],gold=[.78,.13,72],ivory=[.86,.045,77],red=[.46,.07,29],blue=[.36,.08,270]
function box(c,x,y,z,w,h,d,b=.02){g.save();if(typeof c=='string')g.surface(c,2);else g.color(...c);g.box([x-w/2,y-h/2,z-d/2],[x+w/2,y+h/2,z+d/2],b);g.restore()}
function rod(c,x,z,y,h,r,r2=r){g.color(...c);g.cylinder([x,y,z],[x,y+h,z],r,r2)}
box('oak',0,-.1,0,10,.2,7);box('wall',0,2,-3,10,4,.2);box(wood,0,.1,-2.85,10,.2,.11)
for(let s of [-1,1]){for(let z of [-2.1,2.1])box('wall',5*s,2,z,.17,4,2.5);for(let z of [-.85,.85])box(wood,5*s,1.5,z,.25,3,.17);box(wood,5*s,3,0,.25,.22,2)}
box('cloth',0,.32,-1.66,3.9,.45,1.15,.12);for(let i=-1;i<=1;i++){box('cloth',1.19*i,.54,-1.6,1.19,.2,1,.085);box('cloth',1.19*i,.99,-2.11,1.2,1.04,.37,.14);for(let j of [-.23,.23]){g.color(...wood);g.sphere([i*1.19+j,1.1,-1.919],.035)}}
for(let s of [-1,1]){box('cloth',s*1.91,.62,-1.63,.43,.81,1.26,.16);g.save();g.translate(s*1.42,.98,-1.57);g.rotate(-.19,0,-s*.36);box(s<0?gold:blue,0,0,0,.68,.72,.29,.13);g.restore()}
for(let i=0;i<5;i++)rod(i%2?wood:gold,0,.21,.003*i,.005,2-i*.067)
rod(red,0,.21,.016,.005,1.65)
rod(black,2.82,-1.9,0,.08,.35);rod(gold,2.82,-1.9,0,2,.036);rod(ivory,2.82,-1.9,1.68,.61,.46,.29)
box(wood,-3.61,.36,-1.65,2,.72,.85);box(black,-3.61,1.46,-1.65,1.95,1.37,.69,.11);box(blue,-3.73,1.48,-1.29,1.5,1.12,.14,.069);for(let i=0;i<3;i++){g.color(...gold);g.cylinder([-2.82,1.17+i*.31,-1.33],[-2.82,1.17+i*.31,-1.24],.077)}
for(let i=-1;i<=1;i++){box(wood,i*1.11,2.38,-2.83,.94,1.23,.1);box(ivory,i*1.11,2.38,-2.77,.86,1.15,.03);box(blue,i*1.11,2.38,-2.74,.71,.99,.03);g.color(...gold);g.sphere([i*1.11,2.59-i*.14,-2.71],[.218,.218,.02]);for(let j=-2;j<=2;j++)box(black,i*1.11+j*.135,2.02,-2.68,.14,.27+.16*Math.cos(i+j),.04)}
box('road',16,-.11,0,22,.22,18);for(let i=0;i<7;i++){box(ivory,6+i*3,.004,-1,.102,.01,5);box(ivory,7.5+i*3,.105,-3.4,1.9,.21,.34,.065)}
for(let i=0;i<16;i++){let x=4+i*1.6;box(black,x,.6,-6,1.59,1.2,.36);let h=2+(i*17%9);box(blue,x,h/2,-12,1.6,h,3);for(let j=0;j<h-1;j++)box((i+j)%3?black:gold,x,j+1,-10.48,.81,.45,.1)}
rod(black,11,-2,0,4.1,.087);rod(wood,11,-2,0,.64,.24,.155);box(black,10.28,4,-2,1.6,.115,.17);box(black,9.51,3.92,-2,.87,.23,.47,.08)
for(let x of [15,20]){box(red,x,.68,-2,2.36,.83,4,.18);box(black,x,1.24,-2.5,2,.85,2.43,.27);for(let s of [-1,1]){g.color(...black);for(let z of [-3,-.77])g.cylinder([x+s*.8,.39,z],[x+s*1.21,.39,z],.39);box(ivory,x+s*.73,.81,.02,.61,.21,.09)}}
},surfaces)}
