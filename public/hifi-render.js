// OUTSIDE THE WALL — "rugged realism" post pipeline (original implementation).
// Full-resolution MSAA scene pass, then:
//  1. bright-pass + downsample to 1/4 res, separable blur (two ping-pong taps)
//     -> wide soft bloom on fluorescent strips, windows, sun-lit snow, flashes
//  2. sun glare: soft disc + horizontal streak + faint lens-dirt smudges that
//     only show when the sun is on screen and unoccluded by fog/weather
//  3. cold filmic grade: mild desaturation, teal shadows, warm highlights,
//     contrast S-curve, vignette, very fine grain, damage pulse / RGB split.
// Same public API as createRetroRenderer so existing hooks keep working.
export function createHifiRenderer(THREE,renderer,{enabled=true}={}){
 const quadScene=new THREE.Scene(),quadCamera=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
 const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2));quadScene.add(quad);
 let scene0=null,bloomA=null,bloomB=null,active=!!enabled,frame=0;
 const size=new THREE.Vector2(1,1),texel=new THREE.Vector2(1,1);
 let sceneStats={calls:0,triangles:0,postprocessCalls:0};
 const vs=`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
 const bright=new THREE.ShaderMaterial({uniforms:{tSource:{value:null},uThreshold:{value:1.1}},vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:`
  uniform sampler2D tSource;uniform float uThreshold;varying vec2 vUv;
  void main(){vec3 c=texture2D(tSource,vUv).rgb;float l=max(c.r,max(c.g,c.b));float k=smoothstep(uThreshold,uThreshold+.25,l);gl_FragColor=vec4(c*k,1.);}`});
 const blur=new THREE.ShaderMaterial({uniforms:{tSource:{value:null},uDir:{value:new THREE.Vector2()}},vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:`
  uniform sampler2D tSource;uniform vec2 uDir;varying vec2 vUv;
  void main(){vec3 c=texture2D(tSource,vUv).rgb*.227;
   c+=(texture2D(tSource,vUv+uDir*1.38).rgb+texture2D(tSource,vUv-uDir*1.38).rgb)*.316;
   c+=(texture2D(tSource,vUv+uDir*3.23).rgb+texture2D(tSource,vUv-uDir*3.23).rgb)*.070;
   gl_FragColor=vec4(c,1.);}`});
 const uniforms={tSource:{value:null},tBloom:{value:null},uTime:{value:0},uPulse:{value:0},uPulseColor:{value:{x:.75,y:.08,z:.05,isVector3:true}},
  uSun:{value:{x:.5,y:.5,isVector2:true}},uSunVis:{value:0},uSunColor:{value:{x:1,y:.92,z:.8,isVector3:true}},uAspect:{value:1},uBloom:{value:.55},uExposure:{value:1}};
 const composite=new THREE.ShaderMaterial({uniforms,vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:`
  precision highp float;
  uniform sampler2D tSource,tBloom;uniform float uTime,uPulse,uSunVis,uAspect,uBloom,uExposure;uniform vec3 uPulseColor,uSunColor;uniform vec2 uSun;varying vec2 vUv;
  vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
  float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
  void main(){
   vec2 q=vUv-.5;vec2 ca=q*(.0008+uPulse*.010);
   vec3 col=vec3(texture2D(tSource,vUv+ca).r,texture2D(tSource,vUv).g,texture2D(tSource,vUv-ca).b);
   vec3 bl=texture2D(tBloom,vUv).rgb;
   // Lens dirt: low-frequency smudges revealed by bloom + sun.
   float dirt=smoothstep(.55,.95,noise(vUv*vec2(6.*uAspect,6.)))*.8+smoothstep(.7,1.,noise(vUv*vec2(17.*uAspect,17.)+3.))*.5;
   col+=bl*uBloom*(1.+dirt*.8);
   // Sun glare.
   vec2 d=(vUv-uSun)*vec2(uAspect,1.);float r=length(d);
   float glare=exp(-r*5.5)*.55+exp(-r*18.)*.9+exp(-abs(d.y)*90.)*exp(-abs(d.x)*2.6)*.18;
   glare+=exp(-length((vUv-(1.-uSun))*vec2(uAspect,1.))*14.)*.06; // faint ghost opposite the sun
   col+=uSunColor*glare*uSunVis*(1.+dirt*1.5);
   col=aces(col*uExposure*.8);
   col=pow(col,vec3(1./2.2));
   // Cold filmic grade (display space).
   float l=dot(col,vec3(.2126,.7152,.0722));
   col=mix(vec3(l),col,.84);
   col+=mix(vec3(-.018,.006,.03),vec3(.03,.012,-.02),smoothstep(.1,.8,l));
   col=clamp(col,0.,1.);col=mix(col,col*col*(3.-2.*col),.35);
   float v=smoothstep(.95,.25,length(q*vec2(1.1,1.)));col*=mix(.72,1.,v);
   col=mix(col,uPulseColor,uPulse*(1.-v)*.6);
   col+=(hash(vUv*vec2(1920.,1080.)+fract(uTime)*91.)-.5)*.018;
   gl_FragColor=vec4(clamp(col,0.,1.),1.);
  }`});
 function makeTarget(w,h,ms){const t=new THREE.WebGLRenderTarget(w,h,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,type:THREE.HalfFloatType,depthBuffer:ms,stencilBuffer:false});if(ms)t.samples=4;return t}
 function resize(w=innerWidth,h=innerHeight){
  const pr=renderer.getPixelRatio(),W=Math.max(2,Math.round(w*pr)),H=Math.max(2,Math.round(h*pr));size.set(W,H);
  for(const t of [scene0,bloomA,bloomB])t?.dispose();
  scene0=makeTarget(W,H,true);bloomA=makeTarget(Math.max(1,W>>2),Math.max(1,H>>2),false);bloomB=makeTarget(Math.max(1,W>>2),Math.max(1,H>>2),false);
  texel.set(1/bloomA.width,1/bloomA.height);uniforms.uAspect.value=W/H;
 }
 function pass(mat,target){quad.material=mat;renderer.setRenderTarget(target);renderer.render(quadScene,quadCamera)}
 function draw(scene,camera){
  if(!active){renderer.setRenderTarget(null);renderer.render(scene,camera);sceneStats={calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,postprocessCalls:0};return}
  if(!scene0)resize();frame++;uniforms.uExposure.value=renderer.toneMappingExposure;uniforms.uTime.value=performance.now()*.001;
  uniforms.uPulse.value*=.9;if(uniforms.uPulse.value<.002)uniforms.uPulse.value=0;
  // Scene pass keeps ACES tone mapping; output is linear->sRGB in composite.
  renderer.setRenderTarget(scene0);renderer.clear();renderer.render(scene,camera);
  const calls=renderer.info.render.calls,tris=renderer.info.render.triangles;
  const tone=renderer.toneMapping,exp=renderer.toneMappingExposure;renderer.toneMapping=THREE.NoToneMapping;
  bright.uniforms.tSource.value=scene0.texture;pass(bright,bloomA);
  for(let i=0;i<2;i++){blur.uniforms.tSource.value=bloomA.texture;blur.uniforms.uDir.value.set(texel.x*(1+i),0);pass(blur,bloomB);
   blur.uniforms.tSource.value=bloomB.texture;blur.uniforms.uDir.value.set(0,texel.y*(1+i));pass(blur,bloomA)}
  uniforms.tSource.value=scene0.texture;uniforms.tBloom.value=bloomA.texture;pass(composite,null);
  renderer.toneMapping=tone;renderer.toneMappingExposure=exp;
  sceneStats={calls,triangles:tris,postprocessCalls:6};
 }
 const sunV=new THREE.Vector3();
 // Call each frame with the sun's world position (or direction*far) and 0..1 strength.
 function setSun(camera,worldPos,strength=1,color){
  sunV.copy(worldPos).project(camera);const on=sunV.z<1&&Math.abs(sunV.x)<1.4&&Math.abs(sunV.y)<1.4;
  uniforms.uSun.value.x=sunV.x*.5+.5;uniforms.uSun.value.y=sunV.y*.5+.5;
  const edge=on?Math.max(0,1-Math.max(Math.abs(sunV.x),Math.abs(sunV.y))/1.4):0;
  uniforms.uSunVis.value+=(edge*strength-uniforms.uSunVis.value)*.15;
  if(color){uniforms.uSunColor.value.x=color.r;uniforms.uSunColor.value.y=color.g;uniforms.uSunColor.value.z=color.b}
 }
 function pulse(amount=1,color){uniforms.uPulse.value=Math.min(1,uniforms.uPulse.value+amount);if(color!=null){const c=uniforms.uPulseColor.value;c.x=(color>>16&255)/255;c.y=(color>>8&255)/255;c.z=(color&255)/255}}
 function setEnabled(v){active=!!v;return active}
 function dispose(){for(const t of [scene0,bloomA,bloomB])t?.dispose();for(const m of [bright,blur,composite])m.dispose();quad.geometry.dispose()}
 return {draw,resize,setEnabled,setSun,pulse,dispose,profile:'hifi',get enabled(){return active},get dimensions(){return {width:size.x,height:size.y}},get stats(){return {...sceneStats}},get frames(){return frame}};
}
