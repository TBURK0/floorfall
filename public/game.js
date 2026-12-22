(()=>{'use strict';
const $=id=>document.getElementById(id),canvas=$('game'),ctx=canvas.getContext('2d',{alpha:false}),mapCanvas=document.createElement('canvas');mapCanvas.width=150;mapCanvas.height=150;$('map').append(mapCanvas);const mctx=mapCanvas.getContext('2d');let W=960,H=540,scale=1;function resize(){W=canvas.width=Math.max(640,Math.floor(innerWidth*.75));H=canvas.height=Math.max(360,Math.floor(innerHeight*.75));scale=W/2/Math.tan((window.__cameraFov||53)*Math.PI/360)}addEventListener('resize',resize);resize();
const rand=(a,b)=>a+Math.random()*(b-a),dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));let seed=17;function rnd(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
let buildings=[],cores=[],enemies=[],others=new Map(),player,elapsed=0,ring=106,grid=105,beacon={x:0,z:0},outbreak=false,won=false,lost=false,ws=null,myId='',room='',lastSend=0,keys={},last=performance.now(),toastEnd=0,damageCooldown=0,mouseDown=false;
function toast(s){$('toast').textContent=s;$('toast').style.opacity='1';toastEnd=performance.now()+3300}
function createWorld(){cameraPitch=cameraSettings.startPitch*Math.PI/180;seed=17;buildings=[];cores=[{x:22,z:69,got:false},{x:-42,z:20,got:false},{x:19,z:-26,got:false}];enemies=[];outbreak=false;won=false;lost=false;elapsed=0;ring=106;grid=105;player={x:0,z:88,y:0,vy:0,yaw:Math.PI,health:100,cores:0,slide:0,heal:2};
for(let x=-100;x<=100;x+=14)for(let z=-100;z<=100;z+=14){let r=Math.hypot(x,z);if(r<12||r>105||Math.abs(x)<8||Math.abs(z)<8||rnd()<.32)continue;let sector=r>68?0:r>37?1:2;let w=6+rnd()*5,d=6+rnd()*5,h=sector===0?3+rnd()*6:sector===1?7+rnd()*12:15+rnd()*35;buildings.push({x:x+(rnd()-.5)*3,z:z+(rnd()-.5)*3,w,d,h,sector,kind:rnd()});}
for(let i=0;i<5;i++)enemies.push({x:rand(-55,55),z:rand(-55,55),hp:3,phase:rand(0,6),type:'robot'});
$('cores').textContent='0 / 3';$('health').textContent='100';$('hint').textContent='Find 3 glowing cores, then reach the center beacon.';toast('CONTAINMENT PROTOCOL INITIATED');}
function cube(x,y,z,w,h,d,color,faces){let x0=x-w/2,x1=x+w/2,z0=z-d/2,z1=z+d/2,y0=y,y1=y+h;let pts=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];let sides=[[4,5,6,7],[0,4,7,3],[1,2,6,5],[3,7,6,2],[0,1,5,4]];for(let i=0;i<sides.length;i++){let shade=[1,.62,.78,.53,.86][i],poly=sides[i].map(j=>pts[j]);faces.push({poly,color:shadeColor(color,shade),depth:poly.reduce((s,p)=>s+depth(p),0)/4});}}
function shadeColor(rgb,f){return `rgb(${Math.round(rgb[0]*f)},${Math.round(rgb[1]*f)},${Math.round(rgb[2]*f)})`}
// Fixed chase camera: mouse Y changes view direction only, never camera position.
const cameraDefaults={distance:13,pivotHeight:2.5,startPitch:23,fov:90,mouseSensitivity:1,shoulder:1};
const cameraSettings={...cameraDefaults};
let cameraPitch=cameraSettings.startPitch*Math.PI/180,cam;
function syncCameraSettings(){
  for(const [key,value] of Object.entries(cameraSettings)){
    const input=$('cam-'+key),output=$('cam-value-'+key);
    if(input)input.value=value;
    if(output)output.textContent=Number(value).toFixed(key==='pivotHeight'||key==='mouseSensitivity'||key==='shoulder'?2:0)+(key==='startPitch'||key==='fov'?'°':'');
  }
  $('camera-report').value=JSON.stringify({build:'PLAYTEST 05 — FIXED CHASE CAMERA',...cameraSettings,currentPitchDegrees:+(cameraPitch*180/Math.PI).toFixed(1)},null,2);
}
for(const key of Object.keys(cameraSettings)){
  $('cam-'+key).addEventListener('input',event=>{
    cameraSettings[key]=Number(event.target.value);
    if(key==='startPitch')cameraPitch=cameraSettings.startPitch*Math.PI/180;
    if(key==='fov'){window.__cameraFov=cameraSettings.fov;resize();}
    syncCameraSettings();
  });
}
$('camera-toggle').onclick=()=>{
  const panel=$('camera-panel'),opening=panel.hidden;
  panel.hidden=!opening;
  if(opening&&document.pointerLockElement)document.exitPointerLock();
};
$('camera-close').onclick=()=>$('camera-panel').hidden=true;
$('camera-reset').onclick=()=>{Object.assign(cameraSettings,cameraDefaults);cameraPitch=cameraSettings.startPitch*Math.PI/180;window.__cameraFov=cameraSettings.fov;resize();syncCameraSettings()};
$('camera-copy').onclick=async()=>{
  const report=$('camera-report').value;
  try{await navigator.clipboard.writeText(report);$('camera-copy').textContent='COPIED!'}
  catch{$('camera-report').focus();$('camera-report').select();$('camera-copy').textContent='SELECTED — CTRL+C'}
  setTimeout(()=>$('camera-copy').textContent='COPY SETTINGS',1600);
};
syncCameraSettings();
function depth(p){let dx=p[0]-cam.x,dz=p[2]-cam.z,dy=p[1]-cam.y;return (dx*cam.fx+dz*cam.fz)*cam.cp-dy*cam.sp}
function project(p){let dx=p[0]-cam.x,dz=p[2]-cam.z,dy=p[1]-cam.y,horizontal=dx*cam.fx+dz*cam.fz;let forward=horizontal*cam.cp-dy*cam.sp;if(forward<.35)return null;let side=dx*cam.rx+dz*cam.rz,up=horizontal*cam.sp+dy*cam.cp;return [W/2+side*scale/forward,H*.53-up*scale/forward]}
function face(poly,color,alpha=1){let points=poly.map(project);if(points.some(p=>!p))return;ctx.globalAlpha=alpha;ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(...points[0]);for(let i=1;i<points.length;i++)ctx.lineTo(...points[i]);ctx.closePath();ctx.fill();ctx.globalAlpha=1}
function line3(a,b,color,width=1){let A=project(a),B=project(b);if(!A||!B)return;ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(...A);ctx.lineTo(...B);ctx.stroke()}
function render(){let f=[Math.sin(player.yaw),Math.cos(player.y)],fixedPitch=cameraSettings.startPitch*Math.PI/180,cp=Math.cos(cameraPitch),sp=Math.sin(cameraPitch),orbitCp=Math.cos(fixedPitch),orbitSp=Math.sin(fixedPitch),pivotY=player.y+cameraSettings.pivotHeight,shoulder=cameraSettings.shoulder;cam={x:player.x-f[0]*cameraSettings.distance*orbitCp+f[1]*shoulder,y:pivotY+cameraSettings.distance*orbitSp,z:player.z-f[1]*cameraSettings.distance*orbitCp-f[0]*shoulder,fx:f[0],fz:f[1],rx:f[1],rz:-f[0],cp,sp};ctx.fillStyle='#17252e';ctx.fillRect(0,0,W,H);let grad=ctx.createLinearGradient(0,0,0,H);grad.addColorStop(0,'#15202a');grad.addColorStop(.6,'#687071');grad.addColorStop(1,'#343b37');ctx.fillStyle=grad;ctx.fillRect(0,0,W,H);
// Mothership silhouettes drift visibly over the skyline.
for(let i=0;i<6;i++){let a=i*Math.PI/3+elapsed*.008,r=ring+18,x=Math.cos(a)*r,z=Math.sin(a)*r;let pos=project([x,62,z]);if(pos){let size=clamp(scale/(depth([x,62,z]))*18,8,220);ctx.fillStyle='#222932';ctx.beginPath();ctx.ellipse(pos[0],pos[1],size*1.9,size*.25,0,0,Math.PI*2);ctx.fill();ctx.fillStyle='#dc695e';ctx.fillRect(pos[0]-size*.8,pos[1],size*1.6,2)}}
let faces=[];faces.push({poly:[[-130,-.3,-130],[130,-.3,-130],[130,-.3,130],[-130,-.3,130]],color:'#3e4540',depth:200});for(let i=-110;i<=110;i+=14){line3([i,.02,-110],[i,.02,110],'#454c47',1);line3([-110,.02,i],[110,.02,i],'#454c47',1)}
for(let b of buildings){if(Math.hypot(b.x-player.x,b.z-player.z)>115)continue;let colors=b.sector===0?[[92,91,81],[105,92,79],[75,86,82]]:b.sector===1?[[91,86,74],[82,89,87],[101,91,71]]:[[73,82,95],[83,82,95],[64,80,88]];cube(b.x,0,b.z,b.w,b.h,b.d,colors[Math.floor(b.kind*3)],faces);if(b.sector===2){cube(b.x,b.h,b.z,b.w*.8,1,b.d*.8,[38,50,55],faces)}}
for(let c of cores)if(!c.got)cube(c.x,1+Math.sin(elapsed*3)*.35,c.z,1.3,2.3,1.3,[71,210,188],faces);
cube(0,0,0,9,3,9,[103,90,70],faces);cube(0,3,0,3,16,3,[73,151,142],faces);
cube(-36,0,36,15,8,13,[109,60,60],faces);
for(let e of enemies)if(e.hp>0)cube(e.x,0,e.z,1.5,e.type==='infected'?2.3:3,1.5,e.type==='infected'?[135,175,91]:[190,76,69],faces);
for(let o of others.values())cube(o.x,0,o.z,1.6,3,1.5,[95,154,220],faces);
// third-person avatar always drawn into the same world
cube(player.x,player.y,player.z,1.25,2.7,1,[210,177,119],faces);cube(player.x,player.y+2.7,player.z,1,1,1,[80,109,104],faces);
faces.sort((a,b)=>b.depth-a.depth);for(let item of faces){if(item.depth<.3)continue;face(item.poly,item.color)}
// glowing world markers, grid boundary
for(let c of cores)if(!c.got){let p=project([c.x,5,c.z]);if(p){ctx.fillStyle='#8dffde';ctx.font='bold 15px monospace';ctx.fillText('◆ CORE',p[0]-25,p[1]);}}
let bp=project([0,23,0]);if(bp){ctx.fillStyle='#e4c48a';ctx.font='bold 16px monospace';ctx.fillText('⌁ CAPITOL BEACON',bp[0]-70,bp[1])}
let wp=project([-36,13,36]);if(wp&&!outbreak){ctx.fillStyle='#e88376';ctx.font='bold 14px monospace';ctx.fillText('! QUARANTINE',wp[0]-55,wp[1])}
for(let a=0;a<Math.PI*2;a+=.08){let b=a+.08;line3([Math.cos(a)*grid,.2,Math.sin(a)*grid],[Math.cos(b)*grid,.2,Math.sin(b)*grid],'#e9796d',2)}
ctx.fillStyle='#080e15';ctx.fillRect(0,H-1,W,1);drawMap();}
function drawMap(){let w=150;mctx.clearRect(0,0,w,w);mctx.fillStyle='#16252a';mctx.fillRect(0,0,w,w);let cv=(x,z)=>[75+x*.64,75+z*.64];for(let r of [106,68,37,12]){mctx.beginPath();mctx.arc(75,75,r*.64,0,7);mctx.strokeStyle=r===106?'#b8695e':'#536d6d';mctx.lineWidth=1;mctx.stroke()}mctx.beginPath();mctx.arc(75,75,grid*.64,0,7);mctx.strokeStyle='#e36b5e';mctx.lineWidth=2;mctx.stroke();for(let c of cores)if(!c.got){let p=cv(c.x,c.z);mctx.fillStyle='#6ef3d2';mctx.fillRect(p[0]-2,p[1]-2,4,4)}for(let o of others.values()){let p=cv(o.x,o.z);mctx.fillStyle='#7eaaff';mctx.fillRect(p[0]-2,p[1]-2,4,4)}let p=cv(player.x,player.z);mctx.fillStyle='#fff3bf';mctx.beginPath();mctx.arc(...p,3,0,7);mctx.fill();mctx.fillStyle='#e8bc82';mctx.fillRect(73,73,4,4)}
function hurt(amount){if(damageCooldown>0||lost||won)return;player.health=clamp(player.health-amount,0,100);damageCooldown=.65;if(player.health<=0){lost=true;toast('YOU WERE CAPTURED — PRESS R TO RESTART')}}
function tick(dt){if(!player||lost||won)return;elapsed+=dt;damageCooldown-=dt;ring=Math.max(15,106-elapsed*.27);grid=Math.max(12,ring-4);let speed=keys.ShiftLeft||keys.ShiftRight?15:10;if(keys.ControlLeft||keys.ControlRight){player.slide=Math.max(player.slide,.35);speed=19}player.slide=Math.max(0,player.slide-dt);if(player.slide>0)speed=19;
if(keys.ArrowLeft)player.yaw-=dt*2.5;if(keys.ArrowRight)player.yaw+=dt*2.5;let fx=Math.sin(player.yaw),fz=Math.cos(player.yaw),rx=fz,rz=-fx;let forward=(keys.KeyW?1:0)-(keys.KeyS?1:0),side=(keys.KeyD?1:0)-(keys.KeyA?1:0),length=Math.hypot(forward,side)||1;let nx=player.x+(fx*forward+rx*side)/length*speed*dt,nz=player.z+(fz*forward+rz*side)/length*speed*dt;
let collide=buildings.some(b=>Math.abs(nx-b.x)<b.w/2+.8&&Math.abs(nz-b.z)<b.d/2+.8)||Math.abs(nx)<5&&Math.abs(nz)<5||Math.abs(nx+36)<8&&Math.abs(nz-36)<7;if(!collide){player.x=nx;player.z=nz}else{if(!buildings.some(b=>Math.abs(nx-b.x)<b.w/2+.8&&Math.abs(player.z-b.z)<b.d/2+.8)){player.x=nx}if(!buildings.some(b=>Math.abs(player.x-b.x)<b.w/2+.8&&Math.abs(nz-b.z)<b.d/2+.8)){player.z=nz}}
if(keys.Space&&player.y<=0.01)player.vy=9;player.vy-=25*dt;player.y=Math.max(0,player.y+player.vy*dt);if(player.y===0)player.vy=0;
if(Math.hypot(player.x,player.z)>grid)hurt(8);
for(let e of enemies){if(e.hp<=0)continue;let d=dist(e,player);if(d<26){e.x+=(player.x-e.x)/Math.max(d,.1)*dt*(e.type==='infected'?4.7:3.5);e.z+=(player.z-e.z)/Math.max(d,.1)*dt*(e.type==='infected'?4.7:3.5)}if(d<2.1)hurt(e.type==='infected'?10:7)}
if(Math.random()<dt*(.06+elapsed/2500)&&enemies.filter(e=>e.hp>0).length<20){let a=Math.random()*7,r=15+Math.random()*35;enemies.push({x:player.x+Math.cos(a)*r,z:player.z+Math.sin(a)*r,hp:2,type:'robot'})}
$('health').textContent=Math.ceil(player.health);$('healthBar').style.width=player.health+'%';$('cores').textContent=player.cores+' / 3';$('ring').textContent=String(Math.min(5,Math.floor(elapsed/55)+1)).padStart(2,'0');if(performance.now()>toastEnd)$('toast').style.opacity='0';if(ws&&ws.readyState===1&&elapsed-lastSend>.06){ws.send(JSON.stringify({type:'state',x:player.x,z:player.z,yaw:player.yaw,health:player.health,slide:player.slide>0}));lastSend=elapsed}}
function interact(){if(!player||won||lost)return;for(let c of cores){if(!c.got&&dist(c,player)<5){c.got=true;player.cores++;toast('SIGNAL CORE RECOVERED ('+player.cores+'/3)');if(ws?.readyState===1)ws.send(JSON.stringify({type:'event',event:'loot'}));return}}if(Math.hypot(player.x,player.z)<11){if(player.cores===3){won=true;toast('BEACON ACTIVATED — YOU ESCAPED! PRESS R TO REPLAY');if(ws?.readyState===1)ws.send(JSON.stringify({type:'event',event:'beacon'}))}else toast('BEACON REQUIRES '+(3-player.cores)+' MORE SIGNAL CORES');return}if(Math.hypot(player.x+36,player.z-36)<14&&!outbreak){outbreak=true;for(let i=0;i<16;i++){let a=Math.random()*7;enemies.push({x:-36+Math.cos(a)*rand(3,13),z:36+Math.sin(a)*rand(3,13),hp:1,type:'infected'})}toast('HAUNT EVENT: QUARANTINE BREACH!');if(ws?.readyState===1)ws.send(JSON.stringify({type:'event',event:'outbreak'}));return}let e=enemies.find(e=>e.hp>0&&dist(e,player)<5);if(e){e.hp--;if(e.hp===0)toast('CAPITOL ROBOT DISABLED');else toast('ROBOT DAMAGED — PRESS E AGAIN');return}toast('NO INTERACTABLE OBJECT IN RANGE')}
function heal(){if(!player||lost||won)return;if(player.heal<=0)return toast('NO MEDKITS REMAINING');if(player.health>=100)return;player.heal--;player.health=Math.min(100,player.health+40);toast('MEDKIT USED — '+player.heal+' REMAINING')}
function connect(code,name){room=code;let proto=location.protocol==='https:'?'wss:':'ws:';ws=new WebSocket(proto+'//'+location.host+'/ws?room='+encodeURIComponent(code)+'&name='+encodeURIComponent(name));ws.onopen=()=>{createWorld();$('menu').style.display='none';$('hud').hidden=false;$('code').textContent=code;toast('ROOM '+code+' CONNECTED — CLICK GAME TO LOOK AROUND')};ws.onmessage=e=>{let m=JSON.parse(e.data);if(m.type==='welcome'){myId=m.id;others.clear();for(let p of m.players)others.set(p.id,{name:p.name,x:0,z:88})}else if(m.type==='join'&&m.id!==myId){others.set(m.id,{name:m.name,x:0,z:88});toast(m.name+' JOINED THE ROOM')}else if(m.type==='leave'){others.delete(m.id)}else if(m.type==='state'&&m.id!==myId){let p=others.get(m.id);if(p){p.x=m.x;p.z=m.z;p.yaw=m.yaw}}else if(m.type==='event'&&m.id!==myId){if(m.event==='outbreak'&&!outbreak){outbreak=true;for(let i=0;i<16;i++){let a=Math.random()*7;enemies.push({x:-36+Math.cos(a)*rand(3,13),z:36+Math.sin(a)*rand(3,13),hp:1,type:'infected'})}}toast('TEAM EVENT: '+m.event.toUpperCase())}$('players').textContent=(others.size+1)+' / 8'};ws.onerror=()=>{$('menuError').textContent='Connection failed. Run node server.js first.'};ws.onclose=()=>{if(!$('hud').hidden)toast('SERVER CONNECTION LOST')}}
$('create').onclick=()=>connect(Math.random().toString(36).slice(2,8).toUpperCase(),$('name').value||'REFUGEE');$('join').onclick=()=>{let code=$('roomInput').value.toUpperCase().replace(/[^A-Z0-9]/g,'');if(code.length<4)return $('menuError').textContent='Enter a valid room code.';connect(code,$('name').value||'REFUGEE')};$('leave').onclick=()=>location.reload();document.addEventListener('keydown',e=>{if(e.code==='KeyC'&&!e.repeat&&player){$('camera-toggle').click();return}if(e.target.matches('input,textarea'))return;keys[e.code]=true;if(['Space','ArrowLeft','ArrowRight'].includes(e.code))e.preventDefault();if(e.code==='KeyE'&&!e.repeat)interact();if(e.code==='KeyF'&&!e.repeat)heal();if(e.code==='KeyR'&&!e.repeat&&player){createWorld();toast('NEW RUN STARTED')}});document.addEventListener('keyup',e=>keys[e.code]=false);canvas.onclick=()=>{if(player&&canvas.requestPointerLock)canvas.requestPointerLock()};document.addEventListener('mousemove',e=>{if(document.pointerLockElement===canvas&&player){player.yaw+=e.movementX*.0026*cameraSettings.mouseSensitivity;cameraPitch=clamp(cameraPitch+e.movementY*.0022*cameraSettings.mouseSensitivity,-.75,1.05);syncCameraSettings()}});
function loop(t){let dt=Math.min((t-last)/1000,.05);last=t;if(player){tick(dt);render()}requestAnimationFrame(loop)}requestAnimationFrame(loop);
})();
