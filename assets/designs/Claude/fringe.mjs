// Author UV artwork on a flat 4096×1536 atlas. The 3D cut, placement and movement
// are independent of this drawing. Each lane has a different pen silhouette.
import {createRequire} from 'node:module'
import fs from 'node:fs'
const sharp=createRequire(import.meta.url)(process.env.STUDIO_SHARP||'sharp')
const card=JSON.parse(fs.readFileSync('../design.json','utf8'))
const opts=card.identity.hair,paint=opts.paint||{},phi=paint.shine??1
const ramp=(opts.ramp||card.brief.palette.hair).map(x=>[0,2,4].map(i=>parseInt(x.slice(i,i+2),16)))
function col(t){
 const pos=Math.min(7.999,Math.max(0,t*8)),i=Math.floor(pos)
 return '#'+ramp[i].map((v,c)=>Math.round(v+(ramp[i+1][c]-v)*(pos-i)).toString(16).padStart(2,'0')).join('')
}
const W=4096,H=1536
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" viewBox="0 0 4096 1024" preserveAspectRatio="none">'
const grad=(id,colors,h=false)=>'<linearGradient id="'+id+'" x1="0%" x2="'+(h?'100%':'0%')+'" y1="0%" y2="'+(h?'0%':'100%')+'">'+colors.map(([p,c,a=1])=>'<stop offset="'+p+'%" stop-color="'+col(c)+'" stop-opacity="'+a+'"/>').join('')+'</linearGradient>'
const ink=col(.116),edge=col(.24)
for(let i=0;i<16;i++){
 const fine=i>=5&&i<=7,long=i>11,dim=i===0||i===10||i===11
 const value=[.428,.656,.618,.661,.661,.538,.728,.619,.576,.636,.525,.348,.595,.662,.626,.636][i]+(paint.lift||0)
 const id='k'+i
 svg+='<g transform="translate('+i*256+' 0)"><defs><clipPath id="c'+i+'"><rect width="256" height="1024"/></clipPath>'
 svg+=grad(id,[[0,value-.168],[16,value-.052],[32,value-.011],[44,value+.034],[63,value-.002],[83,value-.017],[100,value+.096]])
 svg+=grad('b'+id,[[0,.225,.67],[9,.273,.24],[27,.474,.054],[55,.773,.055],[75,.855,.122],[94,.377,.21],[100,.25,.61]],true)
 svg+=grad('g'+id,[[0,.92,0],[27,.82,.01],[39,.859,.28],[43,.851,.31],[51,.884,.047],[75,.845,0],[100,.88,.35]])
 svg+='</defs><g clip-path="url(#c'+i+')">'
 const plane=(g,a=1)=>svg+='<rect width="256" height="1024" fill="url(#'+g+')" opacity="'+a+'"/>'
 const line=(d,c,op=1,w=0)=>svg+='<path d="'+d+'" opacity="'+op+'" '+(w?'stroke="'+c+'" fill="none" stroke-width="'+w+'" stroke-linecap="round"':'fill="'+c+'"')+'/>'
 plane(id);plane('b'+id,.72)
 if(!dim)plane('g'+id,long?.49:.67)
 const low=col(value-.21),hi=col(value+.128)
 // A pointed hatching stroke, often laid over a broader, softer wedge.
 function feather(x,y,z,b,bend,w,c,a){
  const d=b-y
  line('M'+x+' '+y+' C'+(x+bend+w)+' '+(y+d*.31)+' '+(z+bend*.63+w)+' '+(y+d*.74)+' '+z+' '+b+' C'+(z+bend*.63-w*.28)+' '+(y+d*.74)+' '+(x+bend-w*.28)+' '+(y+d*.31)+' '+x+' '+y+'Z',c,a)
 }
 if(i%2){svg+='<g transform="translate(256 0) scale(-1 1)">'}else svg+='<g>'
 line('M-1 0H90 Q13 182 29 359 Q8 305 16 171 Q10 251 7 504 L0 785Z',low,.43)
 line('M256 -1H161 Q229 72 234 259 L237 202 Q251 308 256 397Z',low,.58)
 line('M256 499 Q225 728 168 821 Q209 783 217 756 Q195 865 118 1031 H259Z',low,.41)
 line('M2 566 Q38 870 106 975 Q57 927 41 851 Q52 944 91 1033 H0Z',hi,.59)
 line('M249 604 Q241 726 113 928 Q231 770 249 655Z',col(.9),.36)
 feather(10,239,50,558,-14,4,col(.386),.44)
 feather(27,769,127,1012,-28,4.7,col(.96),.57)
 feather(244,51,164,452,14,8,hi,.27)
 feather(51,-4,143,332,18,17,hi,.146)
 feather(91,3,174,327,18,2.8,hi,.34)
 feather(136,748,189,1004,-6,5,hi,.28)
 for(let j=0;j<14;j++){
  let x=12+((j*127+i*65)%234),y=(j*53+i*31)%592,z=x+13*Math.sin(j*6.74+i)
  feather(x,y,z,y+168+((33*j+i*17)%282),9*Math.sin(x),1.1+.6*(j%4),j%2?hi:low,j%2?.17:.088)
 }
 svg+='</g>'

 // Unequal cel planes at the tips, separate line strokes, hand-set glints.
 const streaks={
  1:[[89,-5,58,891,-34,2.4],[80,609,203,1042,-18,3.7],[234,1038,215,551,24,3.6]],
  2:[[144,0,186,791,36,2.2],[29,186,76,623,-28,2.2],[239,713,129,1029,4,2.4]],
  3:[[124,-7,41,809,-29,2.7],[247,728,82,1032,22,3.7]],
  4:[[29,252,112,966,-27,2.6],[206,96,243,667,22,2.3],[215,622,146,1032,26,2.7]],
  8:[[64,-9,28,613,-31,2.7],[105,195,249,887,31,2.24]],
  9:[[85,-7,197,683,4,2.4],[28,620,169,1033,7,3.9]],
  12:[[76,86,161,625,-34,3.4],[248,695,133,1016,21,3.3]],
  13:[[137,0,34,562,-28,2.8],[23,610,126,992,-38,4.1]],
  14:[[66,0,159,531,14,2.9],[246,417,97,968,-12,3]],
  15:[[27,90,180,1014,4,2.5],[240,576,173,911,8,4.1]]
 }[i]||[]
 for(const [x,y,z,b,bend,w] of streaks){
  feather(x+4,y,z+5,b,bend,21,low,.36)
  feather(x-6,y,z-6,b,bend,5,hi,.57)
  feather(x,y,z,b,bend,w*2.16,ink,.71)
 }
 if(!dim&&!fine){
  const specs={
   1:[[7,52,392,44],[63,99,398,53],[108,191,402,60],[210,241,404,41]],
   2:[[64,102,397,43],[117,197,403,64],[203,221,397,34]],
   3:[[18,95,404,62],[104,158,399,55],[177,204,401,42]],
   4:[[61,91,405,28],[97,169,394,53],[185,198,392,36],[206,235,398,36]],
   8:[[21,45,384,38],[51,109,392,56],[126,144,408,38]],
   9:[[73,129,412,45],[138,174,400,46],[206,221,391,28]]
  }[i]||[[47,115,404,45],[130,168,399,34],[191,212,392,23]]
  for(let [x,z,y,h] of specs){
   let m=(x+z)/2,lean=(m-138)*-.096
   h=h*(i===1?.80:i===4?.69:.88)
   const d='M'+x+' '+y+' Q'+m+' '+(y+6)+' '+z+' '+(y+lean)+' L'+(z-3)+' '+(y+h*.77+lean)+' Q'+(m+5)+' '+(y+h*1.2)+' '+(x+4)+' '+(y+h*.95)+'Z'
   line(d,col(.933),phi*(long?.30:i===8?.445:.55))
  }
  if(i===1||i===4||i===9){
   line('M190 401 Q205 398 207 377 Q209 398 221 399 Q209 401 206 420 Q205 403 190 401',col(.995),.89*phi)
  }
  if(i===1||i===3||i===4)feather(119,402,140,430,4,15,col(.994),.28*phi)
  if(long){
   feather(90,749,234,693,4,12,col(.98),.27)
   feather(27,753,79,747,2,9,col(.97),.34)
  }
 }
 // Edge widths in the actual mesh follow a pressure curve, not UV stretch.
 line('M0 0H12Q14 250 8 492 Q10 759 14 1025H0Z',edge,.63)
 line('M0 0H7Q11 259 6 558L10 1025H0Z',ink,.85)
 line('M256 0H245Q242 266 246 534Q248 778 243 1025H256Z',edge,.67)
 line('M256 0H250Q245 256 250 657L246 1025H256Z',ink,.86)
 svg+='</g></g>'
}
svg+='</svg>'
fs.writeFileSync('qa/HairPaint.svg',svg)
await sharp(Buffer.from(svg)).png({compressionLevel:7}).toFile('art/Fringe.png')

