import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const before=process.argv.includes('before'),b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:1440,height:900}})
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
await p.goto('http://127.0.0.1:'+(process.argv.includes('release')?'4186':'5186')+'/?qa')
await p.waitForFunction(()=>window.qa)
const wait=()=>p.waitForTimeout(470)
async function shot(name,pos,target){
 if(pos)await p.evaluate(([a,t])=>qa.pose(qa.cam.position.clone().fromArray(a),qa.cam.position.clone().fromArray(t)),[pos,target])
 await wait()
 await p.screenshot({path:'../qa/'+(before?'before-':'after-')+name+'.jpg',quality:94})
}
await shot('home')
await shot('chairs',[1.76,1.48,5.04],[2.78,.68,3.49])
await shot('tea',[2.06,1.39,4.44],[1.36,.55,3])
await shot('desk',[5.33,1.61,4.88],[3.84,1.02,3.8])
await shot('sofa',[3.1,1.66,1.81],[.69,.94,3.79])
await shot('glass',[2.4,1.6,4.3],[3.06,1.49,6.5])
await shot('day',[1.08,1.62,1.09],[2.85,1.17,4.19])
if(!before){
 const measure=()=>p.evaluate(()=>{const c=document.createElement('canvas');c.width=128;c.height=80;const ctx=c.getContext('2d');qa.renderRoom();ctx.drawImage(document.querySelector('#room'),0,0,128,80);return ctx.getImageData(0,40,128,40).data.filter((v,i)=>i%4===1).reduce((s,x)=>s+x,0)/5120})
 const day=await measure()
 await p.locator('#sky').click();await p.locator('#time').fill('18.5');await p.locator('#sky').click();await shot('sunset')
 await p.locator('#sky').click();await p.locator('#time').fill('21');await p.locator('#sky').click();await shot('night');const night=await measure()
 await p.locator('#lights').click();await shot('lit');const lit=await measure()
 console.log({day,night,lit});assert(night<day*.68&&lit>night*1.45)
 await p.locator('#lights').click();await wait();assert(Math.abs(await measure()-night)<2)
 await p.setViewportSize({width:390,height:844});await p.locator('#lights').tap({timeout:800}).catch(()=>p.locator('#lights').click());await shot('mobile')
}
await b.close()
assert.deepEqual(errors,[])
