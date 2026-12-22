export function objectivePresentation(station,state,data){
 const recipe=data.objectives[station.route],core=state.cores.find(c=>c.station===station.id),won=state.phase==='finished'&&state.winner===station.team&&state.reason===station.name;
 const steps=station.objectiveStatus?station.objectiveStatus.steps.map(s=>({...s,done:s.id==='activate'?won:won||s.done})): [{id:'frame',label:'Build machine frame',done:station.built},...recipe.components.map(id=>({id,label:'Deliver '+data.components[id].name,done:station.installed.includes(id)})),{id:'core',label:'Install Core with 75+ charge',done:!!core&&(core.charge>=75||won)},{id:'activate',label:'Defend activation · '+recipe.seconds+'s',done:won}];
 return {steps,next:steps.find(s=>!s.done)?.label||'Activation complete',progress:station.progress,duration:recipe.seconds,active:station.active,contested:station.contested,core:!!core,won};
}

export function createMatchObjectives({THREE,data,context,onTrack,onNewRoom}){
 const box=new THREE.BoxGeometry(1,1,1),steel=new THREE.MeshStandardMaterial({color:'#4e6976',metalness:.55,roughness:.65}),dark=new THREE.MeshStandardMaterial({color:'#24353e',roughness:.85}),guide=new THREE.MeshBasicMaterial({color:'#83b9c2',wireframe:true,transparent:true,opacity:.2}),light=new THREE.MeshBasicMaterial({color:'#97dacb'}),power=new THREE.MeshBasicMaterial({color:'#84e9e0'});
 const tracker=document.createElement('section');tracker.id='objective-tracker';tracker.hidden=true;tracker.innerHTML='<strong></strong><p></p><progress aria-label="Objective activation" value="0"></progress>';context.append(tracker);
 const result=document.createElement('section');result.id='match-result';result.hidden=true;result.setAttribute('aria-label','Match result');result.innerHTML='<small>MATCH COMPLETE</small><h2></h2><p></p><button class="result-new">NEW MATCH</button><button class="result-dismiss">Keep viewing</button>';document.body.append(result);result.querySelector('.result-new').onclick=onNewRoom;let dismissed=false,previousPhase=null,guideOpen=false;
 result.querySelector('.result-dismiss').onclick=()=>{dismissed=true;result.hidden=true};
 function block(group,material,x,y,z,w,h,d){const mesh=new THREE.Mesh(box,material);mesh.position.set(x,y,z);mesh.scale.set(w,h,d);mesh.castShadow=true;group.add(mesh);return mesh}
 function createMachine(station){
  const group=new THREE.Group();group.name='objective-machine:'+station.id;
  const outline=block(group,guide,0,1,0,1.4,2,1.4),frame=new THREE.Group();group.add(frame);block(frame,steel,0,.08,0,1.5,.16,1.5);for(const x of [-.65,.65])for(const z of [-.65,.65])block(frame,steel,x,1.1,z,.09,2.2,.09);block(frame,steel,0,2.2,0,1.5,.1,1.5);
  const modules={};for(const [i,type]of data.objectives[station.route].components.entries()){const part=new THREE.Group();part.position.set((i-.5)*.7,.45,0);block(part,dark,0,.25,0,.54,.5,.65);block(part,light,0,.25,-.34,.35,.06,.02);frame.add(part);modules[type]=part}
  if(station.route==='beacon'){block(frame,steel,0,2.55,0,.1,.7,.1);for(const x of [-.26,.26])block(frame,light,x,2.45,0,.04,.4,.05)}
  const socket=new THREE.Mesh(new THREE.TorusGeometry(.27,.045,6,16),dark);socket.position.set(0,1.35,-.44);frame.add(socket);const core=new THREE.Mesh(new THREE.IcosahedronGeometry(.22,0),power);core.position.copy(socket.position);frame.add(core);
  const charge=block(frame,light,0,1.9,-.73,1.1,.035,.035);group.userData.parts={outline,frame,modules,core,charge};return group;
 }
 function updateMachine(group,station,state,now){
  const parts=group.userData.parts;if(!parts)return;const view=objectivePresentation(station,state,data);parts.outline.visible=!station.built;parts.frame.visible=station.built;for(const [id,part]of Object.entries(parts.modules))part.visible=station.installed.includes(id);parts.core.visible=view.core;parts.core.rotation.y=now*.001;parts.charge.visible=station.active||view.won;parts.charge.scale.x=1.1*Math.max(.04,Math.min(1,station.progress/view.duration));group.userData.stage=station.active?'active':view.core?'powered':station.built?'assembly':'blueprint';
 }
 function renderCards(container,state){
  const book=document.createElement('details');book.className='first-match-guide';book.open=guideOpen;book.innerHTML='<summary>First match · a short route</summary><ol><li>Split crystal manually at your team stockpile.</li><li>Scavenge finite building crates; save materials for a replacement body.</li><li>Use K for recipes; hold C to make one quick batch on the move.</li><li>Use the forge, charge your Core, and carry the machine parts.</li><li>Choose an objective below, assemble it, then defend activation. Eliminating all viable enemy bodies is the third win path.</li></ol>';book.ontoggle=()=>guideOpen=book.open;container.append(book);
  const cards=document.createElement('div');cards.className='objective-cards';container.append(cards);
  for(const station of state.stations.filter(s=>s.kind==='objective')){
   const view=objectivePresentation(station,state,data),card=document.createElement('article');card.dataset.objective=station.id;const title=document.createElement('h3');title.textContent=station.name;card.append(title);const ownership=document.createElement('small');ownership.textContent=station.team?station.team.toUpperCase()+' assembly':'UNCLAIMED ASSEMBLY';card.append(ownership);const steps=document.createElement('ol');
   for(const step of view.steps){const row=document.createElement('li');row.dataset.step=step.id;row.className=step.done?'objective-done':'';row.textContent=(step.done?'✓ ':'○ ')+step.label;steps.append(row)}card.append(steps);
   const status=document.createElement('p');status.className='objective-card-status';status.textContent=station.active?(station.contested?'CONTESTED · activation reversing':`Defending · ${station.progress.toFixed(1)} / ${view.duration}s`):view.next;card.append(status);const track=document.createElement('button');track.textContent='Track '+station.name;track.onclick=()=>onTrack(station.id);card.append(track);cards.append(card);
  }
 }
 function render(state,tracked){
  for(const card of document.querySelectorAll('.objective-cards article')){const s=state.stations.find(s=>s.id===card.dataset.objective);if(s?.active)card.querySelector('.objective-card-status').textContent=s.contested?'CONTESTED · activation reversing':`Defending · ${s.progress.toFixed(1)} / ${data.objectives[s.route].seconds}s`}
  const status=document.getElementById('station-objective-status'),selected=state.stations.find(s=>s.id===status?.dataset.station);if(status&&selected)status.textContent='Installed: '+(selected.installed.join(', ')||'none')+` · defend for ${data.objectives[selected.route].seconds}s with your charged Core. Current ${selected.progress.toFixed(1)}s${selected.contested?' · CONTESTED':''}`;
  const station=state.stations.find(s=>s.id===tracked&&s.kind==='objective');tracker.hidden=!station||!state.me.alive||state.phase!=='playing';
  if(station&&!tracker.hidden){const view=objectivePresentation(station,state,data);tracker.querySelector('strong').textContent=station.name;tracker.querySelector('p').textContent=station.active?(station.contested?'CONTESTED · progress reversing':`DEFEND · ${station.progress.toFixed(1)} / ${view.duration}s`):view.next;const bar=tracker.querySelector('progress');bar.hidden=!station.active;bar.max=view.duration;bar.value=station.progress;tracker.classList.toggle('objective-contested',!!station.contested)}
  if(state.phase==='finished'&&previousPhase!=='finished')document.exitPointerLock();if(state.phase==='playing')dismissed=false;result.hidden=state.phase!=='finished'||dismissed;
  if(!result.hidden){result.querySelector('h2').textContent=state.winner.toUpperCase()+' TEAM WINS';result.querySelector('p').textContent=state.reason+(state.winner===state.me.team?' · Your team completed the match.':' · Your team was defeated.');result.dataset.winner=state.winner}previousPhase=state.phase;
 }
 return {createMachine,updateMachine,renderCards,render};
}
