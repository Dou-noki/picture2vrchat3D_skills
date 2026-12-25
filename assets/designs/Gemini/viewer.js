import * as T from 'three'
import {GLTFLoader} from './GLTFLoader.js'
import {OrbitControls} from './OrbitControls.js'
const $=a=>document.querySelector(a)
const data=JSON.parse($('#pack').textContent)
const bin=Uint8Array.from(atob(data.glb),a=>a.charCodeAt(0))
const texLoader=new T.TextureLoader()
async function texture(n,srgb=false){
 let t=await texLoader.loadAsync('data:image/png;base64,'+data[n])
 t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=4
 return {value:t}
}
let [{scene:avatar},hairClip,fxClip,glow,mc,mcMask]=await Promise.all([new GLTFLoader().parseAsync(bin.buffer,''),texture('Hair_Clipping'),texture('Face_Effect_Clipping'),texture('Face_EmissionMask'),texture('Hair_Matcap',true),texture('Hair_MatcapMask')])
$('#pack').remove()
const scene=new T.Scene(),camera=new T.PerspectiveCamera(25,1,.013,14),stage=$('#stage')
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
stage.appendChild(renderer.domElement)
const controls=new OrbitControls(camera,renderer.domElement)
controls.enableDamping=true;controls.dampingFactor=.12;controls.minDistance=.37;controls.maxDistance=5.2;controls.minPolarAngle=.68;controls.maxPolarAngle=1.62;controls.enablePan=true
const v=`
uniform vec2 browEase;
varying vec2 st;
varying vec3 nor,pos,P;
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
void main(){
 st=uv;P=position*1000.;
 #include <beginnormal_vertex>
 #include <skinbase_vertex>
 #include <skinnormal_vertex>
 #include <begin_vertex>
 #include <morphtarget_vertex>
 #ifdef Studio_Face
  if(uv.y<.047 && abs(uv.x-.5)<.138 && P.y>1115. && P.z>12.){
    float lift=(browEase.x+sign(P.x)*browEase.y)*(.43+.57*smoothstep(16.,35.,abs(P.x)));
    transformed.yz+=vec2(.001,.00019)*lift;
  }
 #endif
 #include <skinning_vertex>
 #include <project_vertex>
 nor=normalize(normalMatrix*objectNormal);pos=-mvPosition.xyz;
}`
const f=`
layout(location=1) out highp vec4 hairLayers;
varying vec2 st;
varying vec3 nor,pos,P;
uniform sampler2D base,hairClip,fxClip,glow,mc,mcMask;
uniform vec3 light,tint;
void main(){
 vec3 n=normalize(nor),V=normalize(pos);
 if(!gl_FrontFacing)n=-n;
 float dp=dot(n,normalize(light)),nv=max(0.,dot(n,V)),rim=pow(1.-nv,3.);
 #ifdef BASE_MAP
 vec3 a=pow(max(texture2D(base,st).rgb,vec3(0.)),vec3(.45454545));
 #else
 vec3 a=tint;
 #endif
 vec3 c=a;float alpha=1.;
 #if defined(Studio_Face)
 float mask=texture2D(glow,st).r;
 float side=abs(P.x);
 if(st.y>.54&&st.y<.98&&P.z>0.){
  float glabella=1.-smoothstep(0.,1.,length((P.xy-vec2(0.,1077.))/vec2(12.,6.)));
  c=mix(c,vec3(1.,.857,.866),.51*glabella);
  float soft=smoothstep(1109.,1128.,P.y)+.73*smoothstep(48.,70.,side);
  c-=vec3(.011,.079,.067)*min(soft,1.);
  c-=vec3(.0,.033,.015)*smoothstep(.31,.9,1.-nv);
 }
 if(st.y<.12&&P.y>1115.)c=mix(c,vec3(.34,.291,.456),.54*smoothstep(1115.,1123.,P.y));
 c*=1.-vec3(.032,.084,.064)*(1.-smoothstep(-.56,.10,dp))*(1.-mask);
 c+=.045*mask*a+rim*vec3(.055,.034,.062);
 #elif defined(Studio_Face_Effect)
 alpha=texture2D(fxClip,st).r;if(alpha<.01)discard;
 #elif defined(Fringe) || defined(Crown) || defined(Comet)
 c*=1.-vec3(.168,.239,.172)*(1.-smoothstep(.022,.102,dp));
 c+=vec3(.081,.053,.032)*smoothstep(.46,.74,dp)+rim*vec3(.057,.036,.033);
 c-=vec3(.072,.048,.035)*smoothstep(.21,.87,rim);
 #elif defined(Studio_Hair)
 float k=texture2D(hairClip,st).r;
 if(k<.08)discard;
 vec2 uv=clamp(n.xy*.455+.5,.01,.99);
 vec3 cap=texture2D(mc,vec2(uv.x,1.-uv.y)).rgb;
 c+=cap*texture2D(mcMask,st).rgb*.082;
 c*=1.-vec3(.058,.135,.087)*(1.-smoothstep(-.04,.24,dp));
 if(st.y>.72&&P.y<1100.){
  float bright=smoothstep(.92,.995,c.r);
  c=mix(c,vec3(.966,.97,1.),bright*.56);
 }
 float tail=1.-smoothstep(1071.,1173.,P.y);
 c-=vec3(.009,.011,.002)*tail;
 float crown=smoothstep(1181.,1240.,P.y);
 c+=crown*vec3(.026,.011,.002);
 c+=rim*vec3(.084,.052,.082);
 c-=vec3(.082,.098,.054)*smoothstep(.05,.86,rim);
 c-=vec3(.126,.121,.064)*(1.-smoothstep(946.,1118.,P.y))*(1.-smoothstep(-102.,12.,P.z))*smoothstep(-.1,.51,viewMatrix[2].z);
 #elif defined(HARD)
 float l=smoothstep(-.21,.14,dp)*.13+smoothstep(.25,.81,dp)*.08;
 vec3 k=reflect(-V,n);
 c*=vec3(.81,.775,.88)+l*vec3(1.,1.,.73);
 c+=rim*vec3(.195,.245,.266);
 c+=vec3(.21,.19,.17)*smoothstep(.56,.8,k.y)*smoothstep(-.65,.15,k.z);
 #if !defined(ArtVelvet) && !defined(ArtMidnight) && !defined(ArtRibbon)
 c+=vec3(.27,.23,.2)*smoothstep(.94,.99,dot(k,normalize(light)));
 #endif
 c=mix(c,c*vec3(.54,.49,.7),.68*(1.-smoothstep(.07,.24,nv)));
 #elif defined(WEAVE)
  float diffuse=smoothstep(-.37,.83,dp);
  float cel=.21*(1.-smoothstep(-.04,.015,dp))+.055*(1.-smoothstep(.44,.53,dp));
  float top=clamp(.54*n.y+.46,0.,1.);
  c*=vec3(.857,.885,.963)+vec3(.13,.099,.034)*diffuse+vec3(.024,.022,.029)*top-cel*vec3(.74,.66,.36);
  c+=.026*max(0.,dp)+vec3(.082,.057,.099)*rim;
  c+=vec3(.015,.023,.038)*smoothstep(.88,1.,dot(normalize(n),normalize(vec3(-.6,.47,.46))));
  c*=1.-.115*(1.-smoothstep(-.95,-.3,n.y));
  float shoulder=smoothstep(809.,912.,P.y)*(1.-smoothstep(947.,1020.,P.y))*(1.-smoothstep(57.,135.,abs(P.x)));
  float underSkirt=smoothstep(546.,718.,P.y)*(1.-smoothstep(145.,196.,abs(P.x)));
  float low=smoothstep(-.8,.51,dp);
  float shadow=max(.135*underSkirt,.138*shoulder)*(1.-smoothstep(10.,110.,P.z));
  float edgeT=smoothstep(.12,.73,1.-nv);
  c*=1.-vec3(.92,.91,.46)*shadow;
  c-=vec3(.054,.065,.021)*edgeT*(.30+.7*smoothstep(.22,.81,c.r));
  c-=vec3(.023,.029,.008)*(1.-low);
  float pixel=max(length(dFdx(P)),length(dFdy(P)));
  c+=(.008*sin(dot(P,vec3(3.55,3.2,3.4)))+.005*sin(dot(P,vec3(1.7,-4.,2.8))))*(1.-smoothstep(.23,.85,pixel));
  #if defined(Cl_night) || defined(Cl_indigo)
  c+=vec3(.034,.046,.084)*smoothstep(.53,.98,dp);
  #endif
 #elif defined(Skin)
 c*=1.-vec3(.034,.114,.098)*(1.-smoothstep(-.18,.17,dp));
 c+=rim*vec3(.04,.03,.052);
 float wrist=smoothstep(430.,460.,abs(P.x))*(1.-smoothstep(466.,488.,abs(P.x)));
 float fingers=smoothstep(477.,560.,abs(P.x));
 float leg=smoothstep(462.,548.,P.y)*(1.-smoothstep(550.,632.,P.y));
 c-=vec3(.063,.167,.138)*(.67*leg+.77*wrist+.35*fingers);
 c-=vec3(.03,.093,.067)*smoothstep(.21,.88,1.-nv);
 #else
 c=a;
 #endif
 c=(c-.49)*1.043+.468;gl_FragColor=vec4(c,alpha);
 #ifdef INK_LONG
  hairLayers=vec4(1.,0.,1.-smoothstep(1064.,1150.,P.y),1.);
 #elif defined(Studio_Hair)
  hairLayers=vec4(0.,1.,1.-smoothstep(1067.,1091.,P.y),1.);
 #else
  #ifdef WEAVE
  hairLayers=vec4(0.,0.,.93,1.);
  #elif defined(Skin)
  hairLayers=vec4(0.,0.,.68,1.);
  #else
  hairLayers=vec4(0.,0.,0.,alpha);
  #endif
 #endif
}`
const browEase={value:new T.Vector2()}
const light={value:new T.Vector3(-.48,.54,.78)},mats={},bones={},faces=[]
const hems=[],soles=[]
scene.add(avatar);avatar.updateMatrixWorld(true)
avatar.traverse(o=>{
 if(o.isBone){
  let parent=o.parent.getWorldQuaternion(new T.Quaternion())
  bones[o.name]={o,parent,inv:parent.clone().invert(),q:o.quaternion.clone()}
 }
 if(!o.isMesh)return
 o.frustumCulled=false
 let m=o.material,k=m.name
 if(o.morphTargetDictionary){
  if(o.morphTargetDictionary.FoldL!=null)hems.push(o)
  else faces.push(o)
 }
 if(k==='Cl_sole'){
  let p=o.geometry.attributes.position, ids=[]
  for(let i=0;i<p.count;i++)if(p.getY(i)<.013)ids.push(i)
  if(ids.length)soles.push([o,ids,p.getX(0)>0?'L':'R'])
 }
 let extra=['Fringe','Crown','Comet','Copper'].includes(k), id=k
 if(!mats[id]){
  let fx=k=='Studio_Face_Effect'
  if(m.map)m.map.anisotropy=8
  mats[id]=new T.ShaderMaterial({name:id,defines:{[k]:1,...(extra?{INK_LONG:1}:{}),...(k.startsWith("Cl_")?{WEAVE:1}:{}),...(k.startsWith("Art")?{HARD:1}:{}),...(m.map?{BASE_MAP:1}:{})},uniforms:{tint:{value:m.color.clone().convertLinearToSRGB()},base:{value:m.map},light,browEase,glow,hairClip,fxClip,mc,mcMask},vertexShader:v,fragmentShader:f,side:m.side,transparent:fx,depthWrite:!fx,polygonOffset:fx,polygonOffsetFactor:fx?-1:0,polygonOffsetUnits:fx?-1:0})
 }
 o.material=mats[id];o.renderOrder=k=='Studio_Face_Effect'?3:1
})
let triCount=0;avatar.traverse(o=>{if(o.isMesh)triCount+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3})
const pose=(name,x=0,y=0,z=0)=>{
 let b=bones[name]||bones[name.replaceAll(".","")];if(!b)return
 b.o.quaternion.copy(b.inv).multiply(new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'YXZ'))).multiply(b.parent).multiply(b.q)
}
// Camera-space contour and a soft second scale for shadows under the fringe and pin.
const targetColor=new T.WebGLRenderTarget(2,2,{count:2,samples:4,depthTexture:new T.DepthTexture(2,2,T.UnsignedIntType),minFilter:T.LinearFilter,magFilter:T.LinearFilter})
const postScene=new T.Scene(),quadCam=new T.OrthographicCamera(-1,1,1,-1,0,2)
const contour=new T.ShaderMaterial({
 uniforms:{layers:{value:targetColor.textures[1]},focal:{value:1},displayScale:{value:1},aimDepth:{value:1},img:{value:targetColor.texture},depths:{value:targetColor.depthTexture},res:{value:new T.Vector2(2,2)},clip:{value:new T.Vector2(camera.near,camera.far)}},
 vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`
 uniform sampler2D img,depths,layers;
 uniform float focal,displayScale,aimDepth;
 uniform vec2 res,clip;
 varying vec2 q;
 float z(vec2 u){return clip.x*clip.y/mix(clip.y,clip.x,textureLod(depths,u,0.).r);}
 void main(){
  vec4 c=texture2D(img,q);
  if(c.a<.003){gl_FragColor=vec4(0.);return;}
  float d=z(q), ink=0.,occl=0.,pen=0.;
  vec3 hair=texture2D(layers,q).rgb;
  float lock=clamp(hair.r+hair.g*hair.b*.93,0.,1.);
  // Compare apparent scale in CSS pixels, not supersampled render pixels.
  // At portrait distances keep the authored line. At full length allow
  // less contrast on the extra strand pass and on the outfit.
  // The resolved MSAA depth can be empty at a partially covered pixel.
  float apparentDepth=d>.994*clip.y?aimDepth:d;
  float pxPerMM=.001*focal/(displayScale*max(clip.x,apparentDepth));
  float farView=1.-smoothstep(.62,2.36,pxPerMM);
  float scale=clamp(.00057*focal/d,1.59,5.8);
  float weight=clamp((scale-1.)*.16+.766,.77,1.);
  // Apply a stronger stroke to the rim of individual hair layers.
  // Follow the visible side of the depth step, never a dark ring on the skin.
  float px=clamp(res.y/1050.,.82,2.55);
  vec2 dir=vec2(.951,.309);
  for(int i=0;i<8;i++){
   vec2 offset=dir/res*px;
   float a=z(q+offset*1.22);
   ink+=smoothstep(.0036,.0115,a-d);
   if(lock>.02){
    vec2 delta=dir/res*scale;
    float farZ=z(q+delta)-d;
    vec3 other=textureLod(layers,q+delta,0.).rgb;
    float gap=max(0.,hair.r+hair.g-other.r-other.g);
    float change=max(0.,max(hair.r-other.r,hair.g-other.g));
    float edge=smoothstep(.0017,.0065,farZ);
    float cut=.94*smoothstep(.18,.83,change)*smoothstep(.00075,.0033,farZ)*hair.b;
    cut=max(cut,hair.g*hair.b*other.r);
    // Ignore the seam where two nearly flush crown surfaces overlap.
    edge*=mix(1.,hair.b,hair.r*other.g);
    pen+=max(edge,max(cut,smoothstep(.18,.91,gap)*step(-.001,farZ)));
   }
   float b=d-z(q+(offset+vec2(-.54,1.27)/res*px)*4.1);
   occl+=smoothstep(.003,.012,b)*(1.-smoothstep(.048,.13,b));
   dir=mat2(.7071,.7071,-.7071,.7071)*dir;
  }
  vec3 color=c.rgb/max(c.a,.003);
  color*=1.-vec3(.061,.141,.098)*min(1.,occl*.17);
  vec3 wash=color;
  color=mix(color,min(color,vec3(.226,.21,.395)),(.765-.631*smoothstep(.012,.065,color.r-color.g))*smoothstep(.28,4.2,ink));
  float width=clamp((pen-.07)/3.03,0.,1.);
  float fabric=clamp(hair.b-hair.r-hair.g,0.,1.);
  color=mix(color,min(color,vec3(.218,.224,.435)),fabric*.55*smoothstep(.12,3.85,ink));
  color*=1.-vec3(.094,.134,.059)*min(1.,occl*.197)*fabric;
  float op=lock*weight*width;
  color=mix(color,min(color,vec3(.228,.239,.462)),op);
  // Blend the contour contribution only; preserve albedo, occlusion and
  // the fringe and eyes, even where MSAA only covers part of a pixel.
  float added=clamp(hair.r/max(c.a,.003),0.,1.);
  float tailored=clamp(fabric/max(c.a,.003),0.,1.);
  float relief=clamp(added*.32+tailored*.255,0.,.32);
  color=mix(color,wash,relief*farView);
  gl_FragColor=vec4(color*c.a,c.a);
 }`,
 depthWrite:false,depthTest:false
})
postScene.add(new T.Mesh(new T.PlaneGeometry(2,2),contour))
const track=$('#follow')
const stances={rest:'自然站姿',cheek:'轻点脸颊',paw:'猫爪',wave:'挥手',peace:'比耶',offer:'邀请'}
const rad=(x,y,z)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'YXZ'))
function rotateQ(key,q){
 let b=bones[key];if(!b)return
 b.o.quaternion.copy(b.inv).multiply(q).multiply(b.parent).multiply(b.q)
}
let bodyWeights={},poseStart=null,poseEnd='rest',poseAt=-2e3
const choice=$('#bodyPoses')
function pickStance(kind,instant=false){
 poseStart={...bodyWeights};poseAt=performance.now()-(instant?2000:0);poseEnd=kind
 if(instant)bodyWeights={[kind]:1}
 for(const b of choice.children)b.setAttribute('aria-pressed',b.dataset.pose===kind)
}
for(const [k,v] of Object.entries(stances)){
 let b=document.createElement('button')
 b.textContent=v;b.dataset.pose=k;b.setAttribute('aria-pressed',k==='rest')
 b.onclick=()=>{pickStance(k);changed=true}
 choice.appendChild(b)
}
function changePose(age){
 let p=T.MathUtils.smoothstep(age,0,760)
 bodyWeights={}
 if(p<1)for(let k in poseStart)bodyWeights[k]=poseStart[k]*(1-p)
 bodyWeights[poseEnd]=(bodyWeights[poseEnd]||0)+p
}
function forwardAxis(s,x,y,z,u,v,w){
 const d=new T.Vector3(x,s*y,s*z).normalize(),up=new T.Vector3(s*u,v,w),back=d.clone().cross(up).normalize()
 return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(d,back.clone().cross(d),back))
}
// Offsets use the shoulder pivot in author space. Solve both links for
// the cheek, paw and invitation silhouettes before the rest pose blend.
function duet(s,key,phase) {
 const sing=key==='cheek',cat=key==='paw',point=sing&&s<0
 const [x,y,z]=point?[112,1025,99]:cat?[161,977+phase*10,193]:key==='offer'?[253,856+29*s,161]:[273,897,138]
 const a=new T.Vector3(x-70.77,y-977,z+39)
 const l=a.length(),d=a.clone().normalize()
 const t=(l*l+200*200-185*185)/(2*l)
 const pole=new T.Vector3(point?1:.53,-1,.105)
 pole.addScaledVector(d,-pole.dot(d)).normalize()
 const e=d.clone().multiplyScalar(t).addScaledVector(pole,Math.sqrt(40000-t*t))
 const f=a.clone().sub(e).normalize();e.normalize()
 const up=forwardAxis(s,e.x,e.y,e.z,.96,.73,-.33)
 let fore=forwardAxis(s,f.x,f.y,f.z,.37,.37,1.)
 let hand
 if(point){
  fore=forwardAxis(s,f.x,f.y,f.z,.81,.31,.16)
  hand=forwardAxis(s,-.86,.416,-.41,.462,1.,-.37)
 }else if(cat){
  fore=forwardAxis(s,f.x,f.y,f.z,.56,.11,.9)
  hand=forwardAxis(s,-.191,.682,.68,.43,.67,-.74)
 }else{
  fore=forwardAxis(s,f.x,f.y,f.z,.5,-.71,-.34)
  hand=forwardAxis(s,.9,-.054,.35,.05,-.7,-.75)
 }
 return [up,up.clone().invert().multiply(fore),fore.clone().invert().multiply(hand)]
}
function bodyPose(wave,t,move){
 const {wave:greet=0,peace=0,sit=0,crouch=0,step=0,spread=0}=bodyWeights
 const {cheek=0,paw=0,offer=0}=bodyWeights
 const calm=1.-sit-crouch-step-spread-cheek*.83
 const shift=calm*(.03*wave(.75)+.008*wave(1.61,.6))
 pose('Spine',.13*crouch-.04*sit,-.06*step+.028*peace,.015*wave(1.1)*calm-shift*.38)
 pose('Hips',0,.082*step,0)
 for(const s of [-1,1]){
  let k=s==1?'L':'R'
  const raised=s<0?greet:peace
  let fwd=.21+.232*step*s+.12*sit+.43*crouch+.043*wave(.86,.24*s)
  let out=.854+.014*wave(1.1,s)+.031*s*shift-.038*step
  const up=rad(0,-fwd*s,-s*out).slerp(rad(-.11,-s*(.56+.033*peace),-s*(.60+.027*peace)),raised).slerp(rad(0,0,0),spread)
  up.slerp(rad(-.438,0,-.906*s),crouch)
  up.slerp(rad(-.317,.003*s,-.884*s),sit)

  const fore=rad(0,(-.408-.024*wave(1.36,s)-1.024*sit-.52*crouch)*s,-s*(.264-.053*step+.011*wave(.72,.68*s)))
  const lifted=rad(.26+.085*peace,0,s*(1.58+.078*peace+.083*greet*wave(3.81)))
  const lower=fore.slerp(up.clone().invert().multiply(lifted),raised).slerp(rad(0,0,0),spread)
  const seatFore=forwardAxis(s,-.364,-.307,.922,.592,.763,.305)
  const reach=forwardAxis(s,.15,-.203,.948,.785,.42,0)
  lower.slerp(up.clone().invert().multiply(reach),crouch)
  lower.slerp(up.clone().invert().multiply(seatFore),sit)

  const wrist=rad(-.05-.22*crouch+.095*wave(.89,s),(.107-.075*crouch)*s,(-.071-.029*wave(1.4,s)+.066*sit)*s)
  const openHand=forwardAxis(s,-.068+.204*wave(4.73)*greet,1.,.131,.075,.115,-1)
  wrist.slerp(lifted.clone().invert().multiply(openHand),raised)
  wrist.slerp(seatFore.clone().invert().multiply(forwardAxis(s,-.371,-.247,.92,.066,.993,.182)),sit)
  wrist.slerp(reach.clone().invert().multiply(forwardAxis(s,.074,-.126,.949,.53,.798,0)),crouch)
  wrist.slerp(rad(0,0,0),spread)
  const joint=[up,lower,wrist]
  let total=Math.max(0,1.-cheek-paw-offer)
  for(const key of ['cheek','paw','offer']){
    const t=bodyWeights[key]||0
    if(!t)continue
    total+=t
    const target=duet(s,key,wave(3.5,s*1.32))
    joint.forEach((q,i)=>q.slerp(target[i],Math.min(1.,t/total)))
  }
  ;['UpperArm','LowerArm','Hand'].forEach((name,i)=>rotateQ(name+k,joint[i]))
  ;['Index','Middle','Ring','Little'].forEach((finger,j)=>{
   // Bring the ring and little fingers in first; release the thumb first
   // on the way back. Avoid driving both fingertips through the same space.
   const closure=s>0&&j>1?T.MathUtils.smoothstep(raised,0,.872):raised
   const relax=raised>=1?0:(1.-closure)/(1.-raised)
   const bend=(.164+.041*j+.043*wave(1.34,j*.74))*(1.-raised-spread-.73*sit-.55*crouch)*relax
   const fan=(.023*(j-1.5))*(1.-raised-spread)*relax+closure*(s>0?[-.222,.183,.019,.062][j]:[-.125,-.033,.052,.162][j])
   // Let the two folded fingers come into the palm. Give each joint its
   // own excursion so the fingertips rest below the open finger bases.
   const flexion=s>0?[[.006,.039,.021],[-.014,.035,.029],[.743,1.55,.87],[.951,1.57,.86]][j]:
                     [[.025,.046,.029],[.037,.068,.037],[.052,.088,.045],[.09,.128,.07]][j]
   const point=s<0?cheek:0
   const turn=(s>0?cheek:0)+offer
   const ordinary=1-point-turn-paw
   const folded=[[.01,.03,.01],[.39,1.04,.67],[.54,1.25,.56],[.61,1.24,.53]][j]
   const reach=s>0&&j<2
   const shift=fan*ordinary+point*[-.08,.042,.05,.11][j]+turn*[-.19,.10,.12,.17][j]
   const warp=[.8,1.,.625].map((v,i)=>ordinary*(bend*v+closure*flexion[i])+point*folded[i]+paw*[.55,.89,.44][i]+(s>0?cheek:0)*(reach?.042:[.47,1.36,.77][i])+offer*(.122+j*.042))
   pose(finger+'Proximal'+k,0,shift*s,-s*warp[0])
   pose(finger+'Intermediate'+k,0,0,-s*warp[1])
   pose(finger+'Distal'+k,0,0,-s*warp[2])
  })
  // Bring the thumb across the front of the folded fingers. Use the
  // actual metacarpal direction and express each rotation in its parent frame.
  const thumbBase=rad(.12,.041*s,-.166*s)
  const thumbMid=rad(0,.097*s,-.128*s)
  let lastQ=new T.Quaternion()
  for(const [i,key] of ['ThumbProximal','ThumbIntermediate','ThumbDistal'].entries()){
   const to=(s>0?[[.709,-.70,-.064],[.594,-.56,-.577],[.195,.047,-.98]]:
                  [[.712,-.221,.665],[.844,-.207,.506],[.92,-.196,.34]])[i]
   const axis=new T.Vector3(s*to[0],to[1],to[2]).normalize()
   const base=new T.Vector3(s*.838,-.144,.534).normalize()
   const aim=new T.Quaternion().setFromUnitVectors(base,axis)
   if(s>0)aim.premultiply(new T.Quaternion().setFromAxisAngle(axis,.784))
   const local=lastQ.clone().invert().multiply(aim)
   const rest=[thumbBase,thumbMid,rad(0,.011*s,-.061*s)][i]
   rotateQ(key+k,rest.slerp(local,s>0?raised*(.68+.32*raised)+.87*cheek+.56*paw:raised+.31*paw).slerp(new T.Quaternion(),spread))
   lastQ=aim
  }
  let flex=1.52*sit+.758*crouch+step*(s>0?.407:-.14)+(.031+.033*s)*calm
  let knee=1.58*sit+1.365*crouch+step*(s>0?.08:.385)+(.057+.04*s)*calm
  let open=.031+.008*s+.095*sit+.085*crouch+.042*step
  const lead=(s>0?cheek+.59*paw+.38*offer:0)
  flex+=lead*.215;knee+=lead*.341
  open+=lead*.026
  pose('UpperLeg'+k,-flex,-s*(.079+.023*s),s*open)
  pose('LowerLeg'+k,knee,0,-s*(.048*sit+.107*crouch))
  pose('Foot'+k,flex-knee+(s<0?.32:0)*step+(s>0?.0171*calm+.1304*lead+.016*lead*lead-.037*lead*(1-lead)+.015*paw+.0069*offer:0),0,-s*(open-.048*sit-.107*crouch))
  for(let mesh of hems)mesh.morphTargetInfluences[mesh.morphTargetDictionary['Fold'+k]]=Math.min(1,sit+.416*crouch+step*(s>0?.19:.042))
  for(let j=0;j<8;j++){
   let id=s>0?j:15-j,hem='Hem'+String(id).padStart(2,'0')+'_'
   let a=(j+.5)*Math.PI/8
   let swing=(.022*wave(1.1,.48*j+.3*s)+.012*wave(1.49,.4*j))*calm
   pose(hem+0,-.044*sit*Math.cos(a)+swing*.33,0,s*.036*crouch*Math.sin(a))
   pose(hem+1,.025*crouch*Math.cos(a)+swing,0,s*.012*wave(1.35,.18*j))
  }
 }
}
// A removable fitting stool belongs only to the seated Web pose.
const seat=new T.Group();scene.add(seat)
function ottoman(rows,color){
 const geom=new T.LatheGeometry(rows.map(([r,y])=>new T.Vector2(r/1000,y/1000)),72)
 let m=(mats.Cl_silk||Object.values(mats).find(m=>m.defines.WEAVE&&!m.defines.BASE_MAP)).clone()
 m.uniforms.tint.value=new T.Color(color).convertLinearToSRGB()
 m.side=T.DoubleSide
 seat.add(new T.Mesh(geom,m))
}
if(stances.sit)ottoman([[0,3],[122,2],[131,6],[133,17],[123,30],[117,203],[128,233],[137,264],[132,275],[0,275]],0x8696d6)
if(stances.sit)ottoman([[130,10],[133,13],[134,21],[133,24],[130,24]],0xffda90)
if(stances.sit)ottoman([[116,199],[124,205],[133,229],[138,245],[132,251]],0x4f599c)
if(stances.sit)ottoman([[134,233],[136,236],[136,239],[134,240]],0xfedda0)
if(stances.sit)ottoman([[123,237],[139,242],[147,258],[148,275],[145,288],[139,296],[126,300],[109,302],[64,303],[0,302]],0xb5c5fa)
if(stances.sit)ottoman([[147,266],[150,269],[150,272],[148,274]],0xe8edff)
seat.position.z=-.014

