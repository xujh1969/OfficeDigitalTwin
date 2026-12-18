import * as T from 'three'
import {outside} from './outside'
import {reflections} from './surfaces'

export function daylight(scene:T.Scene,renderer:T.WebGLRenderer,cam:T.PerspectiveCamera,roots:Map<string,T.Object3D>,bounds:Map<string,T.Box3>){
 const view=outside(scene,renderer,cam,roots.get('window')!)
 const sun=scene.children.find(o=>o instanceof T.DirectionalLight) as T.DirectionalLight
 const fill=scene.children.find(o=>o instanceof T.HemisphereLight) as T.HemisphereLight
 scene.environment=reflections(renderer)
 const time=document.querySelector<HTMLInputElement>('#time')!,lights=document.querySelector<HTMLButtonElement>('#lights')!
 const display=document.querySelector<HTMLOutputElement>('#clock')!
 const bars:T.PointLight[]=[],diffusers:T.MeshStandardMaterial[]=[]
 for(const id of ['light0','light1']){
  const mid=bounds.get(id)!.getCenter(new T.Vector3())
  const bulb=new T.PointLight(0xffefdb,0,7,2)
  bulb.position.set(mid.x,bounds.get(id)!.min.y-.07,mid.z)
  bulb.castShadow=true;bulb.shadow.mapSize.set(512,512);bulb.shadow.normalBias=.012;bulb.shadow.bias=-.001
  scene.add(bulb);bars.push(bulb)
  roots.get(id)!.traverse((o:any)=>{if(o.material?.name.includes('light'))diffusers.push(o.material)})
 }
 // Keep sun shadows in place when the viewer hides the ceiling or a wall.
 const shutter=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide})
 for(const id of ['west','east','roof','chamfer','chamfer2','col','col2','window']){
  roots.get(id)!.traverse((o:any)=>{
   if(!o.isMesh||o.material.name.includes('glass'))return
   const wall=new T.Mesh(o.geometry,shutter);wall.matrixAutoUpdate=false;wall.matrix.copy(o.matrixWorld);wall.castShadow=true
   wall.layers.set(1);sun.shadow.camera.layers.enable(1);scene.add(wall)
  })
 }
 const bounce=new T.PointLight(0xffe4c4,0,6,1.6)
 bounce.position.set(2.62,1.12,3.85);scene.add(bounce)
 const bleed=new T.PointLight(0xe3f3ff,0,8,1.7);bleed.position.set(3.18,2.35,6.38);scene.add(bleed)
 let on=false
 function update(){
  const t=Number(time.value),alt=Math.max(0,Math.sin((t-6)*Math.PI/13.5))
  const day=alt**.8,warm=Math.max(0,1-Math.abs(t-18.4)/1.9,1-Math.abs(t-6.6)/1.5)
  const angle=(t-13)*.135
  sun.position.set(2.87+angle*6,1.1+alt*2.32,10)
  sun.color.set(0xfff6e6).lerp(new T.Color(0xff9740),warm)
  sun.intensity=day*2.8
  fill.color.set(0xa5bfea).lerp(new T.Color(0xf1f7ff),day).lerp(new T.Color(0xffd9b0),warm*.4)
  fill.groundColor.set(0xab9890)
  fill.intensity=.27+day*.65+(on?.48:0)
  bounce.intensity=.06+day*.86+warm*.24+(on?.58:0)
  bleed.intensity=day*8.1
  bleed.color.set(0xdceeff).lerp(new T.Color(0xffab72),warm)
  scene.environmentIntensity=.05+day*.58+(on?.29:0)
  ;(scene.background as T.Color).set(0x253046).lerp(new T.Color(0xe8e7e1),day)
  for(const bar of bars)bar.intensity=on?8.8:0
  for(const mat of diffusers){mat.emissive.set(0xffecd3);mat.emissiveIntensity=on?4.5:0}
  view.update(day,warm,angle)
  renderer.shadowMap.needsUpdate=true
  display.textContent=String(Math.floor(t)).padStart(2,'0')+':'+String(Math.round((t%1)*60)).padStart(2,'0')
  lights.textContent=on?'关顶灯':'开顶灯'
  lights.setAttribute('aria-pressed',String(on))
 }
 lights.onclick=()=>{on=!on;update()}
 time.oninput=update
 update()
 return view.draw
}
