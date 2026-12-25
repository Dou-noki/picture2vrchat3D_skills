// Non-destructive light table. All paths resolve from a studio project's 工程/ folder.
// Each view is index (1-based), outer pupil left x,y and right x,y in the original.
// Only the viewport is rolled and magnified. Use the real image for color and proportions.
import fs from 'node:fs'
import {createRequire} from 'node:module'
const {chromium}=createRequire(import.meta.url)(process.env.STUDIO_PLAYWRIGHT||'playwright')
const doc=JSON.parse(fs.readFileSync('../design.json','utf8')),args=process.argv.slice(2)
if(!args.length) throw Error('node align.mjs 2,ax,ay,bx,by [1,...]')
const browser=await chromium.launch({channel:process.env.ART_CHANNEL==='chromium'?undefined:(process.env.ART_CHANNEL||'chrome'),headless:true})
try{
 const page=await browser.newPage({offline:true,viewport:{width:620*args.length,height:740}})
 let lay=''
 for(let a of args){
  const [idx,x1,y1,x2,y2]=a.split(',').map(Number),path='../'+doc.references[idx-1].path
  const d=Math.hypot(y2-y1,x2-x1),r=-Math.atan2(y2-y1,x2-x1)
  if(!(d>2&&x1<x2))throw Error(a+' requires two distinct ordered pupils')
  const type=path.split('.').at(-1).toLowerCase().replace(/^jpg$/,'jpeg')
  lay+='<div><img style="transform-origin:0 0;transform:translate(310px,425px) rotate('+r+'rad) scale('+210/d+') translate('+(-(x1+x2)/2)+'px,'+(-(y1+y2)/2)+'px)" src="data:image/'+type+';base64,'+fs.readFileSync(path).toString('base64')+'"/></div>'
 }
 await page.setContent('<!DOCTYPE html><style>body{display:flex;margin:0}div{width:620px;height:740px;overflow:hidden;position:relative}img{position:absolute;top:0;left:0}div:after{content:"";position:absolute;inset:0;border:1px solid #251f2540;background:linear-gradient(transparent 424px,#259dd849 424px 426px,transparent 426px),linear-gradient(90deg,transparent 309px,#259dd835 309px 311px,transparent 311px)}</style>'+lay)
 await page.evaluate(()=>Promise.all(Array.from(document.images,i=>i.decode())))
 fs.mkdirSync('qa',{recursive:true})
 await page.screenshot({path:'qa/align.png'})
}finally{await browser.close()}