let groundOffset=0
function shadows(){
 avatar.position.y=0
 avatar.updateMatrixWorld(true)
 const seatMix=bodyWeights.sit||0
 seat.visible=seatMix>.006;seat.scale.y=T.MathUtils.smoothstep(seatMix,0,.81)
 let low=10,feet=[]
 for(const [mesh,ids,k] of soles){
  let p=new T.Vector3(),lo=10,mean=new T.Vector3()
  for(const i of ids){
   mesh.getVertexPosition(i,p);p.applyMatrix4(mesh.matrixWorld);lo=Math.min(lo,p.y);mean.add(p)
  }
  low=Math.min(low,lo);feet.push([mean.multiplyScalar(1/ids.length),lo,k])
 }
 if(!feet.length)return
 groundOffset=-low;avatar.position.y=-low;avatar.updateMatrixWorld(true)
 camera.updateMatrixWorld()
 function shade(id,point,radius,opacity){
  const el=document.getElementById(id)
  point.y=0;const dist=point.distanceTo(camera.position)
  const size=stage.clientHeight*camera.projectionMatrix.elements[5]*radius/dist
  point.project(camera)
  el.style.cssText='left:'+((point.x+1)*50)+'%;top:'+((1-point.y)*50)+'%;width:'+size+'px;height:'+Math.max(3,size*(.096+.067*Math.max(0,camera.position.y)))+'px;opacity:'+opacity
 }
 shade('ambient',new T.Vector3(0,0,0),.351,.63)
 for(const [p,d,k] of feet)shade('sole'+k,p,.118,.92*Math.exp(-14*(d-low)))
}
function render(expr='rest',t=0,blink=0,move=0){
 // Slight stagger between the face, anchored pieces and the ends.
 const wave=(hz,phase=0)=>move*Math.sin(hz*t+phase)
 const nod=-.016*(bodyWeights.cheek||0)+.012*wave(1.48)-.009*wave(.87,.4)
 const turn=.045*wave(.76)+.014*wave(1.32,.1)
 const tilt=.13*(bodyWeights.cheek||0)-.075*(bodyWeights.paw||0)-.033*wave(.81,.62)-.022*wave(.46,.88)
 bodyPose(wave,t,move)
 browEase.value.set(.26*wave(1.4,.21)+.18*wave(2.77,1.01)-.53*blink,.27*wave(1.0,-.4)+.115*wave(2.38,.49))
 pose('Head',nod,turn,tilt)
 pose('Chest',.007*wave(1.49),0,.004*wave(.84))
 const yaw=controls.getAzimuthalAngle()-turn,elev=Math.PI/2-controls.getPolarAngle()+nod
 const facing=track.checked?T.MathUtils.smoothstep(Math.cos(yaw),.13,.88):0
 const eyeX=.118*Math.tanh(yaw*3.1)*facing+.013*wave(1.48,-.18)+.007*wave(3.86)
 const eyeY=-.092*Math.tanh(elev*2.85)*facing-.011*wave(1.06)-.004*wave(2.38)
 for(let eye of ['LeftEye','RightEye'])pose(eye,eyeY,eyeX)
 for(const s of [1,-1]){
  let k=s>0?'L':'R'
  for(let j=0;j<4;j++){
   let a=-.25*j+.12*s
   pose('ArtBack'+k+j,.007*wave(1.41,a+.3),-.007*wave(.89,a),-tilt*.235+.0095*wave(1.26,a-1))
   pose('ArtFront'+k+j,.008*wave(1.41,a+1),-.006*wave(1.14,a),-tilt*.21+.013*wave(1.25,a-1.3)+.006*s*wave(1.65,a))
  }
  pose('Hair_front_'+k,.009*wave(1.33),.008*wave(1.26),-.014*wave(.89,-.8))
  const prick=Math.pow(Math.max(0,wave(1.56,s*.68)),11)
  pose('Pinna'+k+'0',.019*wave(.96,s),.095*prick,-s*(.125*prick+.018*wave(1.73,s)))
  pose('ArtBow'+k+'0',.032*wave(1.54,s*.3),.026*wave(1.35,s),-.039*wave(1.04,-.6))
  pose('ArtBow'+k+'1',.045*wave(1.57,s*.3-.35),.017*wave(1.25,s),-.03*wave(1.14,-1.1))
 }
 pose('Hair_front',.008*wave(1.13),0,.016*wave(1.14,-1.1))
 for(let j=0;j<8;j++)pose('Comet'+j,.013*wave(1.4,-.32*j),(.008+j*.0032)*wave(1.71,-.44*j),(.009+j*.004)*wave(1.66,.38-.54*j))
 pose('ArtLoop0',.038*wave(1.56,.38),.039*wave(1.55),.056*wave(1.14))
 pose('ArtLoop1',.02*wave(1.56),.05*wave(1.57,-.48),.043*wave(1.14,-.67))
 for(let o of faces){
  let idx=o.morphTargetDictionary,am=o.morphTargetInfluences
  am.fill(0)
  if(typeof expr=="string"){if(idx[expr]!=null)am[idx[expr]]=1-blink}
  else for(let key in expr)if(idx[key]!=null)am[idx[key]]=expr[key]*(1-blink)
  if(blink){
   const welcome=typeof expr=="string"?Number(expr==='welcome'):(expr.welcome||0)
   am[idx.welcomeBlink]+=blink*welcome
   am[idx.blink]+=blink*(1-welcome)
  }
 }
 shadows()
 contour.uniforms.aimDepth.value=camera.position.distanceTo(controls.target)
 contour.uniforms.focal.value=contour.uniforms.res.value.y*.5*camera.projectionMatrix.elements[5]
 renderer.setRenderTarget(targetColor);renderer.render(scene,camera)
 renderer.setRenderTarget(null);renderer.render(postScene,quadCam)
}
const cameraPresets={
 plate:[.694,1.57,.47,.005,-.046,.014],capStudy:[1.218,.485,.94,0,-.03,.038],backStudy:[1.00,.862,.849,0,-.078,.059],parting:[1.302,.392,1,0,-.03,.8],neck:[1.112,.36,.83,0,.023,.03],braid:[1.07,.686,.87,-.032,-.141,.12],idol:[1.153,.629,.91,0,.028,.035],sideLocks:[.944,.701,.99,.032,-.141,.1],skirt:[.719,.528,.98,0,.051,.04],portrait:[1.179,.532,.853,0,.04,.02],stage:[.713,1.52,.625,.005,-.04,.035],
 arml:[.903,.168,.88,.131,-.021,0],armr:[.903,.168,.88,-.131,-.021,0],sleevel:[.885,.306,.88,.139,-.026,0],
 liftl:[.937,.231,.92,.153,.01,0],liftr:[.937,.231,.92,-.153,.01,0],sitFit:[.649,.203,.88,.136,-.023,0],crouchFit:[.765,.228,.88,.141,.016,.012],
 stepFit:[.884,.183,.9,.131,-.028,0],stepR:[.884,.183,.9,-.131,-.028,0],
 badge:[.971,.164,.92,0,.028,.07],pinSide:[.945,.18,.91,.076,-.006,.01],
 flapFit:[.737,.17,.94,.217,.007,.07],charmFit:[.943,.20,.93,.194,.123,.016],
 wristFit:[.671,.166,.93,.23,.018,0],toggles:[.803,.194,.92,.01,.076,.076],
 hipJewel:[.671,.234,.9,.061,.104,.068],hipBraid:[.674,.238,.9,-.098,.11,.041],
 crouchJewel:[.571,.255,.9,.065,.142,.196],sideJewel:[.668,.188,.9,.066,.103,.03],
 armGold:[.905,.164,.89,.136,-.031,0],spreadFit:[.964,.216,.91,.154,-.033,0],
 bust:[1.225,.313,.92],face:[1.250,.410,.95],full:[.7,1.578,.574],torso:[1.027,.902,1.026],boots:[.163,.412,.938],nape:[.878,.577,.83],shoulder:[.946,.237,1.15],back:[.89,.858,.65],backFlex:[.754,.863,.66],victory:[1.066,.243,.618,.18,.14],hello:[1.084,.244,.667,-.204,.134],neckline:[.983,.164,1.46,0,.015,.11],collar:[.966,.261,1.,0,.015,.058],palm:[.62,.242,.72,.238,.021],sitPalm:[.51,.266,.786,.121,.218,.403],crook:[.944,.438,.78,.187,.095],jacket:[.789,.565,1.24],all:[.643,1.48,.93]}
