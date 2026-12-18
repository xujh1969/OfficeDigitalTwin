import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage()
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('console',e=>{if(e.type()==='error')errors.push(e.text())})
const mode=process.argv[2]||'after'
const wait=ms=>p.waitForTimeout(ms),button=s=>p.locator(s).click({timeout:3500})
const shot=async n=>{await wait(380);await p.screenshot({path:'../qa/ui-'+mode+n+'.jpg',quality:92})}
for(const [width,height] of [[1280,800],[390,844]]){
 await p.setViewportSize({width,height})
 await p.goto('http://127.0.0.1:'+(mode==='release'?4186:5186)+'/?qa')
 await p.waitForFunction(()=>window.qa)
 await shot(width)
 console.log(width,await p.evaluate(()=>[qa.root.size,...['header','footer','.lightbar'].map(s=>{let b=document.querySelector(s).getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(Math.round)})]))
 if(width<700&&mode!=='before')await button('#anglesMenu')
 await button('footer button:first-child')
 await shot(width+'inside')
 if(mode!=='before'){
  await button('#sky');await p.getByText('黄昏',{exact:true}).click();await shot(width+'sun')
  await button('#play');await wait(680);await button('#play')
  assert(+await p.inputValue('#time')<10)
  await p.getByText('夜晚',{exact:true}).click();await button('#sky')
  await button('#lights');await shot(width+'lit')
  await button('#clean');assert(await p.locator('header').isHidden());await p.keyboard.press('Escape')
  await p.keyboard.press('/');await p.fill('[type=search]','冰箱');await p.keyboard.press('Enter')
  await wait(800);await p.getByText('开门 / 亮灯',{exact:true}).click();await wait(950);await shot(width+'fridge')
  assert(await p.evaluate(()=>qa.active.has('fridge')))
  await p.locator('aside .x').click()
 }

}
await b.close()
assert.deepEqual(errors,[])
