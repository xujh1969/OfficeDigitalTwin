import {chromium} from 'playwright'
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:1280,height:800}})
p.on('pageerror',console.error)
p.on('console',m=>{if(m.type()==='error')console.error(m.text())})
const name=process.argv[2]||'final',shot=async s=>p.screenshot({path:'../qa/'+name+s+'.jpg'}),wait=t=>p.waitForTimeout(t),click=t=>p.getByText(t,{exact:true}).first().click({timeout:3000})
await p.goto('http://127.0.0.1:5186/?qa')
await p.waitForFunction(()=>window.qa,null,{timeout:15000})
const list=await p.evaluate(()=>fetch('/local-reference/views.json').then(r=>r.json()))
for(let [id,x,t,f] of list){
 const png=await p.evaluate(([x,t,f])=>{
 const {renderer:r,scene,cam,pose}=qa
 pose(cam.position.clone().fromArray(x),cam.position.clone().fromArray(t));cam.aspect=9/16;cam.fov=f;cam.updateProjectionMatrix()
 r.setSize(1080,1920,false);qa.renderRoom();return r.domElement.toDataURL()
 },[x,t,f])
 ;(await import('node:fs')).writeFileSync('../qa/render'+id+'.png',Buffer.from(png.split(',')[1],'base64'))
}
await b.close()