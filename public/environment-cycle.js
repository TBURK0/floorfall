// OUTSIDE THE WALL — original day/night + weather system for the city.
// Same general approach many browser/Roblox-style games use: a single clock
// drives sun angle/colour, sky + fog colour/density, ambient light and
// exposure; weather presets blend on top; cheap camera-following particles
// sell rain. Neon-noir palette: teal/magenta night haze, sodium-orange smog.
// URL overrides: ?time=0..24  ?weather=clear|overcast|rain|smog|snow  ?daylen=seconds
const WEATHER={
 clear:   {fogNear:1.00,fogFar:1.00,fogTint:[0,0,0],     sun:1.00,sky:1.00,rain:0, snow:0, exposure:1.00},
 overcast:{fogNear:.70, fogFar:.70, fogTint:[.02,.03,.04],sun:.35, sky:.85, rain:0, snow:0, exposure:.95},
 rain:    {fogNear:.45, fogFar:.50, fogTint:[.00,.03,.06],sun:.18, sky:.70, rain:1, snow:0, exposure:.92},
 smog:    {fogNear:.25, fogFar:.38, fogTint:[.10,.06,.00],sun:.45, sky:.80, rain:0, snow:0, exposure:1.02},
 snow:    {fogNear:.40, fogFar:.55, fogTint:[.10,.12,.14],sun:.55, sky:1.05,rain:0, snow:1, exposure:1.05}
};
const KEYS=[ // hour, sky/fog colour, sun colour, sun intensity, hemisphere intensity, exposure
 [0, [.035,.04,.09], [.45,.55,1.0], .18,.45,1.35],
 [5, [.08,.06,.14], [.70,.55,.9],  .25,.55,1.30],
 [6.5,[.55,.38,.40],[1.0,.62,.40],1.10,.90,1.22],
 [9, [.48,.56,.62], [1.0,.90,.75],2.00,1.25,1.20],
 [15,[.47,.55,.60], [1.0,.88,.72],2.05,1.28,1.20],
 [18.5,[.50,.38,.32],[1.0,.58,.36],1.00,.85,1.24],
 [20,[.11,.10,.13], [.62,.58,.70],.30,.55,1.32],
 [24,[.035,.04,.09],[.45,.55,1.0],.18,.45,1.35]
];
const lerp=(a,b,t)=>a+(b-a)*t;
function sample(h){for(let i=0;i<KEYS.length-1;i++){const a=KEYS[i],b=KEYS[i+1];if(h<=b[0]){const t=(h-a[0])/(b[0]-a[0]),s=t*t*(3-2*t);return {sky:a[1].map((v,j)=>lerp(v,b[1][j],s)),sun:a[2].map((v,j)=>lerp(v,b[2][j],s)),sunI:lerp(a[3],b[3],s),hemi:lerp(a[4],b[4],s),exp:lerp(a[5],b[5],s)}}}return sample(0)}

