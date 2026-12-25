import fs from 'node:fs'
let modules=['three.core.min.js','three.module.min.js','BufferGeometryUtils.js','GLTFLoader.js','OrbitControls.js'].map(k=>fs.readFileSync('vendor/'+k,'utf8'))
modules.push(fs.readFileSync('viewer.js','utf8')+(process.env.PROBE?'\n'+fs.readFileSync('probe.js','utf8'):''))
const b64=fn=>fs.readFileSync(fn).toString('base64')
const label=JSON.parse(fs.readFileSync('../design.json','utf8')).name
let payload={glb:b64('../'+label+'_全身.glb')}
for(let i of ['Hair_Clipping','Face_Effect_Clipping','Face_EmissionMask','Hair_Matcap','Hair_MatcapMask'])payload[i]=b64(i+'.png')
let html=fs.readFileSync('page.html','utf8')
html+='\n<!-- '+fs.readFileSync('vendor/LICENSE','utf8')+' -->\n<script type="application/json" id="pack">'+JSON.stringify(payload)+'</script>\n<script>\nconst src='+JSON.stringify(modules).replaceAll('</','<\\/')+
 fs.readFileSync('boot.txt','utf8')
fs.writeFileSync(process.env.PROBE?'qa/measure.html':'../'+label+' · 全身预览.html',html)
