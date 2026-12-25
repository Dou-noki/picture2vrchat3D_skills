import fs from 'node:fs'
import {createRequire} from 'node:module'
import {createHash} from 'node:crypto'
import {capturePortrait} from './portrait-capture.mjs'

const source = process.argv[2]
const metadata = JSON.parse(fs.readFileSync('native.json', 'utf8'))
const {style, identity} = JSON.parse(fs.readFileSync('../design.json', 'utf8'))
const hash = createHash('sha256').update(fs.readFileSync(source)).digest('hex')
if(metadata.character !== style || hash !== metadata.original['互动预览.html']) {
  throw Error('The reference viewer must match the reference model.')
}
const {chromium}=createRequire(import.meta.url)(process.env.STUDIO_PLAYWRIGHT||'playwright')
const browser=await chromium.launch({
  channel:process.env.ART_CHANNEL==='chromium'?undefined:process.env.ART_CHANNEL||'chrome',
  args:['--ignore-gpu-blocklist','--enable-webgl','--enable-unsafe-swiftshader']
})
try {
  const page = await browser.newPage({offline:true})
  const errors = []
  page.on('pageerror', err=>errors.push(err.message))
  await capturePortrait(page, source, identity.study.frame, 'reference/')
  if (errors.length) throw Error(errors.join('\n'))
  console.log('Verified and captured reference', style, hash)
} finally {
  await browser.close()
}
