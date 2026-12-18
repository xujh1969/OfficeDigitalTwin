import {chromium} from 'playwright'
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:1280,height:800}})
p.on('pageerror',console.error)
p.on('console',m=>{if(m.type()==='error')console.error(m.text())})
const name=process.argv[2]||'final',shot=async s=>p.screenshot({path:'../qa/'+name+s+'.jpg'}),wait=t=>p.waitForTimeout(t),click=t=>p.getByText(t,{exact:true}).first().click({timeout:3000})
await p.goto('http://127.0.0.1:5186/?qa')
await p.waitForFunction(()=>window.qa,null,{timeout:15000})
await wait(500);await shot('home')
const search=async q=>{await p.fill('input',q);console.log(q,await p.locator('#results').innerText())}
await search('马形摆件');await p.keyboard.press('Enter');await wait(950);await shot('horse')
const pos=()=>p.evaluate(()=>qa.cam.position.toArray().join())
let before=await pos();await click('360° 查看');await click('侧面');await shot('solo');await p.keyboard.press('Escape');await wait(300);console.log('stable',before===await pos())
if(name==='gray'){await b.close();process.exit()}
for(const q of ['显示器','椅子','zixingche','头盔','水桶','zzzzzz','mxbj'])await search(q)
for(const [q,btn] of [['落地扇','转动'],['台灯','开关'],['机箱','灯效'],['主办公桌','抽屉（示意）'],['移动白板','聚焦']]){
 await search(q);await p.keyboard.press('Enter');await wait(750);await click(btn);await wait(320);await shot(q)
}
await click('工具');await click('动作复位');await click('玻璃穿透 ✓');await click('减少动态');await click('俯视');await shot('top');await click('返回')
await search('访客椅');await p.keyboard.press('ArrowDown');await p.keyboard.press('Enter');await wait(750);console.log(await p.locator('h2').innerText())
await search('小茶杯');await p.locator('#results button').last().click();await click('自动旋转 / 暂停');await wait(500);await click('自动旋转 / 暂停');await click('复位');await shot('cup');await p.locator('dialog button.x').click();await wait(300)
await p.setViewportSize({width:1920,height:1080})
await p.evaluate(()=>qa.home());await wait(700)
console.log(await p.evaluate(async()=>{
 const {openSolo,solo,renderer,cam,action,home,frames}=qa,mem=[],v=cam.position.clone()
 for(let i=0;i<30;i++){
  openSolo(['bike','cup1','helmet'][i%3])
  await new Promise(requestAnimationFrame)
  if(i%5===4)mem.push({...solo.renderer.info.memory})
 }
 document.querySelector('dialog').close()
 for(let id of ['desk','tower','lamp','fan','board']){action(id);if(id!=='board')action(id)}
 home()
 return {mem,drift:cam.position.distanceTo(v)}
}))
await wait(450)
await click('工具');await click('对照 B68');await p.locator('[type=range]:visible').fill('63');await wait(300);await shot('compare');await click('退出')
await click('工具');await click('测量');await shot('measure');await p.locator('aside button.x').click()
await click('工具');await click('寻物');await click('提示');await click('轮廓');await shot('game');await click('退出')
for(let s of ['入口','桌前','桌后','茶几','窗边','储物角']){await p.locator('footer').getByText(s).click();await wait(200);await shot(s)}
await click('工具');await click('漫游 WASD');await p.keyboard.down('w');await wait(1100);await p.keyboard.up('w');await shot('walk')
await click('全景');await p.mouse.move(894,514);await p.mouse.click(894,514);await shot('pick');await click('全景')
console.log(await p.evaluate(async()=>{
 qa.frames.length=0
 await new Promise(r=>setTimeout(r,3200))
 return {ms:qa.frames.reduce((a,b)=>a+b,0)/qa.frames.length,frames:qa.frames.length}
}))
const list=await p.evaluate(()=>fetch('/local-reference/views.json').then(r=>r.json()))
for(let [id,x,t,f] of list){
 const png=await p.evaluate(([x,t,f])=>{
 const {renderer:r,scene,cam,pose}=qa
 pose(cam.position.clone().fromArray(x),cam.position.clone().fromArray(t));cam.aspect=9/16;cam.fov=f;cam.updateProjectionMatrix()
 r.setSize(1080,1920,false);qa.renderRoom();return r.domElement.toDataURL()
 },[x,t,f])
 ;(await import('node:fs')).writeFileSync('../qa/render'+id+'.png',Buffer.from(png.split(',')[1],'base64'))
}
const mobile=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true})
await mobile.goto('http://127.0.0.1:5186/?item=bike&qa');await mobile.waitForSelector('aside');await mobile.waitForTimeout(900)
await mobile.getByText('360° 查看').tap();await mobile.getByText('背面').tap();await mobile.screenshot({path:'../qa/mobile.jpg'})
await mobile.setViewportSize({width:844,height:390});await mobile.waitForTimeout(400);await mobile.goBack();await mobile.waitForTimeout(300)
console.log('closed',await mobile.locator('dialog').isHidden())
await b.close()
