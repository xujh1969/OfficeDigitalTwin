import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

// A soft sky dome baked once so the cars' clear-coated paint and glass have something to reflect.
function environment(renderer:T.WebGLRenderer){
 const pmrem=new T.PMREMGenerator(renderer),probe=new T.Scene()
 const material=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{sun:{value:new T.Vector3(.32,.58,-.75).normalize()}},
  vertexShader:'varying vec3 dir;void main(){dir=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 dir;uniform vec3 sun;void main(){
   float h=dir.y;
   vec3 sky=mix(vec3(1.,.95,.87),vec3(.40,.60,.86),smoothstep(.01,.72,h));
   vec3 col=mix(vec3(.23,.24,.25),sky,smoothstep(-.07,.07,h));
   col+=vec3(1.,.93,.82)*pow(max(dot(dir,sun),0.),140.)*5.;
   gl_FragColor=vec4(col,1.);}`})
 const dome0=new T.Mesh(new T.SphereGeometry(12,32,16),material);probe.add(dome0)
 const tex=pmrem.fromScene(probe,.02,.1,40).texture
 dome0.geometry.dispose();material.dispose();pmrem.dispose()
 return tex
}

// A separate camera keeps distant scenery inside the aperture in the cutaway view.
export function outside(scene:T.Scene,renderer:T.WebGLRenderer,cam:T.PerspectiveCamera,windowNode:T.Object3D){
 const city=new T.Scene(),eye=new T.PerspectiveCamera(),sky=new T.Color(),haze=new T.FogExp2(0xcedfe4,.008)
 city.fog=haze;city.environment=environment(renderer)
 // The office is on the fifth floor: four 3.6 m storeys plus a 0.45 m plinth put the pavement 14.85 m below the
 // room floor. Everything on the street sits in one group that drops to that level and steps back from the window.
 const GROUND=-((5-1)*3.6+.45),SETBACK=10,world=new T.Group()
 city.add(world)
 const light=new T.HemisphereLight(0xfff9f0,0x9bafbc,2),sun=new T.DirectionalLight(0xfff5e3,2)
 city.add(light,sun)
 let seed=470
 const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 const cube=new T.BoxGeometry(),boxes=new Map<number,T.MeshLambertMaterial>()
 function box(x:number,y:number,z:number,w:number,h:number,d:number,color:number){
  if(!boxes.has(color))boxes.set(color,new T.MeshLambertMaterial({color}))
  const m=new T.Mesh(cube,boxes.get(color));m.position.set(x,y,z);m.scale.set(w,h,d);world.add(m);return m
 }
 function texture(w:number,h:number){
  const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h
  const ctx=canvas.getContext('2d')!,map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace
  map.wrapS=map.wrapT=T.RepeatWrapping;map.anisotropy=4
  return {ctx,map}
 }
 const street=texture(1024,512)
 const g=street.ctx
 g.fillStyle='#62666a';g.fillRect(0,0,1024,512)
 for(let i=0;i<19000;i++){
  g.fillStyle=random()>.5?'#ffffff10':'#00000016';g.fillRect(random()*1024,random()*512,3,2)
 }
 for(let y of [19,129,255,261,390,491]){
  g.fillStyle=Math.abs(y-256)<10?'#e9be65':'#fffef3'
  for(let x=0;x<1024;x+=256)g.fillRect(x,y,y===129||y===390?115:256,4)
 }
 street.map.repeat.set(16,1)
 box(0,-11.12,21,320,.2,14,0xffffff).material=new T.MeshLambertMaterial({map:street.map})
 box(0,-11.38,45,350,.5,160,0x96988a)
 box(0,-11.05,40,90,.22,17,0x62a695)
 for(const z of [12,30])box(0,-11.04,z,220,.31,3.7,0xc4b9a8)
 // Cars are ready-made CC0 models (mint.gg), loaded on demand and driven along the two kerbs below.
 let carSeed=9137
 const carRandom=()=>((carSeed=Math.imul(1664525,carSeed)+1013904223>>>0)/4294967296)
 const ROAD=-11.02
 const CATALOG:Record<string,[string,number]>={
  'sedan-white':['sedan-white.glb',4.62],'sedan-silver':['sedan-silver.glb',4.58],'sedan-red':['sedan-red.glb',4.58],
  'sedan-burgundy':['sedan-burgundy.glb',4.66],'sedan-green':['sedan-green.glb',4.62],'suv-white':['suv-white.glb',4.72],
  'suv-gray':['suv-gray.glb',4.62],'suv-blue':['suv-blue.glb',4.70],'suv-black':['suv-black.glb',4.80],'hatch-teal':['hatch-teal.glb',4.12]
 }
 const MIX=['sedan-white','sedan-white','sedan-silver','sedan-silver','sedan-silver','suv-white','suv-white','suv-gray','suv-gray','suv-black','sedan-red','sedan-burgundy','sedan-green','suv-blue','hatch-teal','hatch-teal']
 const fleet=new Map<string,T.Object3D>(),moving:{car:T.Object3D,x:number,dir:number,speed:number}[]=[]
 let loading=false
 const contact=(()=>{
  const canvas=document.createElement('canvas');canvas.width=128;canvas.height=256
  const c=canvas.getContext('2d')!;c.translate(64,128);c.scale(.56,1)
  const grad=c.createRadialGradient(0,0,24,0,0,124)
  grad.addColorStop(0,'rgba(0,0,0,.62)');grad.addColorStop(.6,'rgba(0,0,0,.5)');grad.addColorStop(1,'rgba(0,0,0,0)')
  c.fillStyle=grad;c.beginPath();c.arc(0,0,124,0,6.2832);c.fill()
  const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;return map
 })()
 // Two-way road, keep right: the lane nearest the window runs toward -X (left to right on screen from
 // inside the room) and the far lane back toward +X; kerbside cars nose the same way as the lane beside
 // them. The model's nose is its local +Z, so this yaw aims the nose along dir·X.
 const heading=(dir:number)=>dir>0?Math.PI/2:-Math.PI/2
 function place(key:string,x:number,z:number,dir:number,yaw=0){
  const car=fleet.get(key)!.clone(true)
  car.position.set(x,ROAD,z);car.rotation.y=heading(dir)+yaw;world.add(car);return car
 }
 function spawn(){
  for(const [z,dir] of [[16,-1],[26,1]] as const){
   let x=-68+carRandom()*3
   while(x<80){
    if(carRandom()<.16){x+=4+carRandom()*5;continue}
    const key=MIX[Math.floor(carRandom()*MIX.length)],len=CATALOG[key][1]
    place(key,x+len/2,z+.08*(carRandom()-.5)*2,dir,(carRandom()-.5)*.03)
    x+=len+.85+carRandom()*1.6
   }
  }
  for(const [z,dir] of [[19.15,-1],[23.3,1]] as const){
   // Both cars in a lane share one speed, so their spacing never closes up and they never overlap on wrap.
   const speed=7.4+carRandom()*3.6,offset=carRandom()*92
   for(let i=0;i<2;i++){
    const key=MIX[Math.floor(carRandom()*MIX.length)]
    const x=-92+offset+i*92
    moving.push({car:place(key,x,z,dir),x,dir,speed})
   }
  }
 }
 function loadFleet(){
  loading=true
  const loader=new GLTFLoader()
  Promise.all(Object.entries(CATALOG).map(async([key,[file,len]])=>{
   const gltf=await loader.loadAsync('/cars/'+file),src=gltf.scene
   src.updateMatrixWorld(true)
   const box=new T.Box3().setFromObject(src),size=box.getSize(new T.Vector3()),c=box.getCenter(new T.Vector3()),s=len/size.z
   const template=new T.Group(),inner=new T.Group()
   inner.scale.setScalar(s);inner.position.set(-c.x*s,-box.min.y*s,-c.z*s);inner.add(src);template.add(inner)
   src.traverse((o:any)=>{if(o.isMesh){o.material.envMapIntensity=.9;o.material.needsUpdate=true}})
   const shadow=new T.Mesh(new T.PlaneGeometry(size.x*s+.62,len*1.05),new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false,opacity:.85,toneMapped:false}))
   shadow.rotation.x=-Math.PI/2;shadow.position.y=.02;shadow.renderOrder=1;template.add(shadow)
   return [key,template] as const
  })).then(list=>{for(const [k,v] of list)fleet.set(k,v);spawn();dirty=true}).catch(e=>console.error('cars',e))
 }
 const facades:T.MeshLambertMaterial[]=[]
 for(let kind=0;kind<4;kind++){
  const {ctx:c,map}=texture(768,768)
  c.fillStyle=['#dfdacb','#bc8269','#98aeb9','#c5c6c4'][kind];c.fillRect(0,0,768,768)
  for(let j=0;j<8;j++)for(let i=0;i<8;i++){
   const x=i*96,y=j*96
   c.fillStyle='#22273350';c.fillRect(x,y,96,14)
   c.fillStyle='#f4efdd';c.fillRect(x+9,y+7,78,61)
   for(let k=0;k<3;k++){
    c.fillStyle=['#546573','#839bab','#334653','#abbaaf','#68747b'][Math.floor(random()*5)]
    c.fillRect(x+12+25*k,y+10,23,55)
    if(random()>.7){c.fillStyle='#c5d2cc';c.fillRect(x+12+25*k,y+10,22,random()*52)}
   }
   if(kind<2){
    c.fillStyle='#282d3377';c.fillRect(x,y+72,96,18);c.fillStyle='#ede8d5';c.fillRect(x,y+69,96,8)
    if(random()>.5){c.fillStyle='#c8c5b8';c.fillRect(x+56,y+57,27,16);c.fillStyle='#777a75';c.fillRect(x+59,y+59,13,12)}
   }
  }
  const night=texture(256,256)
  for(let j=0;j<8;j++)for(let i=0;i<8;i++)if(random()>.73){night.ctx.fillStyle='#ffcc85';night.ctx.fillRect(i*32+4,j*32+4,23,15)}
  const mat=new T.MeshLambertMaterial({map,emissive:0xffce99,emissiveMap:night.map})
  facades.push(mat)
 }
 for(let i=-6;i<7;i++){
  const z=58+random()*9,h=16+Math.floor(random()*4)*3
  box(23*i,h/2-11,z,22,h,12,0xd2cdbf).material=facades[Math.abs(i)%2]
  box(23*i,h-10.9,z,22.6,.4,12.6,0xe5e3d9)
  box(23*i+5,h-10,z,5,2,7,0xbdbbb5)
 }
 for(let i=-7;i<8;i++){
  const h=9+random()*24
  box(i*22+9,h*.5-11,96+random()*15,18,h,18,0xa8b9c2).material=facades[2+Math.abs(i)%2]
 }
 for(let i=0;i<3;i++)box(31,1+i*21,49,15,21,16,0xa5bcc7).material=facades[2]
 const hills=new T.PlaneGeometry(360,40,160,1),pos=hills.attributes.position
 for(let i=0;i<=160;i++)pos.setY(i,18+5*Math.sin(i*.24)+3*Math.cos(i*.39)+random()*2)
 const ridge=new T.Mesh(hills,new T.MeshLambertMaterial({color:0x56796d,side:T.DoubleSide}))
 ridge.position.set(0,-7,83);world.add(ridge)
 const leaves=texture(256,256),lc=leaves.ctx
 lc.translate(128,128)
 for(let i=0;i<1720;i++){
  const angle=random()*Math.PI*2,dist=116*Math.pow(random(),.64)
  const x=Math.cos(angle)*dist,y=Math.sin(angle)*dist
  const l=Math.floor(35+random()*48-y*.13)
  lc.fillStyle='hsl(74,22%,'+l+'%)'
  lc.beginPath();lc.ellipse(x,y,3+random()*5,1.7+random()*3,angle+random(),0,Math.PI*2);lc.fill()
 }
 const crowns=new T.InstancedMesh(new T.PlaneGeometry(2,2),new T.MeshLambertMaterial({map:leaves.map,alphaTest:.48,side:T.DoubleSide}),5600)
 const dummy=new T.Object3D();let index=0
 for(let i=-13;i<14;i++){
  const x=i*6+random()*3,z=i%2===0?31:12,y=-4.35+random()*3.55
  if(Math.abs(x-3)<6&&z<20)continue
  box(x,(y-11)/2,z,.29,y+11,.28,0x55483b)
  for(let j=0;j<200;j++){
   const angle=random()*6.28,r=3.85*Math.sqrt(random()),dy=random()*2.6-r*.34
   dummy.position.set(x+Math.cos(angle)*r,y+dy,z+Math.sin(angle)*r)
   dummy.scale.setScalar(.61+random()*.86);dummy.rotation.set(random()*.7,random()*1.7-.85,random()*.95-.48);dummy.updateMatrix()
   crowns.setMatrixAt(index,dummy.matrix)
   crowns.setColorAt(index++,new T.Color().setHSL(.21+random()*.065,.29+random()*.26,.19+dy*.037+.17*random()))
  }
 }
 crowns.count=index;world.add(crowns)
 for(let i=0;i<90;i++)box(-60+i*1.4,-9.64,32,.076,2.86,.076,0x4b6867)
 for(let i=0;i<3;i++)box(0,-10.5+i*.92,32,130,.06,.07,0x4c706b)
 const dome=new T.Mesh(new T.SphereGeometry(194,48,24),new T.ShaderMaterial({
  side:T.BackSide,uniforms:{zenith:{value:sky},horizon:{value:haze.color}},
  vertexShader:'varying float h;void main(){h=position.y/194.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying float h;uniform vec3 zenith,horizon;void main(){gl_FragColor=vec4(mix(horizon,zenith,smoothstep(-.04,.62,h)),1.);
  #include <colorspace_fragment>
  }`
 }))
 city.add(dome)
 world.position.set(0,GROUND+11.1,SETBACK)
 const target=new T.WebGLRenderTarget(1280,720,{type:T.HalfFloatType})
 const portal=new T.Mesh(new T.PlaneGeometry(3.54,2.23),new T.ShaderMaterial({
  side:T.DoubleSide,uniforms:{world:{value:target.texture}},
  vertexShader:'varying vec4 projected;void main(){projected=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=projected;}',
  fragmentShader:`varying vec4 projected;uniform sampler2D world;void main(){
   gl_FragColor=vec4(texture2D(world,projected.xy/projected.w*.5+.5).rgb,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
 }))
 portal.position.set(2.87,2.005,6.021);scene.add(portal)
 const last=new T.Matrix4();let dirty=true,lastTime=0
 return {
  update(day:number,warm:number,angle:number){
   sky.set(0x0b1837).lerp(new T.Color(0x87bde4),day).lerp(new T.Color(0x735b90),warm*.7)
   haze.color.set(0x172b4c).lerp(new T.Color(0xe2ecf0),day).lerp(new T.Color(0xffaf7a),warm*.85)
   light.intensity=.14+day*1.69;sun.intensity=day*2.96;sun.position.set(angle,1,-.7)
   sun.color.set(0xfff7ed).lerp(new T.Color(0xffae62),warm)
   city.environmentIntensity=.18+day*.92+warm*.16
   facades.forEach(m=>m.emissiveIntensity=(1-day)**3*1.3)
   dirty=true
  },
  draw(){
   portal.visible=windowNode.visible&&cam.position.z<5.99
   if(!portal.visible)return
   if(!fleet.size&&!loading)loadFleet()
   cam.updateMatrixWorld()
   if(moving.length){
    const now=performance.now(),dt=Math.min(.05,(now-lastTime)/1000);lastTime=now
    for(const m of moving){
     m.x+=m.dir*m.speed*dt
     if(m.x>92)m.x=-92;else if(m.x<-92)m.x=92
     m.car.position.x=m.x
    }
   }
   if(!dirty&&!moving.length&&last.equals(cam.matrixWorld)&&cam.aspect===eye.aspect&&cam.fov===eye.fov)return
   last.copy(cam.matrixWorld);dirty=false
   eye.copy(cam);eye.far=240;eye.updateProjectionMatrix()
   const save=renderer.getRenderTarget()
   renderer.setRenderTarget(target);renderer.render(city,eye);renderer.setRenderTarget(save)
  }
 }
}