if(opts.cap)await (await import('./crown.mjs')).paintCrown(sharp,col,opts.cap)

const {abs,min,max,cos,sin}=Math
const saturate=x=>max(0,min(1,x)),s=(a,b,x)=>{let t=saturate((x-a)/(b-a));return t*t*(3-2*t)}

const silver=t=>col(t).replace("#","").match(/../g).map(s=>parseInt(s,16))
async function locks(){
 const w=2048,h=2048,px=new Uint8ClampedArray(w*h*3)
 for(let y=0,j=0;y<h;y++)for(let x=0;x<w;x++,j+=3){
   const i=x>>8,q=(x%256-4)/248,v=y/h
   const e=abs(q*2-1),u=q+.018*sin(v*8+i)+.013*sin(v*19-i*1.84)
   const sway=sin(u*6.28+sin(6*v)+i),tips=s(.7,.93,v)
   const bead=(f,spread)=>s(spread,spread*.52,abs(f))
   const gleam=bead(v-.132-.017*sin(4*u)-.009*cos(u*17.+i),.049)*
             (.43+.44*bead(q-.58,.335)+.21*s(-.23,.03,sin(u*22+i)))
   const second=bead(v-.768-.041*sin(u*5+i),.097)
   const wisp=.009*sin(u*86.-v*3)+.004*cos(u*202.+v*5.)+.005*cos(u*125.-v*6.)
   let l=[.539,.632,.618,.648,.655,.636,.619,.598][i]
   l+=.034*cos(v*8.82+i*.62)+.022*sway-.036*s(.71,.98,e)-.082*s(.93,.993,e)+.01*sin(u*25-v*6)
   l+=.046*s(.42,.48,u)-.05*s(.55,.592,u)+.016*bead(u-.28,.033)+wisp
   l+=.094*gleam+.032*second+.028*tips
   if(i==6||i==7)l+=.033*cos(u*6.28+3.)-.057*s(.75,.985,e)
   const pix=silver(saturate(l))
   px[j]=pix[0];px[j+1]=pix[1];px[j+2]=pix[2]
 }
 await sharp(px,{raw:{width:w,height:h,channels:3}}).png({compressionLevel:6}).toFile('art/Copper.png')
}
await locks()
