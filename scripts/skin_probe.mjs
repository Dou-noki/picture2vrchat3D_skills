// Instrument only qa/measure.html. The delivered HTML and project sources stay unchanged.
import fs from 'node:fs'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
const {chromium}=createRequire(import.meta.url)(process.env.STUDIO_PLAYWRIGHT||'playwright')
const cfg=JSON.parse(fs.readFileSync('../design.json','utf8'))
const sha256=createHash('sha256').update(fs.readFileSync('../'+cfg.name+'_全身.glb')).digest('hex')
process.env.PROBE='1'
await import(pathToFileURL(process.cwd()+'/pack.mjs').href)
const hook=`
window.studioSkinProbe=()=>{
 const skin={},samples=[]
 avatar.updateMatrixWorld(true)
 const m=new T.Matrix4()
 avatar.traverse(o=>{
  if(!o.isSkinnedMesh)return
  const r=o.skeleton,pt=o.geometry.attributes.position
  r.bones.forEach((b,i)=>{
   if(!skin[b.name])skin[b.name]=m.copy(o.matrixWorld).multiply(o.bindMatrixInverse).multiply(b.matrixWorld).multiply(r.boneInverses[i]).multiply(o.bindMatrix).toArray()
  })
  if(o.morphTargetDictionary&&Object.keys(o.morphTargetDictionary).length)return
  if(samples.length<8){
   const i=Math.floor(pt.count*.68)
   samples.push([new T.Vector3().fromBufferAttribute(pt,i).toArray(),o.getVertexPosition(i,new T.Vector3()).applyMatrix4(o.matrixWorld).toArray()])
  }
 })
 return {skin,samples}
}`
const file='qa/measure.html',html=fs.readFileSync(file,'utf8'), mark=';const urls=[];for(let s of src){'
if(!html.includes(mark))throw Error('Review packaging hook before sampling this viewer')
fs.writeFileSync(file,html.replace(mark,';src[src.length-1]+='+JSON.stringify('\n'+hook)+mark))
const browser=await chromium.launch({channel:process.env.ART_CHANNEL==='chromium'?undefined:(process.env.ART_CHANNEL||'chrome'),headless:true,args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage({offline:true,viewport:{width:460,height:700}})
 await page.goto(pathToFileURL(file).href+'?test')
 await page.waitForFunction(()=>window.ready,null,{timeout:38000})
 const frames=await page.evaluate(n=>{
  const poses=[...document.querySelectorAll('[data-pose]')].map(e=>e.dataset.pose),frames={}
  for(const mode of [...poses,'spread']){
   window.shot('full','rest',0,0,0,mode)
   frames[mode]=window.studioSkinProbe()
   if(n && mode!=='spread')for(const t of [.71,2.28,3.93]){
    window.shot('full','rest',0,t,1,mode)
    frames[mode+'@'+t]=window.studioSkinProbe()
   }
  }
  if(n)for(const [i,a] of poses.entries())for(const b of poses.slice(i+1))for(let k=1;k<=n;k++){
   const u=k/(n+1)
   window.midShot(a,b,u,1.27)
   frames[a+'->'+b+'@'+u.toFixed(3)]=window.studioSkinProbe()
  }
  return frames
 },Number(process.argv[2]??3))
 fs.writeFileSync('qa/contact-poses.json',JSON.stringify({sha256,frames}))
 console.log(Object.keys(frames).length,'rendered pose samples')
}finally{await browser.close()}