export function createEnvironmentCycle({THREE,scene,renderer,camera,sun,hemi,retro}){
 const q=new URLSearchParams(location.search);
 let hour=q.has('time')?Math.max(0,Math.min(24,Number(q.get('time'))||0)):9.5;
 const dayLength=Math.max(30,Number(q.get('daylen'))||1200); // real seconds per game day
 const fixedWeather=WEATHER[q.get('weather')]?q.get('weather'):null;
 let weather=fixedWeather||'clear',nextWeatherAt=90+Math.random()*120;
 const cur={...WEATHER[weather],fogTint:[...WEATHER[weather].fogTint]};
 const base={near:scene.fog?.near??60,far:scene.fog?.far??240};
 const bg=scene.background?.isColor?scene.background:(scene.background=new THREE.Color());
 // Rain: line segments in a box that follows the camera.
 const N=1400,box=36,pos=new Float32Array(N*6),seed=new Float32Array(N*3);
 for(let i=0;i<N;i++){seed[i*3]=(Math.random()-.5)*box;seed[i*3+1]=Math.random()*box;seed[i*3+2]=(Math.random()-.5)*box}
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(pos,3));
 const rainMat=new THREE.LineBasicMaterial({color:0x9fc4d8,transparent:true,opacity:0,depthWrite:false,fog:true});
 const rain=new THREE.LineSegments(geo,rainMat);rain.frustumCulled=false;rain.renderOrder=5;scene.add(rain);
 let rainT=0,elapsed=0;
 // Snow: soft drifting sprite flakes in a camera-following box.
 const SN=1800,sbox=30,spos=new Float32Array(SN*3),sseed=new Float32Array(SN*4);
 for(let i=0;i<SN;i++){sseed[i*4]=(Math.random()-.5)*sbox;sseed[i*4+1]=Math.random()*sbox;sseed[i*4+2]=(Math.random()-.5)*sbox;sseed[i*4+3]=Math.random()*6.28}
 const sgeo=new THREE.BufferGeometry();sgeo.setAttribute('position',new THREE.BufferAttribute(spos,3));
 const flake=(()=>{const c=document.createElement('canvas');c.width=c.height=32;const g=c.getContext('2d'),r=g.createRadialGradient(16,16,0,16,16,15);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.4,'rgba(255,255,255,.6)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,32,32);return new THREE.CanvasTexture(c)})();
 const snowMat=new THREE.PointsMaterial({map:flake,size:.09,transparent:true,opacity:0,depthWrite:false,fog:true,color:0xf2f6fa});
 const snow=new THREE.Points(sgeo,snowMat);snow.frustumCulled=false;snow.renderOrder=5;scene.add(snow);
 // Procedural ambience (no audio files): rain hiss, wind, low city drone.
 // Starts on first user gesture (browser autoplay rules). ?audio=0 disables.
 let audio=null;
 function startAudio(){if(audio||q.get('audio')==='0')return;try{const ctx=new (window.AudioContext||window.webkitAudioContext)();const len=ctx.sampleRate*2,buf=ctx.createBuffer(1,len,ctx.sampleRate),d=buf.getChannelData(0);let b=0;for(let i=0;i<len;i++){const w=Math.random()*2-1;b=.98*b+.02*w;d[i]=w*.6+b*2}
  const src=()=>{const s=ctx.createBufferSource();s.buffer=buf;s.loop=true;s.start();return s};
  const rainF=ctx.createBiquadFilter();rainF.type='highpass';rainF.frequency.value=900;const rainG=ctx.createGain();rainG.gain.value=0;src().connect(rainF).connect(rainG).connect(ctx.destination);
  const windF=ctx.createBiquadFilter();windF.type='lowpass';windF.frequency.value=380;const windG=ctx.createGain();windG.gain.value=.04;src().connect(windF).connect(windG).connect(ctx.destination);
  const hum=ctx.createOscillator(),humG=ctx.createGain();hum.frequency.value=52;hum.type='sawtooth';const humF=ctx.createBiquadFilter();humF.type='lowpass';humF.frequency.value=140;humG.gain.value=.012;hum.connect(humF).connect(humG).connect(ctx.destination);hum.start();
  audio={ctx,rainG,windG,windF,humG}}catch{}}
 for(const ev of ['pointerdown','keydown'])addEventListener(ev,startAudio,{once:true});
 function pick(){const r=Math.random();return r<.40?'clear':r<.62?'overcast':r<.84?'rain':'smog'}
 // Image-based lighting from CC0 Poly Haven HDRIs (assets/cc0-hdri): every
 // PBR surface gets real captured street light/reflections. The environment
 // is chosen by time of day + weather and its intensity follows the sun.
 // ?hdri=0 disables.
 const envCache=new Map();let envKey='',envLoading=false,pmrem=null;
 function envFor(){const night=hour<5.5||hour>20.5,dusk=!night&&(hour<7.5||hour>17.5);
  return night?'cobblestone_street_night':dusk?'sunset_jhbcentral':(weather==='clear'?'urban_street_01':'potsdamer_platz')}
 async function loadEnv(key){if(envCache.has(key))return envCache.get(key);envLoading=true;
  try{const {HDRLoader}=await import('./vendor/loaders/HDRLoader.js');const tex=await new HDRLoader().loadAsync('./assets/cc0-hdri/'+key+'_1k.hdr');
   pmrem??=new THREE.PMREMGenerator(renderer);const rt=pmrem.fromEquirectangular(tex);tex.dispose();envCache.set(key,rt.texture);return rt.texture}
  finally{envLoading=false}}
 function updateEnv(){if(q.get('hdri')==='0'||envLoading)return;const key=envFor();if(key===envKey)return;
  loadEnv(key).then(t=>{envKey=key;scene.environment=t}).catch(()=>{})}
 function update(dt){
  updateEnv();
  dt=Math.min(dt,.1);elapsed+=dt;
  hour=(hour+dt*24/dayLength)%24;
  if(!fixedWeather&&elapsed>nextWeatherAt){weather=pick();nextWeatherAt=elapsed+120+Math.random()*180}
  const w=WEATHER[weather],k=1-Math.exp(-dt/6); // ~6s weather blend
  for(const key of ['fogNear','fogFar','sun','sky','rain','snow','exposure'])cur[key]=lerp(cur[key],w[key],k);
  cur.fogTint=cur.fogTint.map((v,i)=>lerp(v,w.fogTint[i],k));
  const s=sample(hour);
  // Wet/smoggy cities read brighter at night from neon bounce.
  const night=1-Math.min(1,s.sunI/1.2);
  const col=s.sky.map((v,i)=>Math.min(1,v*(.8+.2*cur.sky)+cur.fogTint[i]+night*[.012,.01,.018][i]*(cur.rain+.3)));
  bg.setRGB(col[0],col[1],col[2]);
  if(scene.fog){scene.fog.color.copy(bg);scene.fog.near=base.near*cur.fogNear*(1-night*.25);scene.fog.far=base.far*cur.fogFar*(1-night*.2)}
  // Sun arc (moonlight at night stays on the opposite side, dim and blue).
  const ang=(hour-6)/24*Math.PI*2,up=Math.sin(ang);
  const dir=up>-.05?[Math.cos(ang),Math.max(.15,up),.35]:[-Math.cos(ang),Math.max(.25,-up),-.35];
  if(sun){const t=sun.target?.position||new THREE.Vector3();sun.position.set(t.x+dir[0]*55,t.y+dir[1]*55,t.z+dir[2]*55);sun.color.setRGB(...s.sun);sun.intensity=s.sunI*cur.sun}
  if(scene.environment){const day=Math.min(1,s.sunI/1.6);scene.environmentIntensity=(.18+.55*day)*(.75+.25*cur.sky)}
  if(hemi){hemi.intensity=s.hemi*cur.sky;hemi.color.setRGB(Math.min(1,col[0]+.35),Math.min(1,col[1]+.38),Math.min(1,col[2]+.42))}
  if(renderer.toneMapping!==THREE.NoToneMapping)renderer.toneMappingExposure=s.exp*cur.exposure;
  if(audio){const t=audio.ctx.currentTime;audio.rainG.gain.setTargetAtTime(.10*cur.rain,t,.5);audio.windG.gain.setTargetAtTime(.03+.03*Math.sin(elapsed*.13)**2+(weather==='smog'?.02:0),t,1);audio.windF.frequency.setTargetAtTime(300+160*Math.sin(elapsed*.21),t,1);audio.humG.gain.setTargetAtTime(.008+.008*night,t,2)}
  // Rain particles.
  snowMat.opacity=.9*cur.snow;snow.visible=cur.snow>.02;
  if(snow.visible){const c=camera.position;for(let i=0;i<SN;i++){const ph=sseed[i*4+3];let y=sseed[i*4+1]-elapsed*1.3;y=((y%sbox)+sbox)%sbox+c.y-sbox*.35;
   spos[i*3]=c.x+sseed[i*4]+Math.sin(elapsed*.7+ph)*.6;spos[i*3+1]=y;spos[i*3+2]=c.z+sseed[i*4+2]+Math.cos(elapsed*.5+ph)*.5}
   sgeo.attributes.position.needsUpdate=true}
  rainMat.opacity=.42*cur.rain;rain.visible=cur.rain>.02;
  if(rain.visible){rainT+=dt;const c=camera.position,fall=26,len=.55;
   for(let i=0;i<N;i++){const x=c.x+seed[i*3]-dt*2,z=c.z+seed[i*3+2];let y=seed[i*3+1]-rainT*fall;y=((y%box)+box)%box+c.y-box*.4;
    pos[i*6]=x;pos[i*6+1]=y;pos[i*6+2]=z;pos[i*6+3]=x+.06;pos[i*6+4]=y+len;pos[i*6+5]=z}
   geo.attributes.position.needsUpdate=true}
 }
 function wetness(){return Math.min(1,cur.rain*1.2+(weather==='overcast'?.15:0))}
 function setWeather(name){if(WEATHER[name])weather=name}
 function setHour(h){hour=((Number(h)||0)%24+24)%24}
 return {update,get wetness(){return wetness()},setWeather,setHour,get hour(){return hour},get weather(){return weather},weathers:Object.keys(WEATHER)};
}