function focus(p='full',yaw=0){
 let [y,h,width,x=0,z=-.016,tilt]=cameraPresets[p]
 if(p==='full'&&!document.body.classList.contains('test')){h+=.04;y-=.021}
 if(p==='boots'&&!document.body.classList.contains('test')){h+=.038;y-=.024}
 let d=h/2/Math.tan(camera.fov*Math.PI/360)*Math.max(1,width/camera.aspect)
 controls.target.set(x,y,z);camera.position.set(x+d*Math.sin(yaw),y+d*(tilt??(p==='full'?.074:p==='boots'?.108:p==='torso'?.035:0)),z+d*Math.cos(yaw));controls.update()
}
let cameraViewHeight=0
function size(){
 let w=stage.clientWidth,h=stage.clientHeight
 cameraViewHeight=h
 camera.aspect=w/h;camera.updateProjectionMatrix()
 renderer.setPixelRatio(Math.min(Math.sqrt(5600000/w/h),2.25,Math.max(1.68,devicePixelRatio)))
 renderer.setSize(w,h)
 let sz=renderer.getDrawingBufferSize(contour.uniforms.res.value);targetColor.setSize(sz.x,sz.y)
 contour.uniforms.displayScale.value=sz.y/Math.max(1,h)
}
size();focus();render()
// Render actual skinned objects independently for construction review.
const parts = ['lining','crown','ink'].map(g=>avatar.getObjectByName('Studio_Fringe_'+g))
const layerBox = document.getElementById('groom')
if(layerBox&&parts.every(Boolean)){
 layerBox.parentElement.hidden=false
 window.groomStage=(stage=3)=>{
  const showCount=Math.min(3,Math.max(0,stage|0))
  parts.forEach((p,i)=>p.visible=i<showCount)
  layerBox.value=String(showCount)
  changed=true
  return parts.map(p=>p.visible)
 }
 layerBox.onchange=()=>{
   window.groomStage(+layerBox.value)
   view('face',.15);document.getElementById('inspectHair').value='custom'
 }
}


