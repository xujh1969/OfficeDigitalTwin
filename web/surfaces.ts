import * as T from 'three'

// Grain, nap and pores, synthesized once. No video pixels enter the model.
function grain(kind:string){
 const size=512,data=new Uint8Array(size*size)
 let seed=12671
 function random(){return (seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296}
 const grid=Float32Array.from({length:65536},()=>random()-.5)
 function noise(x:number,y:number,n:number,m:number){
  const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j
  const at=(a:number,b:number)=>grid[(a&(n-1))+256*(b&(m-1))]
  return (at(i,j)*(1-u)+at(i+1,j)*u)*(1-v)+(at(i,j+1)*(1-u)+at(i+1,j+1)*u)*v
 }
 for(let j=0;j<size;j++)for(let i=0;i<size;i++){
  const x=i/size,y=j/size,r=random()-.5
  let value=0
  if(kind==='stone'){
   const u=x+.13*noise(x*4,y*4,4,4)+.03*noise(x*16,y*16,16,16)
   value=73*noise(u*4,y*4,4,4)+43*noise(u*16,y*16,16,16)+32*noise(x*64,y*64,64,64)+r*39
  }else if(kind==='wood'){
   const u=x+.022*noise(x*4,y*2,4,2)+.004*noise(x*32,y*8,32,8)
   value=31*noise(u*16,y*2,16,2)+24*noise(u*64,y*8,64,8)+24*noise(u*256,y*16,256,16)+r*10
    +6*Math.sin(u*126*Math.PI+noise(u*64,y*4,64,4)*4)
  }else if(kind==='rug'){
   const block=noise(Math.floor(i/64),Math.floor(j/32),8,16)
   value=block*57+48*noise(i/3,j/80,256,8)+r*81+21*Math.sin(i*1.95)+11*Math.cos(i*3.14)
  }else if(kind==='cloth')value=18*Math.cos(i*2.09)+18*Math.sin(j*2.09)+r*60
  else value=32*noise(x*128,y*128,128,128)+35*noise(x*256,y*256,256,256)+r*28
  data[j*size+i]=T.MathUtils.clamp(146+value,0,255)
 }
 const map=new T.DataTexture(data,size,size,T.RedFormat)
 map.wrapS=map.wrapT=T.RepeatWrapping;map.magFilter=T.LinearFilter;map.minFilter=T.LinearMipmapLinearFilter
 map.generateMipmaps=true;map.anisotropy=4;map.needsUpdate=true
 return map
}
export function finishes(roots:Map<string,T.Object3D>,bounds:Map<string,T.Box3>){
 const maps=new Map<string,T.DataTexture>()
 // Fractional occlusion from each footprint softens the contact with the rug.
 const canvas=document.createElement('canvas');canvas.width=canvas.height=768
 const ctx=canvas.getContext('2d')!;ctx.fillStyle='white';ctx.fillRect(0,0,768,768)
 for(const [id,b] of bounds){
  if(['floor','hall','door'].includes(id)||b.min.y>.03||b.max.y<.11)continue
  const s=b.getSize(new T.Vector3()),p=b.getCenter(new T.Vector3())
  const open=['chair','brown','mesh','guest0','guest1','board','bike','desk','return'].includes(id)
  for(const scale of [1,.84]){
   const w=s.x*128*scale,d=s.z*128*scale
   ctx.filter='blur('+(scale===1?21:6)+'px)'
   ctx.fillStyle=open?'#170e0928':'#170e0958'
   ctx.fillRect(p.x*128-w/2,p.z*128-d/2,w,d)
  }
 }
 const ao=new T.CanvasTexture(canvas);ao.flipY=false
 const plates=new Set<T.Material>()
 for(const [id,root] of roots)root.traverse((o:any)=>{
  if(!o.isMesh)return
  const mat=o.material as T.MeshStandardMaterial
  if(id==='fridge'&&mat.name.includes('steel')){
   o.material=mat.clone();o.material.metalness=.28;o.material.roughness=.36;return
  }
  if(id==='water'&&mat.name.includes('blue')){
   o.material=mat.clone();o.material.color.set(0x6daed5);o.material.transparent=true;o.material.opacity=.62;o.material.roughness=.17;return
  }
  if(plates.has(mat))return
  plates.add(mat)
  const name=mat.name
  const kind=name.includes('stone')?'stone':/wood|dark|oak|teak/.test(name)?'wood':/rug|weave/.test(name)?'rug':/seat|leather|tan/.test(name)?'hide':name.includes('fabric')?'cloth':''
  if(!kind)return
  if(!maps.has(kind))maps.set(kind,grain(kind))
  if(name.includes('seat'))mat.roughness=.39
  if(name.includes('leather')){mat.roughness=.51;mat.envMapIntensity=.52}
  if(name.includes('wood'))mat.roughness=.205
  mat.onBeforeCompile=shader=>{
   shader.uniforms.detail={value:maps.get(kind)}
   shader.uniforms.contact={value:ao}
   shader.vertexShader='varying vec3 coord;varying vec3 axis;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncoord=position;axis=abs(normal);')
   shader.fragmentShader='varying vec3 coord;varying vec3 axis;uniform sampler2D detail,contact;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
   #include <color_fragment>
   vec2 uvLocal=axis.y>max(axis.x,axis.z)?coord.xz:axis.z>axis.x?coord.xy:coord.zy;
   ${kind==='rug'?`
   vec2 base=coord.xz+vec2(2.87,2.99);
   vec2 tile=base/vec2(5.74,5.98)*12.;
   vec2 tex=mix(tile.xy,tile.yx,mod(floor(tile.x)+floor(tile.y),2.));
   float grain=texture2D(detail,tex).r;
   diffuseColor.rgb*=pow(grain*1.77,2.0)*texture2D(contact,base/6.).r;
   `:`
   vec2 tex=uvLocal*${kind==='stone'?'vec2(1.5)':kind==='wood'?'vec2(1.04,.76)':kind==='hide'?'vec2(5.0)':'vec2(3.0)'};
   float grain=texture2D(detail,tex).r;
   diffuseColor.rgb*=1.+(grain-.572)*${kind==='wood'?'2.0':kind==='hide'?'0.75':'1.4'};
   `}
   `).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(grain-.572)*.44,.06,1.);')
  }
  mat.customProgramCacheKey=()=>kind
 })
}
export function reflections(renderer:T.WebGLRenderer){
 // Bright apertures in an otherwise dim room give lacquer and metal broad glints.
 const proxy=new T.Scene(),pmrem=new T.PMREMGenerator(renderer)
 proxy.background=new T.Color(.057,.052,.047)
 function panel(x:number,y:number,z:number,w:number,h:number,intensity:number){
  const o=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(intensity,intensity*.98,intensity*.94),side:T.DoubleSide}))
  o.position.set(x,y,z);o.lookAt(0,0,0);proxy.add(o)
 }
 panel(0,.86,3.4,4,2.35,6.8);panel(-3,.6,0,4,2,.63);panel(3,.8,0,4,3,.42)
 panel(0,2.5,0,5,5,.5);panel(0,1,-3.4,3.8,1.8,.39)
 for(const x of [-1.3,1.3])panel(x,2.1,-.24,.15,1.8,3)
 const env=pmrem.fromScene(proxy,.018,.1,20).texture
 proxy.children.forEach((o:any)=>{o.material.dispose();o.geometry.dispose()})
 pmrem.dispose();return env
}
