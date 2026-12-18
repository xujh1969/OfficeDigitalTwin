import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:940,height:780}})
const release=process.argv.includes('release')
if(!release)await p.route('**/room.glb',route=>route.fulfill({path:'../qa/tea-build/office.glb'}))
await p.goto('http://127.0.0.1:'+(release?4186:5186)+'/?qa')
await p.waitForFunction(()=>window.qa)
console.log(await p.evaluate(()=>[qa.root.size,...['horse','tray','coffee','box','tin','tools','tea.remote'].map(id=>[id,qa.bounds.get(id),qa.find(id).ok])]))
for(const [name,v,t] of [
 ['steed',[3.11,1.30,3.11],[3.61,1.07,2.89]],
 ['statue',[4.12,1.23,2.72],[3.61,1.07,2.89]],
 ['machine',[1.12,.8,2.19],[1.58,.62,2.30]],
 ['table',[1.35,1.99,3.63],[1.47,.49,2.87]]]){
 await p.evaluate(([v,t])=>{let a=qa.cam.position.clone();qa.pose(a.fromArray(v),a.clone().set(...t))},[v,t])
 await p.waitForTimeout(600);await p.screenshot({path:'../qa/tea-'+name+'.jpg'})
}
await p.fill('input[type=search]','咖啡机');await p.keyboard.press('Enter')
await p.waitForTimeout(1000)
assert((await p.locator('aside').innerText()).includes('咖啡'))
await p.getByText('360° 查看').click({timeout:3000})
await p.waitForTimeout(470);await p.screenshot({path:'../qa/tea-solo.jpg'})
await p.keyboard.press('Escape')
await p.fill('input[type=search]','马形摆件');await p.keyboard.press('Enter')
await p.waitForTimeout(1000)
assert((await p.locator('aside').innerText()).includes('马形'))
await p.getByText('360° 查看').click({timeout:3000})
await p.waitForTimeout(600);await p.screenshot({path:'../qa/tea-horse-solo.jpg'})
await b.close()
