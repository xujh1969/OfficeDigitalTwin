// Draws the monitor wallpapers and screen content as PNGs for build.py to embed in the GLB.
// Run from web/: node textures.mjs  ->  ../assets/textures/*.png
import {chromium} from 'playwright'
import fs from 'node:fs'
const dir='../assets/textures'
fs.mkdirSync(dir,{recursive:true})
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage()
await p.setContent('<canvas id="c" width="1280" height="700"></canvas>')
const save=async(name,draw,h=700)=>{
 const url=await p.evaluate(([draw,h])=>{
  const c=document.getElementById('c');c.width=1280;c.height=h
  const x=c.getContext('2d')
  x.clearRect(0,0,1280,h)
  const R=(a,b,w,hh,r)=>{x.beginPath();x.roundRect(a,b,w,hh,r);x.fill()}
  const font=(px,bold)=>{x.font=(bold?'bold ':'')+px+'px "Microsoft YaHei","Segoe UI",sans-serif'}
  const cols=['#3b82f6','#22c55e','#f59e0b','#ef4444','#8b5cf6','#06b6d4']
  new Function('x','R','font','cols',draw)(x,R,font,cols)
  return c.toDataURL('image/png')
 },[draw,h])
 fs.writeFileSync(dir+'/'+name,Buffer.from(url.split(',')[1],'base64'))
 console.log('wrote',name)
}
// Base monitor: light blue desktop with a dark chat window, as seen in video1.
await save('screen-base.png',`
 const g=x.createLinearGradient(0,0,1280,700);g.addColorStop(0,'#6fa8dc');g.addColorStop(1,'#bcd9f2');x.fillStyle=g;x.fillRect(0,0,1280,700)
 for(let i=0;i<6;i++){x.fillStyle=cols[i];R(26,28+i*74,44,44,9);x.fillStyle='rgba(255,255,255,.85)';x.fillRect(30,80+i*74,36,5)}
 x.fillStyle='#1e2024';R(170,34,1060,600,10)
 x.fillStyle='#17181b';R(170,34,1060,38,[10,10,0,0])
 ;['#ff5f57','#febc2e','#28c840'].forEach((c,i)=>{x.fillStyle=c;x.beginPath();x.arc(192+i*20,53,6,0,7);x.fill()})
 x.fillStyle='#26282d';x.fillRect(170,72,260,562)
 x.fillStyle='#33363c';R(186,86,228,32,8)
 for(let i=0;i<9;i++){const y=132+i*56;x.fillStyle=cols[i%6];x.beginPath();x.arc(204,y+20,16,0,7);x.fill();x.fillStyle='#d7d9dd';x.fillRect(230,y+8,120,8);x.fillStyle='#6b6f76';x.fillRect(230,y+24,90,6);x.fillStyle='#2f3136';x.fillRect(170,y+48,260,1)}
 x.fillStyle='#1e2024';x.fillRect(430,72,800,562)
 for(const [side,y,c] of [[0,96,'#3a3d43'],[1,156,'#2f6fde'],[0,216,'#3a3d43'],[1,276,'#2f6fde'],[0,336,'#3a3d43'],[1,396,'#2f6fde']]){
  const w=250+((y*7)%130),bx=side?1150-w:510
  x.fillStyle=c;R(bx,y,w,52,12)
  x.fillStyle='rgba(255,255,255,.9)';for(let k=0;k<3;k++)x.fillRect(bx+16,y+12+k*14,w-40-((k*37)%60),6)
  x.fillStyle=cols[(y/60)%6|0];x.beginPath();x.arc(side?1196:474,y+26,18,0,7);x.fill()}
 x.fillStyle='#26282d';x.fillRect(430,580,800,54);x.fillStyle='#33363c';R(446,590,620,34,8);x.fillStyle='#2f6fde';R(1080,590,130,34,8)
 x.fillStyle='rgba(20,22,26,.92)';x.fillRect(0,664,1280,36)
 for(let i=0;i<7;i++){x.fillStyle=cols[i];R(300+i*52,670,24,24,6)}
 x.fillStyle='#e5e7eb';font(16);x.fillText('14:36',1196,688)
`)
// Arm monitor: dark operations dashboard facing the visitors.
await save('screen-arm.png',`
 x.fillStyle='#0d1117';x.fillRect(0,0,1280,700)
 x.fillStyle='#161b22';x.fillRect(0,0,1280,64)
 x.fillStyle='#e6edf3';font(26,true);x.fillText('运营数据看板',36,42)
 x.fillStyle='#7d8590';font(16);x.fillText('2026 年 12 月 · 实时',250,42)
 ;[['活跃用户','12,480','+8.2%','#3fb950'],['转化率','4.7%','+0.6%','#3fb950'],['客单价','¥326','-1.3%','#f85149']].forEach(([t,v,d,c],i)=>{
  const x0=36+i*408;x.fillStyle='#161b22';R(x0,88,384,120,12)
  x.fillStyle='#7d8590';font(18);x.fillText(t,x0+24,124)
  x.fillStyle='#e6edf3';font(44,true);x.fillText(v,x0+24,180)
  x.fillStyle=c;font(18);x.fillText(d,x0+300,180)})
 x.fillStyle='#161b22';R(36,232,760,432,12)
 x.fillStyle='#7d8590';font(16);x.fillText('近 8 周趋势',60,266)
 x.strokeStyle='#30363d';x.lineWidth=1
 for(let i=0;i<6;i++){x.beginPath();x.moveTo(76,290+i*64);x.lineTo(776,290+i*64);x.stroke()}
 const pts=[590,570,600,545,560,585,500,520,480,450,465,430,445,420,380,395,360,340,355,320,335,300,315,290]
 x.beginPath();pts.forEach((y,i)=>{const px=76+i*(700/(pts.length-1));i?x.lineTo(px,y):x.moveTo(px,y)})
 x.strokeStyle='#58a6ff';x.lineWidth=3;x.stroke()
 x.lineTo(776,640);x.lineTo(76,640);x.closePath()
 const g2=x.createLinearGradient(0,150,0,640);g2.addColorStop(0,'rgba(88,166,255,.35)');g2.addColorStop(1,'rgba(88,166,255,0)');x.fillStyle=g2;x.fill()
 x.fillStyle='#161b22';R(816,232,428,432,12)
 x.fillStyle='#7d8590';font(16);x.fillText('渠道分布',846,266)
 ;[120,180,150,220,260,200,300,340].forEach((h,i)=>{x.fillStyle=i%3===2?'#3fb950':'#58a6ff';R(846+i*48,620-h,30,h,4)})
 x.fillStyle='#30363d';x.fillRect(836,620,388,1)
`)
// Phone lock screen: clock, date, two rows of app tiles and a dock. Lit only when the viewer taps the phone.
await save('phone-home.png',`
 const g=x.createLinearGradient(0,0,1280,620);g.addColorStop(0,'#16233f');g.addColorStop(.55,'#3a5c8c');g.addColorStop(1,'#e08668');x.fillStyle=g;x.fillRect(0,0,1280,620)
 x.textAlign='center';x.fillStyle='rgba(255,255,255,.94)';font(64,true);x.fillText('09:41',640,140)
 font(26);x.fillStyle='rgba(255,255,255,.78)';x.fillText('12 月 17 日　星期四',640,188);x.textAlign='left'
 for(let i=0;i<4;i++)for(let j=0;j<2;j++){
  const px=132+i*272,py=236+j*136
  x.fillStyle='rgba(255,255,255,.16)';R(px,py,116,116,28)
  x.fillStyle=cols[(i+j*2)%6];R(px+24,py+24,68,68,20)
  x.fillStyle='rgba(255,255,255,.7)';x.fillRect(px+30,py+94,56,6)}
 for(let i=0;i<4;i++){
  x.fillStyle='rgba(255,255,255,.2)';R(96+i*280,506,232,72,24)
  x.fillStyle=cols[(i+3)%6];R(116+i*280,522,40,40,13)
  x.fillStyle='rgba(255,255,255,.82)';x.fillRect(170+i*280,536,112,8)}
 x.fillStyle='rgba(255,255,255,.4)';R(520,594,240,8,4)
`,620)
// Door name plate: dark plate, gold title, gold band along the bottom, small badge at the top left.
await save('platesign.png',`
 x.fillStyle='#1b1c1f';x.fillRect(0,0,1280,598)
 x.fillStyle='#26282d';R(0,0,1280,598,26)
 const g=x.createLinearGradient(0,470,0,598);g.addColorStop(0,'#c9a24a');g.addColorStop(1,'#a8842f');x.fillStyle=g;x.fillRect(0,486,1280,112)
 x.fillStyle='#8fd6d2';x.beginPath();x.arc(118,112,26,0,7);x.fill()
 x.fillStyle='#1b1c1f';x.beginPath();x.arc(118,112,11,0,7);x.fill()
 x.textAlign='center';x.fillStyle='#e6c271';font(206,true);x.fillText('副总经理',700,352);x.textAlign='left'
 x.fillStyle='#e6c271';x.fillRect(96,398,1088,5)
`,598)
await b.close()