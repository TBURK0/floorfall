import {createMatchCombatEffects} from './match-combat-effects.js';
import {createMatchTeamUI} from './match-team-ui.js';
import {createMatchObjectives} from './match-objectives.js';
import {createMatchCenters} from './match-centers.js';
// Match transactions live on the server; this client predicts movement with the existing controller.
export async function createFloorfallClient({THREE,scene,camera,player,world}){
 const response=await fetch('./floorfall-data.json');if(!response.ok)throw Error('Match rules unavailable');const data=await response.json();
 const link=document.createElement('link');link.rel='stylesheet';link.href='./floorfall-match.css';document.head.append(link);
 document.body.insertAdjacentHTML('beforeend','<section id="match-hud" hidden><strong id="match-team"></strong><p id="match-vitals"></p><p id="match-core"></p><p id="match-hint"></p><p id="match-events" role="status"></p><button id="match-bag">SATCHEL [I]</button></section><dialog id="match-panel"><h2 id="match-title"></h2><p id="match-error" role="alert"></p><div id="match-content"></div><button id="match-close">Close · click game to look</button></dialog>');
 const $=id=>document.getElementById(id),dialog=$('match-panel'),content=$('match-content');
 let state=null,token='',room='',seq=0,queue=Promise.resolve(),life=0,opened=null,polling=false,moving=false,lastMove=0,lastPoll=0,notice='',noticeUntil=0,panelKey='',tracked='forge',shotUntil=0,recipeTab='weapons',selectedRecipe='ammo',holding=null,lastHold=0,lastInteraction='',wheelOpen=false,wheelOptions=[],wheelIndex=0,wheelX=0,wheelY=0,craftRequestPending=false,holdPending=false;
 const meshes=new Map(),direction=new THREE.Vector3(),temp=new THREE.Vector3();
 const combat=createMatchCombatEffects({THREE,scene,camera,player,world});
 const fresh=document.createElement('button');fresh.textContent='NEW ROOM';fresh.onclick=()=>{const url=new URL(location.href);url.searchParams.set('room',Math.random().toString(36).slice(2,8).toUpperCase());location.href=url};$('match-hud').append(fresh);
 document.body.insertAdjacentHTML('beforeend','<div id="match-bars"></div><div id="chamber-prompt" hidden><strong id="chamber-name"></strong><p id="chamber-cost"></p><div id="chamber-action"></div><progress id="chamber-progress" aria-label="Chamber activation" max="1" value="0"></progress></div><section id="quick-wheel" hidden aria-label="Quick craft wheel"><div id="quick-wheel-center"><strong>QUICK CRAFT</strong><p>Move mouse or scroll · release C to craft</p></div><div id="quick-wheel-options"></div><p id="quick-wheel-empty" hidden>No quick crafts available.<br>Gather scrap, parts or crystal + bioflesh.</p></section>');
 const bars=$('match-bars');$('match-vitals').before(bars);
 let connection='live',connectionEpoch=0,resyncNeeded=false;
 const connectionRow=document.createElement('div');connectionRow.id='match-connection';connectionRow.hidden=true;
 const connectionText=document.createElement('span');connectionText.setAttribute('role','status');connectionText.setAttribute('aria-live','polite');connectionText.textContent='Connected';
 const retry=document.createElement('button');retry.textContent='Retry connection';retry.hidden=true;retry.onclick=()=>connection==='session'?lobby():poll();connectionRow.append(connectionText,retry);$('match-team').after(connectionRow);
 for(const [id,label,max]of [['health','Health',100],['shield','Shield',60],['stamina','Stamina',100],['crystal','Crystal',128]]){const row=document.createElement('label');row.className='vital-bar '+id;row.innerHTML=`<span>${label} <b id="bar-${id}-text"></b></span><progress id="bar-${id}" max="${max}" value="0" aria-label="${label}"></progress>`;bars.append(row)}
 const slotRow=document.createElement('div');slotRow.id='match-large-slots';$('match-vitals').after(slotRow);
 const bookButton=document.createElement('button');bookButton.textContent='RECIPES [K]';bookButton.onclick=()=>openBook();$('match-bag').after(bookButton);
 const craftTimer=document.createElement('div');craftTimer.id='craft-timer';craftTimer.hidden=true;craftTimer.innerHTML='<strong id=craft-label></strong><progress id=craft-progress aria-label="Craft progress" max=1 value=0></progress><button id=craft-cancel>Cancel batch</button>';$('match-vitals').before(craftTimer);$('craft-cancel').onclick=()=>send('cancelCraft');
 const loadout=document.createElement('section');loadout.id='match-loadout';loadout.hidden=true;loadout.setAttribute('aria-label','Equipment and carry slots');
 const equipmentRow=document.createElement('div');equipmentRow.id='match-equipment';const bodyRow=document.createElement('div');bodyRow.id='match-body-mods';bodyRow.setAttribute('aria-label','Body upgrades');loadout.append($('match-vitals'),equipmentRow,bodyRow,slotRow);const controls=document.createElement('div');controls.className='loadout-controls';controls.append($('match-bag'),bookButton,fresh);loadout.append(controls);document.body.append(loadout);
 const context=document.createElement('section');context.id='match-context';context.hidden=true;context.append($('match-core'),$('match-hint'),$('chamber-prompt'),craftTimer);document.body.append(context);
 const helpButton=document.createElement('button');helpButton.textContent='CONTROLS [F1]';helpButton.onclick=openHelp;controls.append(helpButton);
 document.addEventListener('keydown',e=>{if(state&&e.code==='F1'){e.preventDefault();e.stopPropagation();if(!e.repeat){if(dialog.open&&opened==='help'){dialog.close();opened=null}else openHelp()}}},true);
 const teamUI=createMatchTeamUI({hud:$('match-hud'),context,data});
 const centers=world.manifest?createMatchCenters({THREE,scene,manifest:world.manifest,context}):null;
 const objectives=createMatchObjectives({THREE,data,context,onTrack:id=>{tracked=id;dialog.close();opened=null},onNewRoom:()=>fresh.click()});
 const itemName=id=>data.items[id]?.name||id;
 const list=items=>Object.entries(items).filter(([,n])=>n>0).map(([id,n])=>`${itemName(id)} × ${n}`).join(' · ')||'Empty';
 const distance=position=>player.pos.distanceTo(temp.set(...position));
 function note(message){notice=message;noticeUntil=performance.now()+4000;$('match-error').textContent=message}
 function paragraph(text){const p=document.createElement('p');p.textContent=text;content.append(p);return p}
 function button(label,fn,disabled=false){const b=document.createElement('button');b.textContent=label;b.disabled=disabled;b.onclick=fn;content.append(b);return b}
 function open(title,id){closeWheel(false);opened=id;dialog.dataset.view=id;document.exitPointerLock();$('match-title').textContent=title;$('match-error').textContent='';if(dialog.open)dialog.close();if(id==='inventory')dialog.show();else dialog.showModal()}
 $('match-close').onclick=()=>{if(state){dialog.close();opened=null}};
 dialog.addEventListener('cancel',e=>{if(!state)e.preventDefault();else opened=null});
 dialog.addEventListener('close',()=>{if(!dialog.open&&dialog.contains(document.activeElement))document.activeElement.blur()});
 document.addEventListener('keydown',e=>{if(e.code==='Escape'&&dialog.open&&state){draggedStack=null;dropHint.hidden=true;dialog.close();if(dialog.contains(document.activeElement))document.activeElement.blur();opened=null;e.preventDefault();e.stopPropagation()}},true);
 function teleport(){player.pos.set(...state.me.position);player.vel.set(0,0,0);player.grounded=true;document.dispatchEvent(new Event('template-teleport'))}
 function apply(next){
  if(state&&next.me.id===state.me.id&&(next.now<state.now||(next.now===state.now&&next.me.seq<state.me.seq)))return;const previous=state,changedBody=!!state&&state.me.id!==next.me.id;state=next;seq=changedBody?state.me.seq:Math.max(seq,state.me.seq);combat.sync(previous,next,meshes);connectionRow.hidden=false;
  player.classId=state.me.classId;
  if(holding&&state.me.channel?.target===holding.target)holding.confirmed=true;
  if(holding?.confirmed&&!state.me.channel)holding=null;
  if(state.me.interactionNotice&&state.me.interactionNotice!==lastInteraction)note(state.me.interactionNotice);lastInteraction=state.me.interactionNotice;
  if(life!==state.me.life||changedBody||resyncNeeded){life=state.me.life;resyncNeeded=false;teleport()}
  world.showMatchSnapshot(state);$('match-hud').hidden=false;loadout.hidden=false;context.hidden=false;renderHUD();teamUI.render(state);objectives.render(state,tracked);centers?.render(state);
  const targets=(opened==='objectives'?state.stations.filter(s=>s.kind==='objective'):[allTargets().find(t=>t.id===opened)].filter(Boolean)).map(target=>{
   if(target.kind!=='objective')return target;
   // Keep timer fields and their insertion order out of the action-panel identity.
   const {progress,contested,objectiveStatus,...stable}=target;
   return {...stable,contested:!!contested,objectiveStatus:objectiveStatus?{...objectiveStatus,steps:objectiveStatus.steps.map(({progress,...step})=>step)}:null};
  });
  const key=JSON.stringify([opened,state.me.inventory,state.me.equipment,state.me.bodyCharged,state.me.back,state.me.hands,opened==='inventory'?state.me.health:null,state.me.craft?.recipe||null,state.team.stock,state.team.crystal,targets,state.cores.map(({id,station,charge})=>({id,station,charge}))]);
  if(dialog.open&&opened&&opened!=='lobby'&&opened!=='help'&&key!==panelKey){panelKey=key;renderPanel()}
 }
 function setConnection(value){
  if(connection===value)return;connection=value;connectionRow.dataset.state=value;retry.hidden=value==='live';retry.textContent=value==='session'?'Rejoin room':'Retry connection';
  connectionText.textContent=value==='live'?'Connected':value==='session'?'Session unavailable — rejoin to continue':'Connection lost — checking your room';
  if(value!=='live'){connectionEpoch++;resyncNeeded=true;player.vel.set(0,0,0);cancelInput();document.exitPointerLock();document.dispatchEvent(new Event('template-teleport'))}
  if(state&&dialog.open&&['recipes','forge'].includes(opened))renderPanel();
 }
 async function request(kind,body){
  const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),8000),epoch=connectionEpoch;
  const reportConnection=value=>{if(kind==='join'||epoch===connectionEpoch)setConnection(value)};
  try{
   const res=await fetch(`/api/floorfall/${room}/${kind}`,{signal:controller.signal,method:body?'POST':'GET',headers:{...(body?{'Content-Type':'application/json'}:{}),...(token?{Authorization:'Bearer '+token}:{})},...(body?{body:JSON.stringify(body)}:{})});
   const value=await res.json();
   if(!res.ok){const error=Error(value.error||'Match unavailable');error.status=res.status;if(value.error==='Invalid match session'){reportConnection('session');error.message='Session unavailable. Rejoin this room to continue.'}else if(kind!=='join')reportConnection('live');throw error}
   reportConnection('live');return value;
  }catch(error){if(!error.status){reportConnection('offline');throw Error('Connection lost. Your last action will not be sent again.')}throw error}
  finally{clearTimeout(timeout)}
 }
 function send(action,extra={}){
  if(connection!=='live'){if(action!=='move')note('Reconnect before using items. No action was sent.');return Promise.resolve()}
  const epoch=connectionEpoch;
  const run=async()=>{if(!state||connection!=='live'||epoch!==connectionEpoch)return;try{const next=await request('action',{action,seq:++seq,...extra});if(epoch===connectionEpoch)apply(next)}catch(error){if(epoch!==connectionEpoch)return;if(['beginChamber','holdChamber'].includes(action))holding=null;note(error.message);if(action==='move')resyncNeeded=true;if(connection!=='session')await poll()}};
  queue=queue.then(run,run);return queue;
 }
 function poll(){
  if(!state||polling)return;polling=true;retry.disabled=true;const epoch=connectionEpoch;
  return request('state').then(next=>{if(epoch===connectionEpoch)apply(next)}).catch(error=>{if(epoch===connectionEpoch)note(error.message)}).finally(()=>{polling=false;retry.disabled=false});
 }
 function lobby(){
  open('FLOORFALL · Deploy', 'lobby');content.replaceChildren();
  paragraph('Scavenge finite supplies. Share crystal manually. Rebuild teammates with materials. Carry your Core to win. Invite others using the same room code on this server.');
  const saved=JSON.parse(sessionStorage.getItem('floorfall-deploy')||'null');sessionStorage.removeItem('floorfall-deploy');
  const fields={};for(const [id,label,value]of [['name','Call sign',state?.me.name||'Scavenger'],['room','Room code (1–8 letters / numbers)',new URLSearchParams(location.search).get('room')||'FALL01']]){const l=document.createElement('label');l.textContent=label;const input=document.createElement('input');input.value=id==='name'?(saved?.name||value):value;input.maxLength=id==='room'?8:24;l.append(input);content.append(l);fields[id]=input}
  const label=document.createElement('label');label.textContent='Team';const select=document.createElement('select');for(const id of ['blue','orange']){const option=document.createElement('option');option.value=id;option.textContent=id.toUpperCase();select.append(option)}select.value=saved?.team||state?.me.team||'blue';label.append(select);content.append(label);
  const classLabel=document.createElement('label');classLabel.textContent='Class / large-item slots';const classSelect=document.createElement('select');classSelect.id='match-class';for(const [id,c]of Object.entries(data.classes)){const option=document.createElement('option');option.value=id;option.textContent=c.name+' · '+c.largeSlots+' large slots';classSelect.append(option)}classSelect.value=saved?.classId||state?.me.classId||'basic';classLabel.append(classSelect);content.append(classLabel);
  const join=button('JOIN ROOM',async()=>{room=fields.room.value.trim().toUpperCase();if(!/^[A-Z0-9]{1,8}$/.test(room)){note('Use a room code with 1–8 letters or numbers');return}if(world.manifest.manifestId&&room!==world.manifest.seed){sessionStorage.setItem('floorfall-deploy',JSON.stringify({name:fields.name.value,team:select.value,classId:classSelect.value}));const url=new URL(location.href);url.searchParams.set('room',room);location.href=url;return}join.disabled=true;token=sessionStorage.getItem('floorfall-'+room)||'';const nonceKey='floorfall-join-'+room;let joinNonce=sessionStorage.getItem(nonceKey);if(!joinNonce){joinNonce=crypto.randomUUID();sessionStorage.setItem(nonceKey,joinNonce)}try{const result=await request('join',{name:fields.name.value,team:select.value,classId:classSelect.value,joinNonce,...(world.manifest.manifestId?{world:'district',manifestId:world.manifest.manifestId}:{})});token=result.token;sessionStorage.setItem('floorfall-'+room,token);apply(result.state);const url=new URL(location.href);url.searchParams.set('room',room);history.replaceState(null,'',url);dialog.close();opened=null;$('start').textContent='DEPLOY INTO '+room;$('menu').querySelector('p').textContent='Joined '+state.me.team+' team. Enter the district, gather supplies and protect your Core.'}catch(error){note(error.message)}finally{join.disabled=false}});
  $('match-close').hidden=true;
 }
 function inventory(){stackQuantities.clear();open('Satchel & equipment','inventory');$('match-close').hidden=false;renderPanel()}
 const stackQuantities=new Map();
 let draggedStack=null;
 const dropHint=document.createElement('div');dropHint.id='loot-drop-hint';dropHint.hidden=true;dropHint.textContent='Release over the world to drop · hold Shift to throw';document.body.append(dropHint);
 function dropStack(item,amount,throwStack=false){camera.getWorldDirection(direction);return send('dropItem',{item,amount,throw:throwStack,...(throwStack?{direction:direction.toArray()}:{})})}
 function renderInventoryStacks(){
  paragraph('Drag a stack out of this panel to drop it. Hold Shift while releasing to throw toward your aim. Choose a quantity for part of a stack.');
  const grid=document.createElement('div');grid.className='inventory-stacks';content.append(grid);
  for(const [id,n]of Object.entries(state.me.inventory).filter(([,n])=>n>0)){
   const row=document.createElement('article');row.className='inventory-stack';row.dataset.item=id;row.draggable=true;
   const title=document.createElement('strong'),quantity=document.createElement('input'),label=document.createElement('label');title.textContent=itemName(id)+' × '+n;label.textContent='Quantity';quantity.type='number';quantity.min='1';quantity.max=String(n);const chosen=stackQuantities.get(id)??String(n);quantity.value=Number(chosen)>n?String(n):chosen;quantity.oninput=()=>stackQuantities.set(id,quantity.value);quantity.setAttribute('aria-label','Quantity of '+itemName(id));label.append(quantity);row.append(title,label);
   const amount=()=>{const value=Number(quantity.value);return Number.isSafeInteger(value)&&value>=1&&value<=n?value:null};
   for(const [text,toss]of [['Drop',false],['Throw',true]]){const b=document.createElement('button');b.textContent=text;b.onclick=()=>{const count=amount();if(count===null){note('Choose a quantity from 1 to '+n);return}b.disabled=true;dropStack(id,count,toss).finally(()=>{if(b.isConnected)b.disabled=false})};row.append(b)}
   if(data.items[id]?.slot){const equip=document.createElement('button');equip.textContent='Equip '+itemName(id);equip.onclick=()=>send('equip',{item:id});row.append(equip)}
   row.addEventListener('dragstart',e=>{const count=amount();if(count===null){e.preventDefault();return}draggedStack={item:id,amount:count};e.dataTransfer.setData('application/x-floorfall-stack',id);e.dataTransfer.effectAllowed='move';dropHint.hidden=false});grid.append(row);
  }
 }
 document.addEventListener('dragover',e=>{if(draggedStack){e.preventDefault();e.dataTransfer.dropEffect='move'}});
 document.addEventListener('drop',e=>{if(!draggedStack)return;e.preventDefault();const stack=draggedStack,rect=dialog.getBoundingClientRect();draggedStack=null;dropHint.hidden=true;if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom){dialog.close();opened=null;dropStack(stack.item,stack.amount,e.shiftKey)}});
 document.addEventListener('dragend',()=>{draggedStack=null;dropHint.hidden=true});
 function itemIcon(id){
  const paths={rifle:'M3 13h20v7H3z M23 15h7 M9 20l-2 8h5l3-8 M9 13V9h10v4',tool:'M25 4l-6 6 4 4 6-6c1 7-5 11-10 8L8 28l-5-5 12-11c-3-6 2-11 10-8Z',boots:'M9 4h11v15l8 4v5H5v-9h4Z',shield:'M16 3l11 4v10c0 7-11 12-11 12S5 24 5 17V7Z',legs:'M7 4h6v12l-3 12H4l4-13Z M19 4h6l-1 12 5 9-5 3-7-12Z',arms:'M5 5h7l4 10 10-4 3 7-14 7-8-9Z',torso:'M10 4h12l6 9-4 3v12H8V16l-4-3Z',load:'M16 3l12 9-12 17L4 12Z'};
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 32 32');svg.setAttribute('aria-hidden','true');const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',paths[id]||paths[data.items[id]?.slot]||paths.load);svg.append(path);return svg;
 }
 function equippedName(id){const name=itemName(id);return (state.me.bodyCharged||[]).includes(id)&&!/^charged /i.test(name)?'Charged '+name:name}
 function renderEquipment(){
  const p=state.me,key=JSON.stringify([p.equipment,p.bodyCharged]);if(equipmentRow.dataset.key===key)return;equipmentRow.dataset.key=key;equipmentRow.replaceChildren();bodyRow.replaceChildren();
  for(const slot of ['weapon','tool','mobility','utility','legs','arms','torso']){const item=p.equipment[slot],charged=(p.bodyCharged||[]).includes(item),linked=item&&slot!==data.items[item]?.slot&&(data.items[item]?.covers||[]).includes(slot),name=item?equippedName(item):slot,cell=document.createElement('div');cell.className='equipment-slot'+(item?' filled':'')+(slot==='weapon'&&item?' selected':'')+(charged?' charged':'');cell.dataset.slot=slot;cell.setAttribute('aria-label',slot+': '+name+(linked?' (linked)':''));cell.title=slot+': '+name;if(item)cell.append(itemIcon(item));const label=document.createElement('small');label.textContent=(linked?'↔ ':'')+name;cell.append(label);(data.items[item]?.bodyMod||['legs','arms','torso'].includes(slot)?bodyRow:equipmentRow).append(cell)}
 }
 function renderSlots(container){
  const p=state.me,items=[];for(const [id,n]of Object.entries(p.inventory))if(data.items[id]?.slot)for(let i=0;i<n;i++)items.push({name:itemName(id),item:id});
  if(p.craft)for(const [id,n]of Object.entries(data.recipes[p.craft.recipe].output||{}))if(data.items[id]?.slot)for(let i=0;i<n;i++)items.push({name:'Crafting '+itemName(id)});
  for(const id of [p.back,p.hands].filter(Boolean))items.push({name:id.endsWith('-core')?'Team Core':state.components.find(c=>c.id===id)?.name||'Carried load'});
  const grid=document.createElement('div');grid.className='large-slot-grid';grid.setAttribute('aria-label',`${p.largeUsed} of ${p.largeSlots} large slots used`);
  for(let i=0;i<p.largeSlots;i++){const item=items[i],cell=document.createElement(item?.item?'button':'span');cell.className='large-slot'+(item?' filled':'');if(item){cell.append(itemIcon(item.item||'load'));const label=document.createElement('small');label.textContent=item.name;cell.append(label)}else{cell.textContent='+';cell.setAttribute('aria-label','Empty large-item slot')}cell.title=item?.item?'Equip '+item.name:item?.name||'Large-item slot';if(item?.item)cell.onclick=()=>send('equip',{item:item.item});grid.append(cell)}
  container.append(grid);
 }
 function forgeNearby(){return state&&distance(state.stations.find(s=>s.id==='forge').position)<4}
 function recipeReason(id){
  if(connection!=='live')return 'Reconnect to craft';
  if(state.me.craft||craftRequestPending)return 'Current batch in progress';
  const p=state.me,r=data.recipes[id];if(!r.quick&&!forgeNearby())return 'Requires forge';
  const missing=Object.entries(r.cost).filter(([k,n])=>(p.inventory[k]||0)<n);if(missing.length)return 'Missing '+missing.map(([k,n])=>`${n-(p.inventory[k]||0)} ${itemName(k)}`).join(', ');
  let weight=p.weight+(p.reservedWeight||0),large=p.largeUsed;for(const [k,n]of Object.entries(r.cost)){weight-=data.items[k].weight*n;if(data.items[k].slot)large-=n}for(const [k,n]of Object.entries(r.output||{})){weight+=data.items[k].weight*n;if(data.items[k].slot)large+=n}
  if(weight>data.capacity+.001)return 'Satchel full';if(large>p.largeSlots)return 'Large-item slots full';return '';
 }
 function openBook(){open('Recipe book','recipes');$('match-close').hidden=false;renderPanel()}
 function openHelp(){open('Controls & mouse','help');$('match-close').hidden=false;renderPanel();content.scrollTop=0;dialog.scrollTop=0;$('match-close').focus({preventScroll:true})}
 function renderHelp(){
  const keys=document.createElement('dl');keys.className='match-controls';
  for(const [key,action]of [['W A S D','Move'],['Shift / Space / Ctrl','Sprint / jump / slide'],['Mouse / left click','Look / fire'],['E / hold E','Interact / use a nearby chamber'],['R / X','Reload / use a Heat syringe'],['I / K / O','Satchel / recipes / objectives'],['Hold C, release','Choose one available quick-craft batch'],['Drag a stack outside the satchel','Drop loot; hold Shift to throw it'],['Escape / F1','Close this panel / controls']]){const term=document.createElement('dt'),text=document.createElement('dd');term.textContent=key;text.textContent=action;keys.append(term,text)}content.append(keys);
  const native=$('s-sensitivity'),label=document.createElement('label'),range=document.createElement('input'),value=document.createElement('output');
  range.id='match-sensitivity';range.type='range';range.setAttribute('aria-label','Mouse sensitivity');for(const key of ['min','max','step','value'])range[key]=native[key];label.htmlFor=range.id;label.textContent='Mouse sensitivity';value.textContent=range.value;
  range.oninput=()=>{native.value=range.value;native.dispatchEvent(new Event('input'));value.textContent=range.value};label.append(range,value);content.append(label);
  paragraph('Menus do not pause the match. Connection recovery checks the server without repeating purchases or crafts. After an interruption, release and press movement keys again.');
 }
 function renderRecipes(){
  const tabs=document.createElement('div');tabs.className='recipe-tabs';tabs.setAttribute('role','tablist');tabs.setAttribute('aria-label','Recipe categories');
  const categories={weapons:'Weapons',gear:'Tools & gear',misc:'Misc',crystal:'Crystal',machines:'Machines'};
  for(const [id,name]of Object.entries(categories)){const b=document.createElement('button');b.textContent=name;b.setAttribute('role','tab');b.setAttribute('aria-selected',String(id===recipeTab));b.tabIndex=id===recipeTab?0:-1;b.onclick=()=>{recipeTab=id;selectedRecipe=Object.keys(data.recipes).find(k=>data.recipes[k].category===id);renderPanel()};tabs.append(b)}
  tabs.onkeydown=e=>{if(!['ArrowLeft','ArrowRight'].includes(e.code))return;e.preventDefault();e.stopPropagation();const buttons=[...tabs.children],index=(buttons.indexOf(e.target)+(e.code==='ArrowRight'?1:-1)+buttons.length)%buttons.length;buttons[index].click();content.querySelectorAll('[role=tab]')[index].focus()};content.append(tabs);
  paragraph('Green: ready · Grey: requirements missing · One batch at a time');
  const recipes=Object.entries(data.recipes).filter(([,r])=>r.category===recipeTab);if(!recipes.some(([id])=>id===selectedRecipe))selectedRecipe=recipes[0][0];
  const layout=document.createElement('div');layout.className='recipe-book';const cards=document.createElement('div');cards.className='recipe-cards';
  for(const [id,r]of recipes){const reason=recipeReason(id),card=document.createElement('button');card.className='recipe-card '+(reason?'unavailable':'available')+(id===selectedRecipe?' selected':'');card.dataset.recipe=id;card.setAttribute('aria-pressed',String(id===selectedRecipe));const title=document.createElement('strong');title.textContent=r.name;const status=document.createElement('small');status.textContent=(reason||(r.quick?'Ready · quick craft':'Ready · forge'))+' · '+r.seconds+'s / batch';card.append(title,status);card.onclick=()=>{selectedRecipe=id;renderPanel()};cards.append(card)}layout.append(cards);
  const r=data.recipes[selectedRecipe],detail=document.createElement('section');detail.className='recipe-detail';const title=document.createElement('h3');title.textContent=r.name;detail.append(title);
  const ingredients=document.createElement('div');ingredients.className='ingredient-grid';ingredients.setAttribute('aria-label','Recipe ingredients');
  const costs=Object.entries(r.cost);for(let i=0;i<9;i++){const cell=document.createElement('div'),entry=costs[i];cell.className='ingredient';if(entry){const [id,n]=entry,have=state.me.inventory[id]||0;cell.textContent=itemName(id)+' '+have+'/'+n;cell.classList.add(have>=n?'enough':'missing')}ingredients.append(cell)}detail.append(ingredients);
  const result=document.createElement('p');result.className='recipe-output';result.textContent='→ '+(r.component?data.components[r.component].name+' · appears outside workshop':list(r.output));detail.append(result);
  const reason=recipeReason(selectedRecipe),craft=document.createElement('button');craft.className='recipe-craft';craft.textContent=reason||'CRAFT 1 BATCH · '+r.seconds+'s';craft.disabled=!!reason;craft.onclick=()=>craftRecipe(selectedRecipe);detail.append(craft);layout.append(detail);content.append(layout);const progress=document.createElement('p');progress.id='recipe-craft-status';progress.setAttribute('role','status');content.append(progress);updateCraftProgress();
  if(forgeNearby()&&recipeTab==='gear'){const seen=new Set();for(const slot of ['legs','arms','torso']){const id=state.me.equipment[slot];if(!id||!data.items[id]?.bodyMod||seen.has(id))continue;seen.add(id);if((state.me.bodyCharged||[]).includes(id)){paragraph(equippedName(id)+' · infused');continue}button('Charge '+itemName(id)+' · 1 chunk',()=>send('chargeBody',{slot,target:'forge'}),!state.me.inventory.chunk)}}
  if(forgeNearby()&&recipeTab==='gear')button('Infuse equipped rifle · 1 chunk + 2 electronics',()=>send('infuse',{target:'forge'}),state.me.infused||!state.me.inventory.chunk||(state.me.inventory.boards||0)<2);
 }
 function craftRecipe(id){if(craftRequestPending||state.me.craft)return;craftRequestPending=true;send(data.recipes[id].quick?'quickCraft':'craft',{target:'forge',recipe:id}).finally(()=>{craftRequestPending=false;if(dialog.open&&['recipes','forge'].includes(opened))renderPanel()})}
 function updateCraftProgress(){
  const job=state.me.craft;craftTimer.hidden=!job;const status=$('recipe-craft-status');
  if(!job){if(status){status.textContent='One batch per craft. No automatic queue.';status.dataset.recipe='';}return}
  const label=data.recipes[job.recipe].name+' · '+job.remaining.toFixed(1)+'s · 1 batch';$('craft-label').textContent=label;$('craft-progress').value=1-job.remaining/job.duration;
  if(status){if(status.dataset.recipe!==job.recipe){status.dataset.recipe=job.recipe;status.replaceChildren();const text=document.createElement('span'),bar=document.createElement('progress'),cancel=document.createElement('button');bar.max=1;bar.setAttribute('aria-label','Recipe craft progress');cancel.textContent='Cancel batch';cancel.onclick=()=>send('cancelCraft');status.append(text,bar,cancel)}if(status.firstChild.textContent!==label)status.firstChild.textContent=label;status.querySelector('progress').value=1-job.remaining/job.duration;}
 }
 function cancelHold(){if(!holding)return;holding=null;if(state?.me.alive&&state.phase==='playing')send('cancelChamber')}
 function renderChamber(t){
  const prompt=$('chamber-prompt'),p=state.me;prompt.hidden=t?.kind!=='fabricator'||!p.alive;if(prompt.hidden)return;
  const option=t.interaction;$('chamber-name').textContent=t.name;const stock=option.payer==='team cache'?state.team.stock:p.inventory;
  $('chamber-cost').textContent=Object.entries(option.cost).map(([k,n])=>`${itemName(k)} ${stock[k]||0}/${n}`).join(' · ')+(option.payer?' · '+option.payer:'');
  $('chamber-action').textContent=option.remaining?option.label+' · '+option.remaining.toFixed(1)+'s':option.available?`HOLD [E] · ${data.chamberHoldSeconds}s · ${option.label}`:option.reason||option.label;
  $('chamber-progress').value=option.remaining?1-option.remaining/data.bodyBuildSeconds:p.channel?.target===t.id?p.channel.progress/data.chamberHoldSeconds:0;
 }
 function drawWheel(){
  const options=$('quick-wheel-options');options.replaceChildren();$('quick-wheel-empty').hidden=wheelOptions.length>0;
  wheelOptions.forEach((id,i)=>{const r=data.recipes[id],b=document.createElement('button'),angle=i*2*Math.PI/wheelOptions.length-Math.PI/2;b.className='quick-choice'+(i===wheelIndex?' selected':'');b.style.left=`calc(50% + ${Math.cos(angle)*115}px)`;b.style.top=`calc(50% + ${Math.sin(angle)*65}px)`;b.textContent=r.name+' · '+r.seconds+'s · '+list(r.cost);b.setAttribute('aria-label',r.name);b.onclick=()=>{wheelIndex=i;closeWheel(true)};options.append(b)});
 }
 function openWheel(){if(dialog.open||!state.me.alive)return;if(state.me.craft||craftRequestPending){note('One batch at a time — finish or cancel the current craft');return;}wheelOptions=Object.keys(data.recipes).filter(id=>data.recipes[id].quick&&!recipeReason(id));wheelIndex=0;wheelX=0;wheelY=0;wheelOpen=true;document.body.classList.add('quick-crafting');$('quick-wheel').hidden=false;drawWheel()}
 function closeWheel(craft){if(!wheelOpen)return;const id=wheelOptions[wheelIndex];wheelOpen=false;document.body.classList.remove('quick-crafting');$('quick-wheel').hidden=true;if(craft&&id&&!recipeReason(id))craftRecipe(id)}
 function mouseMove(e){
  if(!wheelOpen)return false;wheelX=Math.max(-220,Math.min(220,wheelX+e.movementX));wheelY=Math.max(-180,Math.min(180,wheelY+e.movementY));
  if(Math.hypot(wheelX,wheelY)>24&&wheelOptions.length){const angle=(Math.atan2(wheelY,wheelX)+Math.PI/2+2*Math.PI)%(2*Math.PI),index=Math.round(angle/(2*Math.PI)*wheelOptions.length)%wheelOptions.length;if(index!==wheelIndex){wheelIndex=index;drawWheel()}}
  return true;
 }
 function keyUp(e){if(e.code==='KeyE')cancelHold();if(e.code==='KeyC')closeWheel(true)}
 function cancelInput(){cancelHold();closeWheel(false)}
 addEventListener('wheel',e=>{if(!wheelOpen)return;e.preventDefault();if(wheelOptions.length){wheelIndex=(wheelIndex+Math.sign(e.deltaY)+wheelOptions.length)%wheelOptions.length;drawWheel()}},{passive:false});
 document.addEventListener('pointerlockchange',()=>{if(!document.pointerLockElement)closeWheel(false)});
 function renderPanel(){
  if(!state)return;content.replaceChildren();const p=state.me;
  if(opened==='help'){renderHelp();return}
  if(opened==='recipes'||opened==='forge'){renderRecipes();return;}
  if(opened==='objectives'){
   paragraph('Win through Ascension, the Capital Beacon, or total enemy attrition. Build a frame, bring its components and your Core with 75+ charge, then defend activation. Prepare replacement bodies before your last teammate falls.');
   objectives.renderCards(content,state);
   for(const s of state.stations.filter(s=>['forge','charger','objective'].includes(s.kind)||s.team===p.team)){button('Track '+s.name+' · '+Math.round(distance(s.position))+'m',()=>{tracked=s.id;dialog.close();opened=null});if(s.kind==='objective')paragraph(list(data.objectives[s.route].cost)+' · '+data.objectives[s.route].components.map(k=>data.components[k].name).join(' + '))}
   return;
  }
  if(opened==='inventory'){
   paragraph(`${data.classes[p.classId].name} · ${p.weight.toFixed(1)} / ${data.capacity} kg · crystal ${p.stats.energy} · ${p.largeUsed}/${p.largeSlots} large slots`);
   button('Open recipe book [K]',()=>openBook());
   renderSlots(content);
   paragraph('Equipment: '+Object.entries(p.equipment).map(([k,v])=>k+': '+(v?equippedName(v):'empty')).join(' · '));
   paragraph('Back: '+(p.back||'free')+' · Hands: '+(p.hands||'free'));
   renderInventoryStacks();
   for(const [item,heal]of Object.entries(data.heals))button('Use '+itemName(item)+' · +'+heal.amount+' health'+(item==='syringe'?' [X]':''),()=>send('heal',{item}),!(p.inventory[item]>0)||p.health>=100);
   button('Recharge shield · 4 dust',()=>send('rechargeShield'),p.equipment.utility!=='shield');button('Drop carried Core / component [J]',()=>send('drop'));return;
  }
  const target=allTargets().find(t=>t.id===opened);if(!target){paragraph('No longer available');return}
  if(['crate','corpse','bank','loot'].includes(target.kind)){
   if(target.kind==='bank')paragraph('Team materials also pay for body reconstruction: '+list(data.bodyCost)+'. Enemy caches can be raided.');
   if(target.kind!=='bank')paragraph('Take All collects what fits. Extra items stay in the box.');
   if(target.kind!=='bank')button('TAKE ALL',()=>send('lootAll',{target:target.id}),!Object.values(target.items||{}).some(n=>n>0));
   const source=target.items||{};for(const [item,n]of Object.entries(source).filter(([,n])=>n>0)){
    const qty=Math.min(n,Math.max(0,Math.floor((data.capacity-p.weight-(p.reservedWeight||0)+.0001)/data.items[item].weight)),16);
    button(`Take ${Math.min(qty,n)} ${itemName(item)} · ${n} available`,()=>send(target.kind==='bank'?'withdraw':'loot',{target:target.id,item,amount:qty}),!qty);
   }
   if(!Object.values(source).some(n=>n>0))paragraph('Empty');
   if(target.kind==='bank'&&target.team===p.team)for(const [item,n]of Object.entries(p.inventory).filter(([,n])=>n>0))button('Deposit '+itemName(item)+' × '+Math.min(16,n),()=>send('deposit',{target:target.id,item,amount:Math.min(16,n)}));
  }else if(target.kind==='crystal'){
   paragraph('Physical team stockpile: '+state.team.crystal+' dust. Choose a split; crystal improves movement and stamina while carried.');
   for(const amount of [8,16,32])button('Break off '+amount+' dust',()=>send('withdrawCrystal',{target:target.id,amount}),target.team!==p.team||state.team.crystal<amount);
  }else if(target.kind==='forge'){renderRecipes();
  }else if(target.kind==='charger'){
   paragraph('Carry your team Core here. Each charge adds 25, costing '+list(data.coreChargeCost)+'. Machines require at least 75 charge.');button('Charge carried Core',()=>send('chargeCore',{target:target.id}));
  }else if(target.kind==='objective'){
   const r=data.objectives[target.route];paragraph('Frame: '+list(r.cost));paragraph('Required components: '+r.components.map(k=>data.components[k].name).join(', '));const status=paragraph('Installed: '+(target.installed.join(', ')||'none')+` · defend for ${r.seconds}s with your charged Core. Current ${target.progress.toFixed(1)}s${target.contested?' · CONTESTED':''}`);status.id='station-objective-status';status.dataset.station=target.id;
   button('Build frame',()=>send('buildObjective',{target:target.id}),target.built);button('Install carried component',()=>send('installComponent',{target:target.id}),!target.built);button('Install team Core · 75+ charge',()=>send('installCore',{target:target.id}),!target.built);button('Activate / defend',()=>send('activate',{target:target.id}),!target.built||target.active);
   const core=state.cores.find(c=>c.station===target.id);if(core)button('Remove installed Core',()=>send('takeCore',{target:core.id}),!!p.back);
  }else if(target.kind==='core'){paragraph(`${target.team} Core · ${target.charge} charge · occupies back slot`);button('Pick up Core',()=>send('takeCore',{target:target.id}),!!target.carrier)}
  else if(target.kind==='component'){paragraph(data.components[target.type].carry==='two'?'Two allied carriers required. Stay within 5m of each other.':'Carry to the matching assembly pad. Heavy hand carry blocks firing.');button('Carry component',()=>send('carry',{target:target.id}),target.carriers.includes(p.id))}
 }
 function allTargets(){return state?[...state.crates,...state.corpses,...state.drops.filter(d=>Object.values(d.items).some(n=>n>0)).map(d=>({...d,name:list(d.items)})),...state.stations,...state.entries.filter(e=>!e.opened).map(e=>({...e,kind:'entry'})),...state.components,...state.cores.map(c=>({...c,kind:'core',name:c.team+' Core'}))]:[]}

 function nearbyChamber(){return state?.stations.filter(s=>s.kind==='fabricator'&&distance(s.position)<=3.5).sort((a,b)=>distance(a.position)-distance(b.position))[0]}
 function nearby(){
  camera.getWorldDirection(direction);return allTargets().filter(t=>distance(t.position)<(t.kind==='objective'?5:3.5)&&!(t.kind==='core'&&t.carrier)&&!(t.kind==='component'&&t.carriers.includes(state.me.id))).map(t=>{temp.set(...t.position);temp.y+=.8;temp.sub(camera.position).normalize();return {t,dot:temp.dot(direction),d:distance(t.position)}}).filter(q=>q.dot>(q.t.kind==='fabricator'?.82:.25)).sort((a,b)=>b.dot-a.dot||a.d-b.d)[0]?.t;
 }
 function renderHUD(){
  updateCraftProgress();
  const p=state.me,core=state.team.core,dx=core.position[0]-p.position[0],dz=core.position[2]-p.position[2],bearing=(Math.atan2(-dx,-dz)-player.yaw)*180/Math.PI;
  $('match-team').textContent=state.phase==='finished'?`${state.winner.toUpperCase()} WINS · ${state.reason}`:`FLOORFALL · ${room} · ${p.team.toUpperCase()} TEAM`;
  $('match-vitals').textContent=p.alive?`${data.classes[p.classId].name.toUpperCase()} · ${p.weight.toFixed(1)}/48 kg · AMMO ${p.mag}/${p.inventory.ammo||0} · hold C quick craft`:'BODY LOST · A living teammate must pay for reconstruction at a chamber. No free respawn.';
  for(const [id,value,max]of [['health',p.health,100],['shield',p.shield,60],['stamina',p.stamina,p.stats.maxStamina],['crystal',p.stats.energy,Math.max(128,p.stats.energy)]]){$('bar-'+id).max=max;$('bar-'+id).value=value;$('bar-'+id+'-text').textContent=Math.round(value)}
  renderEquipment();
  const slotsKey=JSON.stringify([p.inventory,p.back,p.hands,p.largeSlots,p.craft?.recipe]);if(slotRow.dataset.key!==slotsKey){slotRow.dataset.key=slotsKey;slotRow.replaceChildren();renderSlots(slotRow)}
  $('match-core').textContent=`YOUR CORE · ${Math.round(distance(core.position))}m · ${core.charge}% charged · ${core.carrier===p.id?'ON YOUR BACK':core.carrier?'carried':core.station?'installed':'on ground'} · bearing ${Math.round(((bearing+540)%360)-180)}° · height ${Math.round(core.position[1]-p.position[1])}m`;
  const target=state.stations.find(s=>s.id===tracked),angle=target?(Math.atan2(p.position[0]-target.position[0],p.position[2]-target.position[2])-player.yaw)*180/Math.PI:0;
  const t=nearby()||nearbyChamber();renderChamber(holding?state.stations.find(s=>s.id===holding.target):nearbyChamber());$('match-hint').textContent=t?(t.kind==='entry'?(t.reason?t.reason+' · ':'E · Open ')+t.name+' · '+list(t.cost)+(t.tool?' · Salvage tool':''):(t.kind==='fabricator'?'HOLD E · ':'E · ')+t.name):target?`${target.name} · ${Math.round(distance(target.position))}m · bearing ${Math.round(((angle+540)%360)-180)}° · height ${Math.round(target.position[1]-p.position[1])}m · O stations / objectives`:'E interact · I satchel · O objectives · R reload · X quick heal · J drop';
  $('match-events').textContent=performance.now()<noticeUntil?notice:state.events.at(-1)?.text||'';
 }
 const gun=new THREE.Group();const body=new THREE.Mesh(new THREE.BoxGeometry(.13,.16,.55),new THREE.MeshStandardMaterial({color:'#4a606b',metalness:.65,roughness:.5}));gun.add(body);const stripe=new THREE.Mesh(new THREE.BoxGeometry(.04,.03,.3),new THREE.MeshBasicMaterial({color:'#8df8dc'}));stripe.position.y=.09;gun.add(stripe);gun.position.set(.28,-.24,-.48);camera.add(gun);scene.add(camera);
 function meshFor(id,kind,color,entity){
  let group=meshes.get(id);if(group)return group;group=new THREE.Group();group.name='match-entity:'+id;
  if(kind==='loot'){group.userData.groundLoot=true;const mesh=new THREE.Mesh(new THREE.BoxGeometry(.42,.28,.34),new THREE.MeshStandardMaterial({color,roughness:.7,emissive:'#467d80',emissiveIntensity:.3}));mesh.position.y=.15;group.add(mesh);const band=new THREE.Mesh(new THREE.BoxGeometry(.08,.3,.36),new THREE.MeshBasicMaterial({color:'#cde7c2'}));band.position.y=.15;group.add(band);scene.add(group);meshes.set(id,group);return group}
  if(kind==='machine'){group=objectives.createMachine(entity);scene.add(group);meshes.set(id,group);return group}
  if(kind==='body'||kind==='wreck'){group=kind==='body'?combat.createBody(entity):combat.createWreck(entity);scene.add(group);meshes.set(id,group);return group}
  const material=new THREE.MeshStandardMaterial({color,roughness:.7,emissive:kind==='core'?color:0,emissiveIntensity:.4});
  if(kind==='pod'||kind==='machine'){
   const box=(x,y,z,w,h,d)=>{const mesh=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material);mesh.position.set(x,y,z);mesh.castShadow=true;group.add(mesh)};
   if(kind==='pod'){box(0,.07,0,1.9,.14,1.9);box(0,1.25,-.85,1.8,2.4,.15);for(const x of [-.85,.85])box(x,1.25,0,.15,2.4,1.8);box(0,2.45,0,1.9,.15,1.9)}
   else{for(const x of [-1.5,1.5])for(const z of [-1.2,1.2])box(x,1.6,z,.25,3.2,.25);box(0,3.3,0,3.7,.3,3);box(0,.4,1.8,1.1,.8,.6)}
   scene.add(group);meshes.set(id,group);return group;
  }
  const shape=kind==='core'?new THREE.IcosahedronGeometry(.45,0):new THREE.BoxGeometry(kind==='component'?1.8:.65,kind==='body'?1.6:kind==='station'?1.3:.65,kind==='component'?1.5:.65);
  const mesh=new THREE.Mesh(shape,material);mesh.position.y=kind==='body'?.85:kind==='station'?.65:.45;mesh.castShadow=true;group.add(mesh);
  scene.add(group);meshes.set(id,group);return group;
 }
 function models(){
  const visible=new Set(),p=state.me;
  const entities=[...state.players.filter(q=>q.alive).map(q=>({...q,visual:'body',color:q.team==='blue'?'#66c7f1':'#efb16e'})),...state.npcs.filter(q=>q.health>0).map(q=>({...q,visual:'body',color:q.kind==='zombie'?'#91a86c':q.kind==='robot'?'#a6aabd':q.kind==='human'?'#c3b995':'#ba796b'})),...state.cores.map(q=>({...q,visual:'core',color:q.team==='blue'?'#69ddfa':'#ffc176'})),...state.components.map(q=>({...q,visual:'component',color:'#b6a47a'})),...state.corpses.map(q=>({...q,visual:'wreck',color:'#665e59'})),...state.drops.filter(q=>Object.values(q.items).some(n=>n>0)).map(q=>({...q,visual:'loot',color:'#9ec6c7'})),...state.stations.filter(q=>!world.hasFeature(q.id)&&!['forge','charger'].includes(q.id)).map(q=>({...q,visual:q.kind==='fabricator'?'pod':q.kind==='objective'?'machine':q.kind==='crystal'?'core':'station',color:q.kind==='crystal'?'#8ceddd':q.team==='orange'?'#c08b5d':q.kind==='objective'?'#afa7c7':'#5f9aac'}))];
  for(const e of entities){if(e.id===p.back||e.id===p.hands||(e.visual==='core'&&e.station))continue;const group=meshFor(e.id,e.visual,e.color,e);visible.add(e.id);group.visible=true;group.position.set(...e.position);if(e.carrier)group.position.y+=1.2;if(e.carriers?.length)group.position.y+=.8;group.rotation.y=e.yaw||0;if(e.kind==='fabricator'&&e.health<=0)group.rotation.z=.8;if(e.kind==='objective')objectives.updateMachine(group,e,state,performance.now())}
  for(const [id,group]of meshes)if(!visible.has(id)){if(group.userData.groundLoot){group.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose()}});scene.remove(group);meshes.delete(id)}else group.visible=false;}
  for(const s of state.stations){
   const id='label-'+s.id;let label=meshes.get(id);
   if(!label){const canvas=document.createElement('canvas');canvas.width=512;canvas.height=64;const ctx=canvas.getContext('2d');ctx.fillStyle='#14252de0';ctx.fillRect(0,0,512,64);ctx.fillStyle='#dbf4ed';ctx.font='bold 25px sans-serif';ctx.textAlign='center';ctx.fillText(s.name,256,41);label=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(canvas),depthTest:true}));label.scale.set(4,.5,1);label.position.set(s.position[0],s.position[1]+3.5,s.position[2]);scene.add(label);meshes.set(id,label)}
   label.visible=distance(s.position)<40;
  }
  gun.visible=p.alive&&!p.hands&&p.equipment.weapon==='rifle';gun.position.z=performance.now()<shotUntil?-.4:-.48;
 }
 function interact(){if(!state||!state.me.alive)return false;const t=nearby()||nearbyChamber();if(!t)return false;if(t.kind==='entry'){if(t.reason)note(t.reason+(Object.keys(t.shortage).length?' · '+list(t.shortage):''));else send('openEntry',{target:t.id});return true}if(t.kind==='loot'){send('lootAll',{target:t.id});return true}if(t.kind==='fabricator'){note('Stay near the chamber and hold E');return true}open(t.name,t.id);$('match-close').hidden=false;renderPanel();return true}
 function key(e){
  if(!state)return true;if(['KeyI','KeyO','KeyK'].includes(e.code)&&!e.repeat){if(dialog.open){dialog.close();opened=null}else if(e.code==='KeyI')inventory();else if(e.code==='KeyK')openBook();else{open('Objectives & stations','objectives');$('match-close').hidden=false;renderPanel()}return true}
  if(connection!=='live'||dialog.open||!state.me.alive||state.phase!=='playing')return true;
  if(e.code==='KeyC'){if(!e.repeat)openWheel();return true}
  if(wheelOpen&&['ArrowLeft','ArrowRight'].includes(e.code)){if(wheelOptions.length){wheelIndex=(wheelIndex+(e.code==='ArrowRight'?1:-1)+wheelOptions.length)%wheelOptions.length;drawWheel()}return true}
  if(wheelOpen&&e.code==='Escape'){closeWheel(false);return true}
  if(e.code==='KeyE'){if(holding)return true;const t=nearby()||nearbyChamber();if(t?.kind==='fabricator'){if(!e.repeat&&!holding&&t.interaction.available){holding={target:t.id,confirmed:false};lastHold=performance.now();send('beginChamber',{target:t.id,yaw:player.yaw,pitch:player.pitch})}else if(!t.interaction.available)note(t.interaction.reason||t.interaction.label);return true}}
  if(!e.repeat&&['KeyR','KeyX','KeyJ'].includes(e.code)){send({KeyR:'reload',KeyX:'heat',KeyJ:'drop'}[e.code]);return true}return false;
 }
 $('match-bag').onclick=inventory;
 // Holding a chamber must survive a slow render frame; gameplay validation still runs on the server.
 function maintainHold(){
  if(!holding||!state)return;const t=state.stations.find(s=>s.id===holding.target);
  if(!state.me.alive||state.phase!=='playing'||!t||distance(t.position)>3.5){cancelHold();return}
  if(connection==='live'&&!holdPending&&performance.now()-lastHold>=200){lastHold=performance.now();holdPending=true;send('holdChamber',{target:t.id,yaw:player.yaw,pitch:player.pitch}).finally(()=>holdPending=false)}
 }
 setInterval(maintainHold,200);
 function update(){
  if(!state)return;const now=performance.now();

  if(wheelOpen&&!state.me.alive)closeWheel(false);
  if(connection==='live'&&now-lastMove>200&&state.me.alive&&state.phase==='playing'&&!moving){lastMove=now;moving=true;send('move',{position:player.pos.toArray(),yaw:player.yaw,pitch:player.pitch,sprinting:!!player.sprinting}).finally(()=>moving=false)}
  if(connection!=='session'&&now-lastPoll>(connection==='live'?500:1500)&&!polling){lastPoll=now;poll()}
  models();combat.tick(state,meshes,dialog.open);renderHUD();
 }
 lobby();
 return {dialog,update,interact,key,keyUp,mouseMove,cancelInput,openLobby:lobby,get joined(){return !!state},get connected(){return connection==='live'},get alive(){return !!state?.me.alive&&state.phase==='playing'},get movement(){return state?.me.stats||{speed:1,jump:1}},get state(){return state},get combatDiagnostics(){return combat.diagnostics},fire(){if(connection==='live'&&state?.me.alive&&!dialog.open&&!wheelOpen&&!state.me.hands){camera.getWorldDirection(direction);send('fire',{direction:direction.toArray()});shotUntil=performance.now()+90}}};
}
