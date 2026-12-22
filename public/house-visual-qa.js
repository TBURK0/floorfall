// Reference house visual QA tools: all shots are rendered by the actual Three.js
// game camera. This is not an AI illustration, fake screenshot or concept art.
// Save PNGs using an immediate synchronous render+canvas readback.
const PRESETS={
 day:{label:'OVERCAST DAY',sun:2.08,sunColor:0xffe3bd,sky:1.25,skyColor:0xc9d6d7,ground:0x54605c,exposure:1.28,background:0x71818b,fog:0x6a7c84},
 dusk:{label:'GOLDEN DUSK',sun:1.35,sunColor:0xffbd84,sky:.88,skyColor:0xd9b6a1,ground:0x454b4c,exposure:1.34,background:0x605861,fog:0x655d63},
 night:{label:'BLUE NIGHT',sun:.23,sunColor:0x91b2cf,sky:.46,skyColor:0x7c9fb7,ground:0x202d34,exposure:1.63,background:0x1b303d,fog:0x253744}
};
export function createHouseVisualQA({THREE,renderer,scene,camera,sun,player,canvas,getWorld,$,renderFrame=null,onExit=()=>{}}){
 const panel=$('house-qa-panel'),readout=$('house-qa-readout'),capture=$('house-qa-capture');
 const sky=scene.children.find(o=>o.isHemisphereLight);
 let active=false,shot='street',time='day',lastRender=null;
 const allowed=new Set(['street','front','living','kitchen','upstairs','cellar','roof']);
 const activeButtons=()=>{
  for(const el of panel.querySelectorAll('[data-view]'))el.classList.toggle('selected',el.dataset.view===shot);
  for(const el of panel.querySelectorAll('[data-light]'))el.classList.toggle('selected',el.dataset.light===time);
 };
 function light(name){
  if(!PRESETS[name])return false;
  time=name;
  const p=PRESETS[name];sun.intensity=p.sun;sun.color.setHex(p.sunColor);
  if(sky){sky.intensity=p.sky;sky.color.setHex(p.skyColor);sky.groundColor.setHex(p.ground)}
  renderer.toneMappingExposure=p.exposure;
  scene.background.setHex(p.background);if(scene.fog)scene.fog.color.setHex(p.fog);
  activeButtons();updateReadout();return true;
 }
 function updateReadout(){
  const w=getWorld(),p=PRESETS[time],stats=w?.stats;
  readout.textContent=shot.toUpperCase().replaceAll('_',' ')+' · '+p.label+
   (stats?' · '+stats.activeInteriors+' INTERIORS · '+stats.loadedNear+' ACTIVE CHUNKS':'');
 }
 function setShot(name){
  if(!allowed.has(name))return false;
  const w=getWorld();if(!w||!w.referenceView(name))return false;
  shot=name;
  if(!active)open();
  activeButtons();updateReadout();return true;
 }
 function open(){
  const w=getWorld();if(!w)return false;
  if(!active){
   w.visitReferenceHouse();
   active=true;panel.hidden=false;document.body.classList.add('house-quality-active');
   if(document.pointerLockElement===canvas)document.exitPointerLock();
   player.vel.set(0,0,0);light(time);
  }
  activeButtons();updateReadout();return true;
 }
 function close(){
  if(!active)return;
  active=false;panel.hidden=true;document.body.classList.remove('house-quality-active');
  light('day');onExit();
 }
 function toggle(){return active?(close(),false):open()}
 function frame(){
  if(!active)return false;
  const w=getWorld(),view=w?.referenceView(shot);if(!view)return false;
  camera.position.set(view.eye.x,view.eye.y,view.eye.z);
  camera.lookAt(view.target.x,view.target.y,view.target.z);
  // Keep high-resolution sun shadows centered on the photographed building.
  sun.position.set(view.target.x-36,view.target.y+59,view.target.z+26);
  sun.target.position.set(view.target.x,view.target.y,view.target.z);
  sun.target.updateMatrixWorld();
  lastRender={shot,time,seed:w.seed,position:view.eye,target:view.target};
  return true;
 }
 function image(){
  if(!active&&!open())throw Error('The visual studio is not ready');
  frame();if(renderFrame)renderFrame(scene,camera);else renderer.render(scene,camera);
  return renderer.domElement.toDataURL('image/png');
 }
 function save(){
  try{
   const data=image(),w=getWorld(),link=document.createElement('a');
   link.href=data;link.download='outside-the-wall-house-'+w.seed+'-'+shot+'-'+time+'.png';
   document.body.appendChild(link);link.click();link.remove();
   readout.textContent='PNG CAPTURED · '+shot.toUpperCase()+' · '+time.toUpperCase();
  }catch(e){readout.textContent='CAPTURE FAILED · '+e.message;console.error(e)}
 }
 for(const element of panel.querySelectorAll('[data-view]'))element.addEventListener('click',()=>setShot(element.dataset.view));
 for(const element of panel.querySelectorAll('[data-light]'))element.addEventListener('click',()=>light(element.dataset.light));
 capture.addEventListener('click',save);
 $('house-qa-exit').addEventListener('click',close);
 $('house-qa-open').addEventListener('click',toggle);
 // A small read-only inspector API makes browser screenshot automation possible
 // without introducing teleport/health functions into the real game protocol.
 const api={
  get ready(){return !!getWorld()},
  get active(){return active},
  get shot(){return shot},
  get lighting(){return time},
  get renderInfo(){return {calls:renderer.info.render.calls,triangles:renderer.info.render.triangles}},
  open,close,toggle,setShot,setLighting:light,frame,capture:image,save,get lastRender(){return lastRender}
 };
 if(typeof window!=='undefined')window.__OTW_HOUSE_VISUAL_QA__=api;
 return api;
}
