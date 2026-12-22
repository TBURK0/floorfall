// OUTSIDE THE WALL — original late-PS1 / early-PS2 survival-horror render style.
// Renders the real Three.js scene at a deliberately small internal resolution,
// then nearest-neighbor expands it with ordered dithering, tonal quantization,
// warm/cold analog grade and tiny vignette. No commercial textures are copied.
// Physics, streamed meshes and camera positions are completely unchanged.
export function createRetroRenderer(THREE,renderer,{enabled=true,height=288,profile='ps1'}={}){
 const ps2=profile==='ps2';
 const quadScene=new THREE.Scene();
 const quadCamera=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
 const outputSize=new THREE.Vector2(1,1);
 const resolution=new THREE.Vector2(480,288);
 const uniforms={
  tSource:{value:null},
  uResolution:{value:resolution},
  uStrength:{value:ps2?.12:1},
  uLevels:{value:ps2?128:22},
  uPixelSnap:{value:ps2?0:1},
  uSaturation:{value:ps2?.92:.76},
  uTime:{value:0},
  uPolish:{value:ps2?1:0},
  uPulse:{value:0},
  uPulseColor:{value:{x:.75,y:.08,z:.05,isVector3:true}}
 };
 const shader=new THREE.ShaderMaterial({
  uniforms,depthTest:false,depthWrite:false,transparent:false,
  vertexShader:`
   varying vec2 vUv;
   void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}
  `,
  fragmentShader:`
   precision highp float;
   uniform sampler2D tSource;
   uniform vec2 uResolution;
   uniform float uStrength;
   uniform float uLevels;
   uniform float uPixelSnap;
   uniform float uSaturation;
   uniform float uTime;
   uniform float uPolish;
   uniform float uPulse;
   uniform vec3 uPulseColor;
   varying vec2 vUv;
   float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   vec3 bright(vec2 uv){vec3 c=texture2D(tSource,uv).rgb;return max(c-.62,0.)*1.6;}
   float bayer(vec2 p){
    p=mod(floor(p),4.0);
    // Classic 4x4 ordered dither, normalized to [0,1).
    float idx=p.x+p.y*4.0;
    if(idx<.5)return 0./16.;
    if(idx<1.5)return 8./16.;
    if(idx<2.5)return 2./16.;
    if(idx<3.5)return 10./16.;
    if(idx<4.5)return 12./16.;
    if(idx<5.5)return 4./16.;
    if(idx<6.5)return 14./16.;
    if(idx<7.5)return 6./16.;
    if(idx<8.5)return 3./16.;
    if(idx<9.5)return 11./16.;
    if(idx<10.5)return 1./16.;
    if(idx<11.5)return 9./16.;
    if(idx<12.5)return 15./16.;
    if(idx<13.5)return 7./16.;
    if(idx<14.5)return 13./16.;
    return 5./16.;
   }
   void main(){
    vec2 pixel=floor(vUv*uResolution);
    vec2 uv=mix(vUv,(pixel+.5)/uResolution,uPixelSnap);
    vec3 col=texture2D(tSource,uv).rgb;
    if(uPolish>0.){
     // Damage pulse: slight RGB split toward the edges.
     vec2 q0=vUv-.5;vec2 ca=q0*(.0025+uPulse*.012);
     col.r=texture2D(tSource,uv+ca).r;col.b=texture2D(tSource,uv-ca).b;
     // Cheap glow: bright neighbours bleed into lamps, muzzle flashes, signage.
     vec2 px=1./uResolution;vec3 g=vec3(0.);
     g+=bright(uv+vec2(3.,0.)*px)+bright(uv-vec2(3.,0.)*px)+bright(uv+vec2(0.,3.)*px)+bright(uv-vec2(0.,3.)*px);
     g+=(bright(uv+vec2(6.,6.)*px)+bright(uv-vec2(6.,6.)*px)+bright(uv+vec2(6.,-6.)*px)+bright(uv-vec2(6.,-6.)*px))*.6;
     col+=g*vec3(1.,.86,.68)*.16;
     // Gentle filmic contrast + split tone: warm highlights, cool teal shadows.
     float l=dot(col,vec3(.2126,.7152,.0722));
     col=mix(col,col*col*(3.-2.*col),.28);
     col+=mix(vec3(-.012,.004,.022),vec3(.022,.008,-.018),smoothstep(.15,.75,l));
    }
    // Color-biased PS-era film stock: subdued red/brown and green-grey
    // lighting, constrained highlights and colder blue shadows.
    float lum=dot(col,vec3(.299,.587,.114));
    col=mix(vec3(lum),col,uSaturation);
    col=pow(max(col,0.),vec3(.96,1.02,1.06));
    col*=vec3(1.025,1.005,.965);
    float d=bayer(pixel)-.5;
    col=clamp(col+(d/21.)*uStrength,0.,1.);
    col=floor(col*uLevels+.5)/uLevels;
    // Avoid geometric 'black hole' vignette while keeping horror focus.
    vec2 q=vUv-.5;
    float edge=clamp(dot(q,q)*.38,0.,.14);
    col*=1.-edge;
    if(uPolish>0.){
     float v=smoothstep(.85,.18,length(q*vec2(1.15,1.)));
     col*=mix(.80,1.,v);
     col=mix(col,uPulseColor,uPulse*(1.-v)*.55);
     col+=(hash(pixel+fract(uTime)*91.)-.5)*.022;
     col=clamp(col,0.,1.);
    }
    gl_FragColor=vec4(col,1.);
   }
  `
 });
 const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),shader);
 quadScene.add(quad);
 let target=null,active=!!enabled,frame=0;
 let sceneStats={calls:0,triangles:0,postprocessCalls:0};
 function resize(w=innerWidth,h=innerHeight){
  const aspect=Math.max(.4,w/Math.max(1,h));
  const internalH=height,internalW=Math.round(internalH*aspect);
  resolution.set(internalW,internalH);
  outputSize.set(w,h);
  if(target)target.dispose();
  target=new THREE.WebGLRenderTarget(internalW,internalH,{
   minFilter:ps2?THREE.LinearFilter:THREE.NearestFilter,magFilter:ps2?THREE.LinearFilter:THREE.NearestFilter,
   format:THREE.RGBAFormat,depthBuffer:true,stencilBuffer:false
  });
  target.texture.colorSpace=THREE.SRGBColorSpace;
  if(ps2)target.samples=4;
  uniforms.tSource.value=target.texture;
 }
 function draw(scene,camera){
  if(!active){
   renderer.render(scene,camera);
   sceneStats={calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,postprocessCalls:0};
   return;
  }
  if(!target)resize();
  frame++;
  uniforms.uTime.value=performance.now()*.001;
  uniforms.uPulse.value*=.9;if(uniforms.uPulse.value<.002)uniforms.uPulse.value=0;
  const beforeTone=renderer.toneMapping;
  const beforeExposure=renderer.toneMappingExposure;
  // The first pass still receives scene lights/fog and physically authored
  // geometry. Only the final copy quantizes the actual rendered colors.
  renderer.setRenderTarget(target);
  renderer.clear();
  renderer.render(scene,camera);
  const sourceCalls=renderer.info.render.calls,sourceTriangles=renderer.info.render.triangles;
  renderer.setRenderTarget(null);
  renderer.toneMapping=THREE.NoToneMapping;
  renderer.toneMappingExposure=1;
  renderer.render(quadScene,quadCamera);
  sceneStats={calls:sourceCalls,triangles:sourceTriangles,postprocessCalls:renderer.info.render.calls};
  renderer.toneMapping=beforeTone;
  renderer.toneMappingExposure=beforeExposure;
 }
 function setEnabled(value){active=!!value;return active}
 // Screen-edge flash for damage (red) / heals etc. Decays each frame.
 function pulse(amount=1,color){uniforms.uPulse.value=Math.min(1,uniforms.uPulse.value+amount);if(color!=null){const c=uniforms.uPulseColor.value;c.x=(color>>16&255)/255;c.y=(color>>8&255)/255;c.z=(color&255)/255}}
 function dispose(){target?.dispose();shader.dispose();quad.geometry.dispose()}
 return {draw,resize,setEnabled,pulse,dispose,get enabled(){return active},get dimensions(){return {width:resolution.x,height:resolution.y}},get stats(){return {...sceneStats}},get frames(){return frame}};
}
