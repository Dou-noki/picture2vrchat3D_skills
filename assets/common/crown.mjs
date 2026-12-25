// Draw a single colour field across the rear shell. X goes from temple to temple,
// Y follows meridian distance. A woven band lies just below the specular arc.
import fs from 'node:fs'
export async function paintCrown(sharp,col,settings){
 const m=settings.strength??1
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="3072" height="2304" viewBox="0 0 2048 1536">'
 function grad(name,stops,x=false){
  svg+='<defs><linearGradient id="'+name+'" x2="'+(x?'100%':'0%')+'" y2="'+(x?'0%':'100%')+'">'+stops.map(([k,v,a=1])=>'<stop offset="'+k+'%" stop-color="'+col(v)+'" stop-opacity="'+a+'"/>').join('')+'</linearGradient></defs>'
  svg+='<rect width="2048" height="1536" fill="url(#'+name+')"/>'
 }
 function mark(d,c,o){svg+='<path fill="'+col(c)+'" opacity="'+Math.min(.99,m*o)+'" d="'+d+'"/>'}
 grad('paint',[[0,.424],[5,.578],[13,.65],[18.5,.705],[25,.65],[34,.568],[38,.533],[44,.592],[55,.627],[68,.591],[78,.643],[92,.636],[100,.748]])
 grad('length',[[0,.29,.85],[6,.41,.39],[17,.55,.02],[38,.47,.03],[67,.56,.11],[87,.58,.24],[94,.42,.45],[100,.25,.86]],true)
 function nib(x,y,end,z,lean,b,c,a){
  const gap=z-y
  mark('M'+x+' '+y+' C'+[x+lean+b,y+gap*.25,end+lean*.57+b,z-gap*.31,end,z]+' C'+[end+lean*.57-b*.3,z-gap*.31,x+lean-b*.3,y+gap*.25,x,y]+'Z',c,a)
 }
 // Fine glazes between groups, leaving large quiet passages in the upper half.
 for(let i=0;i<53;i++){
  let x=13+39*i+21*Math.sin(i*4.37), y=71+107*Math.sin(i*.95)
  nib(x,y,x+19*Math.cos(i),493+95*Math.sin(i*5.2),27*Math.sin(i*1.91),1+i%6,i%2?.86:.36,i%2?.107:.064)
 }
 for(let [i,x] of [64,147,312,435,590,749,906,1084,1193,1382,1531,1671,1804,1934].entries()){
  const v=36*Math.cos(i*1.91),ex=x+31*Math.cos(i*1.68)
  nib(x,34+i%3*24,ex,580+22*Math.sin(i),v,42,.46,.18)
  nib(x-3,43+i%5*16,ex-16,602+15*Math.cos(i),v,-19,.83,.12)
  if(![1,4,5,7,11].includes(i)){
   nib(x,136+(i%4)*39,ex,584,v,4.3,.18,.46)
   nib(x+7,250+i%4*38,ex+5,601,v,2.1,.30,.48)
  }
 }
 for(let side of [-1,1]){
  svg+='<g transform="translate(1024 0) scale('+side+' 1)">'
  mark('M18 577 Q145 570 214 333 Q173 519 77 589 L11 590Z',.375,.26)
  mark('M160 592 Q415 540 502 381 Q418 552 216 604Z',.41,.33)
  mark('M442 562 Q680 454 721 273 Q708 400 665 435 Q728 408 775 319 Q690 515 523 587Z',.375,.26)
  mark('M623 527 Q897 353 908 201 Q896 426 774 541Z',.34,.32)
  nib(327,577,616,296,106,7,.214,.36)
  nib(344,568,550,403,67,-15,.82,.31)
  nib(16,490,56,276,16,5,.29,.23)
  svg+='</g>'
 }
 // Broken but aligned arc. No rectangular facets stacked on neighbouring locks.
 for(let [k,[x,w]] of [[138,29],[193,68],[273,23],[322,111],[450,76],[531,35],[640,126],[770,38],[831,113],[955,56],[1019,91],[1118,24],[1173,112],[1296,55],[1418,108],[1537,47],[1648,75],[1742,59],[1842,29],[1898,38]].entries()){
  const y=284+Math.sin(.61*k)*5-23*((x-1024)/1000)**2,h=16+w*.25+8*Math.sin(k*2.3)
  mark('M'+x+' '+y+'q'+[w*.52,4,w,0]+'l'+[-w*.086,h*.86]+'q'+[-w*.45,h*.32,-w*.78,1]+'Z',.93,.286+.09*Math.sin(k*.5))
 }
 for(let i=0;i<13;i++){
  const x=i*2048/12, am=42*Math.sin(i*1.97), y=577+(i%3)*17
  nib(x,y,x,1514,am,120*Math.sin(i+3),.36,.215)
  nib(x+31,556,x-11,1507,am,16,.88,.19)
  nib(x+6,640+(i%4)*56,x,1498,am,6,.18,.54)
  nib(x-28,917+(i%3)*46,x-46,1550,am,18,.41,.24)
  nib(x,1041,x,1536,4,17,.34,.33)
  nib(x,1078,x,1576,1,5,.15,.78)
  nib(x,1083,x,1576,-1,-5,.16,.78)
  nib(x-36,1335,x-81,1540,-12,9,.96,.51)
  nib(x+69,571,x+64,1443,am,5,.83,.27)
  nib(x+70,910,x+45,1509,-am,29,.86,.16)
  if(i%3===0)nib(x+75,780,x+92,1440,-am,3,.25,.47)
  for(let j=0;j<6;j++)nib(x+j*25,548+57*j,x+j*22,1075+54*j,am,2.9,.36,.115)
 }
 svg+='</svg>'
 fs.writeFileSync('qa/CrownPaint.svg',svg)
 await sharp(Buffer.from(svg)).png({compressionLevel:7}).toFile('art/Crown.png')
}
