import {chromium} from 'playwright'
import fs from 'node:fs'
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:1920,height:1080}})
p.on('pageerror',console.error)
await p.goto('http://127.0.0.1:5186/?qa')
await p.waitForFunction(()=>window.qa)
await p.waitForTimeout(900)
const stats=await p.evaluate(async()=>{
 const {renderer:r,root,bounds,find,home,solo,openSolo,frames}=qa
 const first=performance.now()
 const chain=['cabinet','low','golf','tube','return'].map(id=>[id,Math.round(bounds.get(id).min.z*1000),Math.round(bounds.get(id).max.z*1000)])
 if(chain.some((a,i)=>i>0&&a[1]<=chain[i-1][2]))throw Error(JSON.stringify(chain))
 for(const id of ['guest0','guest1']){
  const axis=root.get(id).position.clone().set(0,0,1).applyQuaternion(root.get(id).quaternion)
  if(axis.x>-.94||bounds.get(id).max.x>=bounds.get('desk').min.x||Math.abs(bounds.get(id).min.y)>.001)throw Error('Chair pose '+id)
 }
 let views={},bad=[],sheet=document.createElement('canvas');sheet.width=1280;sheet.height=Math.ceil(root.size/10)*120;const ctx=sheet.getContext('2d');ctx.fillStyle='#e8e7e1';ctx.fillRect(0,0,sheet.width,sheet.height);ctx.fillStyle='#223633'
 let i=0
 for(let [id,o] of root){
 const v=find(id);views[id]=v
 if(!v.ok||bounds.get(id).isEmpty())bad.push(id)
 home();openSolo(id)
 solo.renderer.render(solo.scene,solo.cam)
 ctx.drawImage(solo.renderer.domElement,i%10*128,Math.floor(i/10)*120,128,99);ctx.fillText(id,i%10*128+4,Math.floor(i/10)*120+112);i++
 }
 document.querySelector('dialog').close();home()
 return {chain,views,bad,count:root.size,first,renderer:r.getContext().getParameter(r.getContext().getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),draw:r.info.render.calls,tri:r.info.render.triangles,memory:r.info.memory,solo:solo.renderer.info.memory,sheet:sheet.toDataURL()}
})
fs.writeFileSync('../qa/grid.png',Buffer.from(stats.sheet.split(',')[1],'base64'));fs.copyFileSync('../qa/grid.png','public/catalog.png');delete stats.sheet
fs.writeFileSync('../qa/visibility.json',JSON.stringify(stats,null,2));delete stats.views;console.log(stats)
await b.close()
