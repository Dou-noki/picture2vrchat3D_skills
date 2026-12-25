import {capturePortrait} from './portrait-capture.mjs'
import fs from 'node:fs'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
const req=createRequire(import.meta.url)
const {chromium}=req(process.env.STUDIO_PLAYWRIGHT||'playwright')
const validator=req(process.env.GLTF_VALIDATOR||'gltf-validator')
const cfg=JSON.parse(fs.readFileSync('../design.json','utf8'))
const file='../'+cfg.name
const buf=fs.readFileSync(file+'_全身.glb')
const doc=JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12)))
const issues=(await validator.validateBytes(new Uint8Array(buf),{maxIssues:50})).issues
console.log(cfg.name,issues.numErrors,'errors',issues.numWarnings,'warnings')
fs.writeFileSync('qa/validation.json',JSON.stringify(issues,null,2))
if(issues.numErrors)console.log(issues.messages.filter(x=>x.severity===0).slice(0,3))
const failures=[]
const browser=await chromium.launch({channel:process.env.ART_CHANNEL==='chromium'?undefined:process.env.ART_CHANNEL||'chrome',args:['--ignore-gpu-blocklist','--enable-webgl','--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage({viewport:{width:800,height:1040},offline:true})
 page.on('pageerror',e=>{console.log(e.message.slice(0,350));failures.push(e.message)})
 page.on('console',msg=>{if(['warning','error'].includes(msg.type())&&failures.length<3){console.log(msg.text().slice(0,470));if(msg.type()==='error'||msg.text().includes('unavailable'))failures.push(msg.text())}})
 page.on('request',r=>{if(/^https?:/.test(r.url()))failures.push(r.url())})
 await page.goto(pathToFileURL(file+' · 全身预览.html').href+'?test')
 await page.waitForFunction(()=>window.ready,null,{timeout:60000})
 const stats=await page.evaluate(()=>({...window.diagnostic(),poses:[...document.querySelectorAll('[data-pose]')].map(b=>b.dataset.pose)}))
 const expressions=doc.meshes.find(o=>o.extras?.targetNames?.includes('blink')).extras.targetNames
 console.log(stats.joints,stats.shapes,stats.triangles,stats.poses.join(','))
 if(stats.shapes!==expressions.length||stats.poses.length<3||doc.buffers.some(b=>b.uri)||doc.images.some(i=>i.uri))throw Error("Incomplete mesh or runtime")
 const captures=[['face','face','rest',0],['full','full','welcome',0],['rear','full','rest',Math.PI],['angle','face','welcome',.72],['nape','bust','rest',-2.24],['hello','full','joy_2',-.25,'wave'],['victory','torso','eye_blink_1_R',.28,'peace'],['side','full','rest',-1.57],['smile','face','joy_1',.18],['blush','face','shy',-.25],['crown','face','rest',Math.PI],['rearSide','face','rest',2.15]]
 for(const [name,...opt] of captures){
  await page.evaluate(([p,e,y,pose])=>window.shot(p,e,y,0,0,pose),opt)
  await page.screenshot({path:'qa/'+name+'.jpg',type:'jpeg',quality:94})
 }
 const stages=await page.evaluate(()=>typeof window.groomStage==='function')
 if(stages){
  for(let i=0;i<=3;i++){
   const mask=await page.evaluate(stage=>{const state=window.groomStage(stage);window.shot('face','rest',-.06);return state},i)
   if(mask.filter(Boolean).length!==i)throw Error('Fringe isolation error '+i)
   await page.screenshot({path:'qa/layer-'+i+'.jpg',type:'jpeg',quality:92})
  }
 }
 for(const mode of stats.poses){
  await page.evaluate(m=>window.shot('full','welcome',.16,.71,1,m),mode)
  await page.screenshot({path:'qa/pose-'+mode+'.jpg',type:'jpeg',quality:93})
 }
 await page.evaluate(({expressions,poses})=>{
   for(const e of expressions)window.shot('face',e)
   for(const m of poses)window.shot('full','welcome',.2,1,1,m)
 },{expressions,poses:stats.poses})
 // Recreate the same camera and crop as the approved, separately captured portraits.
 await capturePortrait(page, file+' · 全身预览.html', cfg.identity.study.frame, 'qa/match-')
 await page.setViewportSize({width:1360,height:877})
 await page.goto(pathToFileURL(file+' · 全身预览.html').href)
 await page.waitForFunction(()=>window.ready,null,{timeout:55000})
 await page.evaluate(()=>{const a=document.getElementById('alive');if(a?.checked)a.click()})
 const screens=[]
 const screen=async tag=>{
  await page.waitForTimeout(750)
  const result=await page.evaluate(()=>{
   const mark=document.querySelector('header svg')
   const r=mark?.getBoundingClientRect()
   return {width:innerWidth,height:innerHeight,overflow:document.documentElement.scrollWidth>innerWidth+1,hasMark:!!(r&&r.width&&r.height),hasModel:!!document.querySelector('#stage canvas')}
  })
  if(!result.hasModel||result.overflow||(!result.hasMark&&result.width>700))throw Error('Preview layout '+tag+' '+JSON.stringify(result))
  screens.push({tag,...result})
  await page.screenshot({path:'qa/ui-'+tag+'.jpg',quality:92,type:'jpeg'})
 }
 await screen('day')
 await page.evaluate(()=>document.getElementById('dark').click());await screen('night')
 await page.evaluate(()=>document.getElementById('dark').click())
 await page.setViewportSize({width:390,height:844});await screen('mobile')
 await page.click('[data-cam=face]');await screen('close')
 const report={name:cfg.name,screens,fringeStages:stages?4:0,sha256:createHash('sha256').update(buf).digest('hex'),...stats,expressions,glbErrors:issues.numErrors,glbWarnings:issues.numWarnings,failures}
 fs.writeFileSync('qa/check.json',JSON.stringify(report,null,2))
 if(issues.numErrors||failures.length)throw Error('See validation.json and check.json')
}finally{await browser.close()}
