/// <reference types="vite/client" />
import React from 'react'
import {createRoot} from 'react-dom/client'
import {flushSync} from 'react-dom'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {pinyin} from 'pinyin-pro'
import items from '../data/objects.json'
import views from '../data/camera_views.json'
import resolved from '../data/resolved.json'
import './style.css'
import {contactPass} from './contact'
import {daylight} from './daylight'
import {finishes,reflections} from './surfaces'
flushSync(()=>createRoot(document.querySelector('#root')!).render(<>
<canvas id="room"/><header><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6"/></svg><input aria-label="搜索物品、区域或拼音" placeholder="搜索物品 / 区域" type="search"/><button id="home">全景</button><button id="back">返回</button><button id="more">工具</button></header>
<button id="clean" title="净景模式 (H)" aria-label="净景模式"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15"/></svg></button>
<button id="anglesMenu" aria-expanded="false">机位 ⌃</button>
<div className="lightbar"><button id="sky" title="调整日照时间" aria-expanded="false"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><circle cx="12" cy="12" r="4"/><path d="M12 1v4m0 14v4M1 12h4m14 0h4M4 4l3 3m10 10l3 3M4 20l3-3M17 7l3-3"/></svg><output id="clock">14:00</output></button><button id="lights">开顶灯</button></div>
<section id="sunPanel" hidden><div>日照时间<button id="play">▶ 一日光影</button></div><input aria-label="光照时间" type="range" id="time" min="5" max="22" step="0.25" defaultValue="18.5"/><div id="presets"/></section>
<section id="results" hidden/><section id="options" hidden/><aside hidden/><article hidden/><footer/><label hidden/>
<dialog><div id="bar"/><canvas id="single"/><div id="angles"/></dialog></>))
const $=(s:string)=>document.querySelector<any>(s), V=T.Vector3, vec=(...a:number[])=>new V(...a)
function button(el:any,t:string,fn:()=>void){let b=document.createElement('button');b.textContent=t;b.onclick=fn;el.append(b);return b}
// Every popup closes through one × pinned to the panel's top-right corner instead of an inline button.
function closeX(el:any,fn:()=>void){el.querySelector(':scope>button.x')?.remove();const b=document.createElement('button');b.className='x';b.textContent='×';b.title='关闭';b.setAttribute('aria-label','关闭');b.onclick=fn;el.append(b);return b}
const room=$('#room'),single=$('#single'),options=$('#options'),card=$('aside'),results=$('#results'),input=$('input[type=search]'),dialog=$('dialog'),game=$('article')
function setup(canvas:any){
 const renderer=new T.WebGLRenderer({canvas,antialias:true}),scene=new T.Scene(),cam=new T.PerspectiveCamera(49,1,.015,80),controls=new OrbitControls(cam,canvas)
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.6))
 scene.background=new T.Color(0xe8e7e1)
 const sun=new T.DirectionalLight(0xfff6e9,2.1);sun.position.set(3,7,4)
 scene.add(sun,new T.HemisphereLight(0xfffbf4,0xebdfd6,1.44))
 if(canvas===room){
  sun.position.set(4,8,7);sun.target.position.set(2.87,0,3);scene.add(sun.target)
  Object.assign(sun.shadow.camera,{left:-5,right:5,bottom:-5,top:5,near:.1,far:20})
  sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.004;sun.shadow.radius=3;sun.shadow.bias=-.00025;sun.castShadow=true
  renderer.shadowMap.enabled=true;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;renderer.shadowMap.type=T.PCFShadowMap
 }
 const resize=()=>{let {clientWidth:w,clientHeight:h}=canvas;if(!h)return;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
 new ResizeObserver(resize).observe(canvas);resize()
 return {renderer,scene,cam,controls,resize}
}
let drawOutside=()=>{}
const {scene,renderer,cam,controls:c}=setup(room),solo=setup(single)
solo.controls.enablePan=false
const shade=contactPass(renderer,scene,cam)
function renderRoom(){showWalls();drawOutside();shade()}
const root=new Map<string,T.Object3D>(),bounds=new Map<string,T.Box3>(),ray=new T.Raycaster()
const get=(id:string)=>items.find(i=>i.id===id)!,center=(id:string)=>bounds.get(id)!.getCenter(vec())
let selected='',hover='',walk=false,through=true,reduce=matchMedia('(prefers-reduced-motion)').matches,flight:any,prev:any[]=[],soloId='',radius=1,idx=0,targets:string[]=[],assist=false,fan=false
const lampLight=new T.PointLight(0xffecbf,.24,1.3);lampLight.visible=false;scene.add(lampLight)
const fridgeLight=new T.PointLight(0xfff2cc,0,2.4);fridgeLight.visible=false;scene.add(fridgeLight)
const keys=new Set<string>(),active=new Set<string>()
const outlines=[0x008c83,0xe27235].map(color=>{const o=new T.Box3Helper(new T.Box3(),color);scene.add(o);o.visible=false;return o})
function outline(id:string,i=0){const o=outlines[i];o.visible=!!id;if(id)o.box.copy(bounds.get(id)!).expandByScalar(.005)}
function showWalls(){
 const p=cam.position
 for(const [id,o] of root)o.visible=!(id==='roof'&&p.y>=3.5||['west','east','window','chamfer','chamfer2','col','col2','blind','door','lintel','hall'].includes(id)&&
 (id==='west'?p.x<0:id==='east'?p.x>5.74:['window','chamfer','chamfer2'].includes(id)?p.z>5.98:id==='col'?p.z>5.98||p.x<0:id==='col2'?p.z>5.98||p.x>5.74:p.z<0))
}
function save(){if(comparing)exitCompare();prev.push([cam.position.clone(),c.target.clone(),walk]);if(prev.length>25)prev.shift()}
function pose(p:T.Vector3,t:T.Vector3,w=false){flight=null;walk=w;c.enabled=!walk;c.target.copy(t);cam.position.copy(p);cam.lookAt(t);if(!w)c.update();showWalls()}
function home(){
 const target=vec(2.85,.84,3)
 const distance=Math.max(1,.996/cam.aspect)
 pose(target.clone().addScaledVector(vec(-5.15,7.36,-5.65),distance),target)
 clear()
}
function clear(){panels();if(comparing)exitCompare();selected='';card.hidden=true;outline('');options.hidden=results.hidden=true}
$('#home').onclick=()=>{save();home()}
$('#back').onclick=()=>{const a=prev.pop();if(a){pose(a[0],a[1],a[2]);clear()}}
function hits(origin:T.Vector3,dir:T.Vector3){
 ray.set(origin,dir.normalize())
 return ray.intersectObjects([...root.values()].filter(o=>o.visible&&ray.ray.intersectsBox(bounds.get(o.userData.itemId)!)),true).find(h=>!(through&&(h.object as any).material?.name?.includes('glass')))
}
function find(id:string){
 const b=bounds.get(id)!,t=center(id),s=b.getSize(vec()),dist=Math.max(.23,s.length()*1.49/Math.min(cam.aspect,1))
 for(const y of [.48,1.4,.04,6,-.35])for(let i=0;i<10;i++){
  const dir=vec((id.startsWith('guest')||id==='coffee'?-1:1)*Math.cos(i*.628),y,Math.sin(i*.628)).normalize()
  for(const l of [dist,dist*.65,dist*.38]){
   const p=t.clone().addScaledVector(dir,l)
   if(p.y<.025)continue
   cam.position.copy(p);showWalls()
   for(const a of [t,t.clone().addScaledVector(s,.27),t.clone().addScaledVector(s,-.26),b.min.clone().lerp(b.max,.88)]){
    const hit=hits(p,a.clone().sub(p))
    if(hit?.object.userData.itemId===id)return {p,t:a,ok:true}
   }
  }
 }
 return {p:t.clone().add(vec(dist,dist,0)),t,ok:false}
}
function locate(id:string){
 if(comparing)exitCompare()
 save();const old=cam.position.clone(),v=find(id);cam.position.copy(old);showWalls();walk=false;c.enabled=true
 if(reduce)pose(v.p,v.t)
 else flight={...v,start:performance.now(),p0:old,t0:c.target.clone()}
 info(id)
}
function info(id:string){
 panels();input.blur()
 selected=id;outline(id);results.hidden=options.hidden=card.hidden=true
 hover='';outline('',1);$('label').hidden=true;const a=get(id);card.innerHTML='<small>'+a.zone+'　/　'+id+'</small><h2>'+a.name+'</h2><p>'+a.description+'</p><small>'+a.sizeSource+' · '+a.dimensionsMm.join(' × ')+' mm</small><p>邻近　'+items.filter(i=>i.id!==id).sort((a,b)=>center(a.id).distanceTo(center(id))-center(b.id).distanceTo(center(id))).slice(0,2).map(i=>i.name).join('、')+'</p>'
 button(card,'360° 查看',()=>openSolo(id));button(card,'定位',()=>locate(id));closeX(card,clear)
 if(['fan','lamp','tower','desk','board','fridge','phone','light0','light1'].includes(id))button(card,({fan:'转动',lamp:'开关',tower:'灯效',desk:'抽屉（示意）',board:'聚焦',fridge:'开门 / 亮灯',phone:'点亮屏幕',light0:'切换顶灯',light1:'切换顶灯'} as any)[id],()=>action(id))
 card.hidden=false
}
function fit(a=.72,e=.35){
 solo.resize();const cam=solo.cam,f=T.MathUtils.degToRad(cam.fov/2),d=1.15*radius/Math.sin(Math.min(f,Math.atan(Math.tan(f)*cam.aspect)))
 cam.near=radius*.01;cam.far=d*12;cam.updateProjectionMatrix()
 solo.controls.minDistance=radius*1.05;solo.controls.maxDistance=d*5
 cam.position.set(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)).multiplyScalar(d);solo.controls.update()
}
function openSolo(id:string){
 flight=null;soloId=id;solo.scene.getObjectByName('copy')?.removeFromParent()
 const copy=root.get(id)!.clone();copy.visible=true;copy.children.filter(o=>o.name.startsWith('lead_')).forEach(o=>o.removeFromParent());copy.rotation.y=id==='bag'?Math.PI:['monitor.arm','horse','cabinet','door','desk','monitor.base','keys','tower'].includes(id)?Math.PI/2:0;copy.name='copy';copy.position.sub(new T.Box3().setFromObject(copy).getCenter(vec()))
 solo.scene.add(copy);radius=new T.Box3().setFromObject(copy).getBoundingSphere(new T.Sphere()).radius
 $('#bar').textContent=get(id).name;closeX(dialog,()=>dialog.close())
 if(!dialog.open){dialog.showModal();history.pushState({solo:true},'')}
 solo.controls.autoRotate=true;fit()
}
dialog.onclose=()=>{soloId='';solo.scene.getObjectByName('copy')?.removeFromParent();if(history.state?.solo)history.back()}
window.onpopstate=()=>{if(dialog.open)dialog.close()}
new ResizeObserver(()=>{if(dialog.open)fit()}).observe(dialog)
;['正面','侧面','背面','复位'].forEach((t,i)=>button($('#angles'),t,()=>fit(i===3?0:i*Math.PI/2,i===3?.23:0)))
button($('#angles'),'自动旋转 / 暂停',()=>solo.controls.autoRotate=!solo.controls.autoRotate)
const index=items.map(a=>[a,...[a.name,...a.aliases,a.category,a.zone,pinyin(a.name,{toneType:'none',separator:''}),pinyin(a.name,{pattern:'first',separator:''})].map(v=>v.toLowerCase())] as const)
function search(){
 panels()
 if(!root.size)return
 if(targets.length)assist=true
 const q=input.value.trim().toLowerCase();results.innerHTML='';options.hidden=true;results.hidden=false;idx=0
 const scores=index.map(([a,...words])=>({a,n:Math.min(...words.map((w,i)=>w===q?i?1:0:w.startsWith(q)?2:w.includes(q)?3:[...q].reduce((n,c)=>n<0?-1:w.indexOf(c,n)+1||-1,0)>0?4:10))})).filter(v=>v.n<10).sort((a,b)=>a.n-b.n)
 if(!scores.length){results.textContent='未找到。试试 椅子、茶具区、储物角 ';button(results,'清空',()=>{input.value='';search()})}
 for(const {a} of scores){
  const row=document.createElement('div');results.append(row)
  const ix=[...root.keys()].indexOf(a.id),thumb=document.createElement('span')
  thumb.style.cssText='width:52px;height:40px;background:url(/catalog.png) '+(-ix%10*52)+'px '+(-Math.floor(ix/10)*48.75)+'px / 520px auto no-repeat;border-radius:6px';row.append(thumb)
  const b=button(row,a.name+'　· '+a.zone,()=>locate(a.id));b.style.borderLeft='5px solid #'+(root.get(a.id)?.children[0] as any)?.material?.color?.getHexString()
  button(row,'360°',()=>{info(a.id);openSolo(a.id)})
 }
 results.querySelector('div')?.classList.add('focus')
}
input.oninput=input.onfocus=search
input.onkeydown=(e:any)=>{
 const rows=results.querySelectorAll('div');if(!rows.length)return
 if(e.key==='Enter')rows[idx].querySelector('button').click()
 if(e.key.startsWith('Arrow')){e.preventDefault();rows[idx].className='';idx=(idx+(e.key==='ArrowDown'?1:-1)+rows.length)%rows.length;rows[idx].className='focus';rows[idx].scrollIntoView({block:'nearest'})}
}
let down:any
function pick(e:any,x=0,y=0){
 const r=room.getBoundingClientRect();ray.setFromCamera(new T.Vector2(2*(e.clientX+x-r.left)/r.width-1,1-2*(e.clientY+y-r.top)/r.height),cam)
 return hits(cam.position,ray.ray.direction.clone())
}
room.onpointerdown=(e:any)=>{panels();if(comparing)exitCompare();down=[e.clientX,e.clientY];flight=null;results.hidden=options.hidden=true}
room.onwheel=()=>{if(comparing)exitCompare();flight=null}
room.onpointermove=(e:any)=>{
 if(clean&&!walk)return
 if(walk&&down){const q=new T.Euler().setFromQuaternion(cam.quaternion,'YXZ');q.y-=e.movementX*.004;q.x=T.MathUtils.clamp(q.x-e.movementY*.004,-1.48,1.48);cam.quaternion.setFromEuler(q);c.target.copy(cam.position).add(cam.getWorldDirection(vec()));return}
 const id=e.buttons?'':pick(e)?.object.userData.itemId||''
 if(id!==hover){hover=id;outline(id,1);$('label').hidden=!id;$('label').textContent=(get(id)?.name||'')+(['fridge','desk','fan','lamp','phone','tower','light0','light1'].includes(id)?' · 双击操作':'')}
 $('label').style.cssText='left:'+Math.min(innerWidth-180,e.clientX+10)+'px;top:'+(e.clientY+12)+'px'
}
room.onpointerup=(e:any)=>{
 if(!down)return
 const moved=Math.hypot(e.clientX-down[0],e.clientY-down[1]);down=null;if(moved>5||clean)return
 const hit=pick(e),id=hit?.object.userData.itemId
 if(!id)return clear()
 const choose=(id:string)=>{info(id);if(id===targets[0]){targets.shift();hint()}}
 choose(id)
 if(id==='phone')action('phone')
 const ids=new Set<string>()
 for(const [x,y] of [[7,0],[-7,0],[0,7],[0,-7]]){const h=pick(e,x,y);if(h&&h.distance<=hit!.distance+.04&&h.object.userData.itemId!==id)ids.add(h.object.userData.itemId)}
 ids.forEach(i=>button(card,'附近 · '+get(i).name,()=>choose(i)))
}
const motions=new Map<T.Object3D,{axis:'angle'|'slide',to:number}>()
function movePart(o:T.Object3D,axis:'angle'|'slide',to:number){
 motions.set(o,{axis,to})
}
room.ondblclick=(e:MouseEvent)=>{
 if(clean||walk||comparing||targets.length)return
 const id=pick(e)?.object.userData.itemId
 if(!id)return
 if(['fridge','desk','fan','lamp','phone','tower','light0','light1'].includes(id))action(id)
 else locate(id)
}
function action(id:string){
 renderer.shadowMap.needsUpdate=true
 if(id==='light0'||id==='light1')return $('#lights').click()
 if(id==='board')return locate(id)
 active.has(id)?active.delete(id):active.add(id)
 const on=active.has(id)
 if(id==='lamp'){lampLight.visible=on}
 if(id==='fan'){fan=on;if(!on)root.get(id)!.traverse(o=>{if(o.name.startsWith('rotor'))o.rotation.z=0})}
 if(id==='fridge'){fridgeLight.visible=on;fridgeLight.intensity=on?1.6:0}
 root.get(id)!.traverse((o:any)=>{
  if(o.name.startsWith('slide2'))movePart(o,'slide',on?.24:0)
  // 1.3 rad (75°) keeps the leaf clear of the fan head; at 100° the door edge touches it.
  if(o.name.startsWith('door'))movePart(o,'angle',on?1.3:0)
  if(o.material&&['lamp','tower'].includes(id)&&/light|violet/.test(o.material.name))o.material.emissive.set(on?o.material.color:0)
  if(o.material&&id==='fridge'&&/fridgelight/.test(o.material.name)){o.material.emissive.set(on?0xfff2cc:0);o.material.emissiveIntensity=on?2.2:0}
  if(o.material&&id==='phone'&&/phoneScreen/.test(o.material.name))o.material.emissiveIntensity=on?1:0
 })
}
const clues:any={horse:'前蹄腾空的桌上动物',bike:'沿隔断停放的双轮交通工具',water:'用细管供水的蓝色大容器','monitor.arm':'悬在桌上、面向访客的显示设备',fan:'圆网罩里的送风装置',board:'有脚轮的书写面',fridge:'上下两门的冷藏设备'}
function hint(){
 game.hidden=false;game.textContent=targets.length?(6-targets.length)+'/5　'+clues[targets[0]]:'已找到 5 件'+(assist?' · 使用了搜索辅助':'')
 if(targets.length){const a=get(targets[0]);button(game,'提示',()=>{game.firstChild!.textContent=a.zone;button(game,'轮廓',()=>outline(a.id))})}
 button(game,'退出',()=>{targets=[];game.hidden=true;outline(selected)})
}
const sky=$('#sky'),sunPanel=$('#sunPanel'),anglesMenu=$('#anglesMenu'),time=$('#time'),play=$('#play')
let clean=false,cycle=0
function panels(panel=''){
 sunPanel.hidden=panel!=='sky'
 sky.setAttribute('aria-expanded',String(!sunPanel.hidden))
 anglesMenu.setAttribute('aria-expanded',String(panel==='views'))
 if(panel){results.hidden=options.hidden=card.hidden=true;outline('');hover='';outline('',1);$('label').hidden=true}
}
sky.onclick=()=>panels(sunPanel.hidden?'sky':'')
anglesMenu.onclick=()=>panels(anglesMenu.getAttribute('aria-expanded')==='true'?'':'views')
function pause(){
 clearInterval(cycle);cycle=0;play.textContent='▶ 一日光影'
}
function setTime(t:number){time.value=String(t);time.dispatchEvent(new Event('input'))}
time.addEventListener('input',(e:Event)=>{if(e.isTrusted)pause()})
for(const [title,t] of Object.entries({晨光:7,正午:12,黄昏:18.5,夜晚:21}))button($('#presets'),title,()=>{pause();setTime(t)})
play.onclick=()=>{
 if(cycle)return pause()
 setTime(5);play.textContent='Ⅱ 暂停'
 cycle=window.setInterval(()=>{if(+time.value>=22)return pause();setTime(+time.value+.25)},300)
}
$('#clean').onclick=()=>{
 clean=!clean;clear();hover='';outline('',1);$('label').hidden=true
 document.body.classList.toggle('clean',clean)
 const title=clean?'退出净景 (H)':'净景模式 (H)'
 $('#clean').title=title;$('#clean').setAttribute('aria-label',title)
}
$('#more').onclick=()=>{panels();options.hidden=!options.hidden;results.hidden=true}
button(options,'俯视',()=>{save();pose(vec(2.87,9/Math.min(1,cam.aspect),3.001),vec(2.87,0,3));clear()})
button(options,'漫游 WASD',()=>{save();pose(vec(1.1,1.61,1.2),vec(3,1,3.3),true);clear()})
button(options,'玻璃穿透 ✓',function(this:any){through=!through;this.textContent='玻璃穿透 '+(through?'✓':'×')})
button(options,'减少动态',function(this:any){reduce=!reduce;this.textContent='减少动态 '+(reduce?'✓':'×')})
button(options,'动作复位',()=>{for(const id of [...active])action(id)})
button(options,'寻物',()=>{targets=Object.keys(clues).sort(()=>Math.random()-.5).slice(0,5);assist=false;options.hidden=true;hint()})
button(options,'测量',()=>{clear();card.hidden=false;const m=resolved.original;card.innerHTML='<h2>尺度记录 · mm</h2>实测　'+m.roomSides.join(' × ')+'<p>桌面 '+[m.deskLength,m.deskDepth,m.deskHeight].join(' × ')+'，侧桌总深 '+m.returnLength+'，外伸 '+m.returnExtension+'，窗台 '+m.sillHeight+'</p>暂按门洞 '+m.doorWidth+' × '+m.doorHeight+'，两桌同高<p>估算　顶板 '+m.slabHeight+'，侧桌宽 '+resolved.returnWidth+'</p>';closeX(card,clear)})
Object.entries(views).forEach(([t,[p,a]])=>button($('footer'),t,()=>{save();pose(vec(...p),vec(...a));clear()}))
window.onkeydown=e=>{if(dialog.open)return;if(e.key==='Escape'){if(clean)$('#clean').click();else{clear();input.blur()}return}if(e.target===input)return;if(e.key.toLowerCase()==='h'&&!e.repeat&&!e.ctrlKey&&!e.metaKey)$('#clean').click();else if(e.key==='/'&&!clean){e.preventDefault();input.focus()}else keys.add(e.key.toLowerCase())}
window.onkeyup=e=>keys.delete(e.key.toLowerCase());window.onblur=()=>keys.clear()
let comparing=false, panel=document.createElement('div'), photo=new Image()
function exitCompare(){
 comparing=false;panel.remove();photo.remove();room.style.cssText='';cam.fov=49;cam.updateProjectionMatrix();c.enabled=true
}
function compare([id,p,t,f,pts]:any){
 if(!comparing)save()
 comparing=true;options.hidden=card.hidden=true;outline('');outline('',1)
 pose(vec(...p),vec(...t));c.enabled=false;cam.fov=f;cam.updateProjectionMatrix()
 room.style.cssText=photo.style.cssText='position:fixed;inset:0;margin:auto;width:min(100vw,56.25dvh);height:min(100dvh,177.778vw);pointer-events:auto'
 photo.style.pointerEvents='none';photo.src='/local-reference/'+id+'.jpg';photo.style.clipPath='inset(0 50% 0 0)'
 panel.style.cssText='position:fixed;bottom:8%;left:50%;transform:translateX(-50%);background:white;padding:10px;white-space:nowrap'
 panel.textContent='B '+Number(pts).toFixed(2)+' s · 估算 '
 const slider=document.createElement('input');slider.type='range';slider.oninput=()=>photo.style.clipPath='inset(0 '+(100-Number(slider.value))+'% 0 0)'
 panel.append(slider);button(panel,'退出',exitCompare);document.body.append(photo,panel)
}
if(import.meta.env.DEV)fetch('/local-reference/views.json').then(r=>r.json()).then(list=>list.forEach((v:any)=>button(options,'对照 B'+v[0],()=>compare(v)))).catch(()=>{})
let last=performance.now(),frames:number[]=[]
function frame(now:number){
 const dt=Math.min(.06,(now-last)/1000);frames.push(now-last);if(frames.length>150)frames.shift();last=now
 if(dialog.open){solo.controls.update();solo.renderer.render(solo.scene,solo.cam);return}
 if(flight){let f=flight,u=T.MathUtils.clamp((now-f.start)/640,0,1);u=u*u*(3-2*u);cam.position.lerpVectors(f.p0,f.p,u);c.target.lerpVectors(f.t0,f.t,u);if(u>=1)flight=null}
 if(walk){
  const dir=cam.getWorldDirection(vec());dir.y=0;dir.normalize()
  const step=dir.clone().multiplyScalar(+keys.has('w')-+keys.has('s')).addScaledVector(dir.cross(cam.up),+keys.has('d')-+keys.has('a')).multiplyScalar(dt*1.6)
  const p=cam.position.clone().add(step)
  if(p.x>.15&&p.x<5.59&&p.z>.15&&p.z<5.83&&![...bounds].some(([id,b])=>id!=='floor'&&b.min.y<1.7&&b.max.y>.09&&b.clone().expandByScalar(.14).containsPoint(vec(p.x,b.getCenter(vec()).y,p.z)))){cam.position.copy(p);c.target.add(step)}
 }else c.update()
 for(const [o,{axis,to}] of motions){
  const value=axis==='angle'?o.rotation.y:o.position.x
  const done=reduce||Math.abs(to-value)<.0004
  const next=done?to:T.MathUtils.damp(value,to,10,dt)
  if(axis==='angle')o.rotation.y=next;else o.position.x=next
  if(done)motions.delete(o)
  renderer.shadowMap.needsUpdate=true
 }
 if(fan&&!reduce){renderer.shadowMap.needsUpdate=true;const rotor=root.get('fan')!.children.find(o=>o.name.startsWith('rotor'));if(rotor)rotor.rotation.z+=dt*6}
 renderRoom()
}
$('label').hidden=false;$('label').textContent='正在载入办公室…'
new GLTFLoader().load('/room.glb',g=>{
 scene.add(g.scene);g.scene.updateMatrixWorld(true)
 g.scene.traverse((o:any)=>{if(o.userData.itemId&&!o.parent?.userData.itemId){
  root.set(o.userData.itemId,o)
  // Loose leads are excluded so a phone's outline covers the handset only.
  const b=new T.Box3();o.traverse((c:any)=>{if(!c.name.startsWith('lead_'))b.expandByObject(c)})
  bounds.set(o.userData.itemId,b)}
 if(!o.userData.itemId&&o.parent?.userData.itemId)o.userData.itemId=o.parent.userData.itemId
 if(o.isMesh){
  o.receiveShadow=true;o.castShadow=!['west','east','roof','window','chamfer','chamfer2','blind','door','lintel','light0','light1'].includes(o.userData.itemId)
  if(o.userData.itemId==='lamp'&&o.material.name.includes('light'))o.material=o.material.clone()
  if(o.userData.itemId==='phone'&&/phoneScreen/.test(o.material.name))o.material.emissiveIntensity=0
  if(o.userData.itemId==='fridge'&&/fridgelight/.test(o.material.name)){o.material.emissive.set(0);o.material.emissiveIntensity=0}
 }
 if(o.material?.name.includes('glass')){
  // The GLB shares one glass material across window, cups and lid: clone it so the window keeps its own faint tint.
  o.material=o.material.clone();o.material.transparent=true;o.material.opacity=o.userData.itemId==='window'?.075:o.userData.itemId==='coffee'?.055:.28
  if(o.userData.itemId==='window')o.material.roughness=.23
  o.material.depthWrite=false;o.material.side=T.FrontSide;o.castShadow=false
 }})
 finishes(root,bounds)
 drawOutside=daylight(scene,renderer,cam,root,bounds)
 solo.scene.environment=reflections(solo.renderer)
 solo.scene.environmentIntensity=.66
 lampLight.position.copy(center('lamp')).add(vec(-.06,.09,0))
 fridgeLight.position.copy(center('fridge')).add(vec(0,.41,0))
 home();$('label').hidden=true;renderer.setAnimationLoop(frame)
 const id=new URLSearchParams(location.search).get('item');if(id&&root.has(id))locate(id)
 if(location.search.includes('qa'))Object.assign(window,{qa:{renderRoom,root,bounds,find,info,openSolo,cam,renderer,frames,solo,home,locate,pose,scene,action,active}})
})
