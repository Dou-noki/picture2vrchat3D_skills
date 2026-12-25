import {pathToFileURL} from 'node:url'

// Both sides must have the same FOV, orientation, resolution and expression.
export async function capturePortrait(page, file, frame, prefix){
 const [x,y]=frame
 if(!(x>=259&&x<=521&&y>=252&&y<=631))throw Error("identity.study.frame must center the crop inside a 780 × 890 portrait.")
 await page.setViewportSize({width:1560,height:1780})
 await page.goto(pathToFileURL(file).href+'?test')
 await page.waitForFunction(()=>window.ready,null,{timeout:55000})
 const portraits=[['front',0,'rest'],['welcome',0,'welcome'],['tilt',.82,'welcome'],['shy',.1,'shy'],['wink',-.29,'eye_blink_1_R'],['closed',0,'blink'],['profile',1.42,'rest']]
 for(const [name,angle,expression] of portraits){
  await page.evaluate(([a,e])=>window.shot('face',e,a,0,0,'rest'),[angle,expression])
  const photo=(tag,dx,dy,w,h,q)=>page.screenshot({path:prefix+tag+'.jpg',type:'jpeg',quality:q,clip:{x:(x+dx)*2,y:(y+dy)*2,width:w*2,height:h*2}})
  await photo(name,-259,-252,518,511,92)
  if(name==='front')await photo('eyes',-175,-93,350,180,98)
 }
}
