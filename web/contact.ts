import * as T from 'three'

// View-space ambient obscurance. Paired scales cover both small objects and chair feet.
export function contactPass(renderer:T.WebGLRenderer,scene:T.Scene,camera:T.PerspectiveCamera){
 const depth=new T.DepthTexture(1,1,T.UnsignedIntType)
 const buffer=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthTexture:depth,samples:2})
 const size=new T.Vector2(),screen=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const material=new T.ShaderMaterial({
  depthTest:false,depthWrite:false,uniforms:{colorTex:{value:buffer.texture},depthTex:{value:depth},resolution:{value:size},inverse:{value:camera.projectionMatrixInverse}},
  vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader:`varying vec2 v;
  uniform sampler2D colorTex,depthTex;
  uniform vec2 resolution;
  uniform mat4 inverse;
  vec3 pointAt(vec2 p){
   vec4 q=inverse*vec4(p*2.-1.,texture2D(depthTex,p).r*2.-1.,1.);
   return q.xyz/q.w;
  }
  void main(){
   vec3 p=pointAt(v),dx=dFdx(p),dy=dFdy(p);
   vec3 normal=normalize(cross(dx,dy));
   vec3 rgb=texture2D(colorTex,v).rgb;
   if(p.z> -35.){
    float rot=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))*6.283;
    vec2 dir=vec2(cos(rot),sin(rot));
    float occ=0.;
    for(int i=0;i<16;i++){
     float a=(float(i)+.6)/16.;
     float radius=min(.153/(-p.z*inverse[1][1]),.12)*a*a;
     vec2 offset=dir*(radius+1.5/resolution.y)*vec2(resolution.y/resolution.x,1.);
     vec3 d=pointAt(v+offset)-p;
     float len=length(d);
     float slope=dot(normal,d)/max(len,.00001);
     occ+=max(0.,slope-.075)*max(0.,1.-len/.31);
     dir=mat2(-.737,.675,-.675,-.737)*dir;
    }
    rgb*=max(.34,exp(-occ*.18));
   }
   gl_FragColor=vec4(rgb,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
 })
 screen.add(new T.Mesh(new T.PlaneGeometry(2,2),material))
 return ()=>{
  renderer.getDrawingBufferSize(size)
  buffer.setSize(size.x,size.y)
  renderer.setRenderTarget(buffer);renderer.render(scene,camera)
  renderer.setRenderTarget(null);renderer.render(screen,ortho)
 }
}