const hairLens=document.getElementById('inspectHair')
if(hairLens&&avatar.getObjectByName('Studio_Mantle')&&cameraPresets.parting){
 const shotList={temple:['face',-1.72],band:['braid',2.94],part:['parting',-2.55],neck:['neck',.09],locks:['torso',Math.PI],arches:['sideLocks',-2.2],front:['face',0]}
 hairLens.parentElement.hidden=false
 hairLens.onchange=()=>{
  const shot=shotList[hairLens.value]
  if(!shot)return

  window.groomStage?.(3)
  view(...shot)
 }
 const clearLens=()=>{hairLens.value='custom'}
 controls.addEventListener('start',clearLens)
 for(const b of document.querySelectorAll('[data-cam],#spin,#reset'))b.addEventListener('click',clearLens)
}

window.shot=(p='face',expr='rest',yaw=0,t=0,am=0,mode='rest')=>{pickStance(mode,true);document.body.classList.toggle('ground',p==='full'||p==='boots'||p==='plate'||p==='stage');focus(p,yaw);render(expr,t,0,am)}
window.diagnostic=()=>({arms:Object.keys(bones).filter(n=>n.includes("Arm")||n.includes("Hand")),shapes:Object.keys(faces[0].morphTargetDictionary).length,joints:Object.keys(bones).length,triangles:triCount,materials:Object.keys(mats)})
$('#loading').remove();window.ready=true

