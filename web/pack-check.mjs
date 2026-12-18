import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:940,height:780}})
const release=process.argv.includes('release')
if(!release)await p.route('**/room.glb',route=>route.fulfill({path:'../qa/pack-build/models/office.glb'}))
await p.goto('http://127.0.0.1:'+(release?4186:5186)+'/?qa')
await p.waitForFunction(()=>window.qa)
console.log(await p.evaluate(()=>[qa.root.size,qa.bounds.get('bag'),qa.find('bag').ok]))
for(const [name,v] of [['front',[2.71,1.10,4.68]],['side',[2.36,1.05,5.17]],['room',[1.68,1.59,3.5]]]){
 await p.evaluate(v=>{let a=qa.cam.position.clone();qa.pose(a.fromArray(v),a.clone().set(3.2,.665,5.47))},v)
 await p.waitForTimeout(600);await p.screenshot({path:'../qa/pack-'+name+'.jpg'})
}
await p.fill('input[type=search]','电脑包');await p.keyboard.press('Enter')
await p.waitForTimeout(1000)
assert((await p.locator('aside').innerText()).includes('双肩'))
await p.getByText('360° 查看').click({timeout:3000})
await p.waitForTimeout(470);await p.screenshot({path:'../qa/pack-solo.jpg'})
await b.close()