const presets={
 welcome:'浅笑',rest:'自然',joy_1:'开心',smile_1:'眯眼笑',shy:'害羞',angry_1:'鼓脸',surprise:'惊讶',cry_1:'委屈',eye_blink_1_R:'眨右眼',doya_1:'得意',
 joy_2:'开心 Ⅱ',joy_3:'开心 Ⅲ',smile_2:'微笑',angry_2:'生气',angry_3:'生气 Ⅱ',cry_2:'哭泣',doya_2:'得意 Ⅱ',doya_3:'得意 Ⅲ',guruguru_1:'晕眩',guruguru_2:'晕眩 Ⅱ',heart:'爱心眼',jitome:'半眯眼',marushiro_1:'呆住',marushiro_2:'呆住 Ⅱ',shiitake_1:'星星眼',shiitake_2:'星星眼 Ⅱ',sweat:'冒汗','＞＜':'用力闭眼','be-_1':'吐舌','be-_2':'吐舌 Ⅱ',blink:'闭眼',eye_blink_1_L:'眨左眼',
 vrc_v_aa:'口型 · A',vrc_v_e:'口型 · E',vrc_v_ih:'口型 · I',vrc_v_oh:'口型 · O',vrc_v_ou:'口型 · U'
}
const keys=Object.keys(presets),picker=$('#picker'),quick=$('#quick'),alive=$('#alive'),show=$('#show')
let target='rest',cameraName='full',weights={},origin={},started=-500,auto=false,due=0
let changed=true,last=0,born=performance.now(),nextBlink=born+3100,nowBlink=-1e5,activity=1
const test=document.body.classList.contains('test')
function toggleAuto(b){
 auto=b;show.textContent=b?'Ⅱ　停止演示':'▷　自动演示';show.setAttribute('aria-pressed',b)
}
function choose(k,fromAuto=false){
 if(!fromAuto)toggleAuto(false)
 picker.value=k;origin={...weights};target=k;started=performance.now();changed=true
 for(let btn of quick.children)btn.setAttribute('aria-pressed',btn.dataset.key===k)
}
for(let [n,k] of keys.entries()){
 if(k!='rest'&&faces[0].morphTargetDictionary[k]==null)console.warn('unavailable',k)
 picker.add(new Option(presets[k],k))
 if(n<9){let btn=document.createElement('button');btn.dataset.key=k;btn.textContent=presets[k];btn.onclick=()=>choose(k);quick.appendChild(btn)}
}
picker.onchange=()=>choose(picker.value)
const cycle=['joy_1','smile_1','shy','angry_1','surprise','doya_1','cry_1','rest','eye_blink_1_R','joy_2','smile_2','rest']
let ci=0
track.onchange=()=>{changed=true}
show.onclick=()=>{toggleAuto(!auto);due=0;ci=0}
$('#open').onclick=()=>{
 let on=$('#panel').classList.toggle('on');$('#open').textContent=on?'收起':'姿态';$('#open').setAttribute('aria-expanded',on)
 if(stage.clientHeight!==cameraViewHeight){size();view(cameraName)}
}
$('#dark').onchange=e=>document.body.classList.toggle('night',e.target.checked)
function view(p,yaw=controls.getAzimuthalAngle()){
 cameraName=p
 for(let btn of document.querySelectorAll('[data-cam]'))btn.setAttribute('aria-pressed',btn.dataset.cam===p)
 document.body.classList.toggle('ground',p==='full')
 if(stage.clientHeight!==cameraViewHeight)size()
 focus(p,yaw);changed=true
}
for(let btn of document.querySelectorAll('[data-cam]'))btn.onclick=()=>view(btn.dataset.cam)
$('#reset').onclick=()=>view(cameraName,0)
controls.addEventListener('change',()=>changed=true)
window.addEventListener('resize',()=>{size();view(cameraName)})
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('#panel').classList.contains('on'))$('#open').click()})
alive.onchange=()=>{changed=true;nowBlink=-1e5;nextBlink=performance.now()+2600}
const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>clamp(x)**2*(3-2*clamp(x))
let intro=true,spinAt=performance.now()
const spin=$('#spin')
function rotateView(on){
  controls.autoRotate=on
  spin.setAttribute('aria-pressed',on)
  spin.setAttribute('aria-label',on?'暂停旋转':'环绕旋转')
  spin.title=spin.getAttribute('aria-label')
  spinAt=performance.now()
  changed=true
}
controls.autoRotateSpeed=2.45
spin.onclick=()=>rotateView(!controls.autoRotate)
controls.addEventListener('start',()=>rotateView(false))
for(const el of [...document.querySelectorAll('[data-cam],#reset'),hairLens,layerBox])el.addEventListener(el.tagName==='SELECT'?'change':'click',()=>rotateView(false))
function frame(now){
 requestAnimationFrame(frame)
 if(document.hidden)return
 if(auto&&now>=due){choose(cycle[ci++%cycle.length],true);due=now+2380}
 if(intro&&now-born>2460){intro=false;if(target==='eye_blink_1_L'&&!auto&&alive.checked)choose('rest')}
 controls.update(Math.max(0,Math.min(.067,(now-spinAt)/1000)));spinAt=now
 if(now-last<26&&!changed)return
 const age=now-started,r=ease(age/280)
 if(!changed&&!alive.checked&&age>370&&now-poseAt>872&&activity<.001)return
 let next={}
 for(let k of Object.keys(origin))if(origin[k]*(1-r)>.0001)next[k]=origin[k]*(1-r)
 if(target!='rest')next[target]=(next[target]||0)+r
 weights=next
 let blink=0
 if(alive.checked&&age>550&&(target==='rest'||target==='welcome')){
  if(now>nextBlink){nowBlink=now;nextBlink=now+2800+3200*Math.random()}
  let dt=now-nowBlink;blink=ease(dt/77)*(1-ease((dt-101)/129))
 }
 activity=alive.checked?Math.min(1,activity+.11):Math.max(0,activity-.11)
 changePose(now-poseAt)
 render(weights,(now-born)*.001,blink,activity)
 last=now;changed=false
}
if(!test){
 pickStance('cheek',true)
 choose('eye_blink_1_L')
 weights={eye_blink_1_L:1}
 started=-500;view('full',.068)
 requestAnimationFrame(frame)
 const clear=()=>{intro=false}
 window.addEventListener('pointerdown',clear,{once:true})
 window.addEventListener('keydown',clear,{once:true})
}
