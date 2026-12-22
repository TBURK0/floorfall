const amountList=(items,data)=>Object.entries(items||{}).filter(([,n])=>n>0).map(([id,n])=>`${n} ${data.items[id]?.name||id}`).join(' · ');
export function teamPresentation(state,data){
 const p=state.me,members=state.teamStatus?.members||[p,...state.players.filter(q=>q.team===p.team)],job=state.pending.find(j=>j.player===p.id),living=members.filter(m=>m.alive&&m.id!==p.id),payment=state.teamStatus?.payment;
 const roster=members.map(m=>{const job=state.pending.find(j=>j.player===m.id);return {id:m.id,name:m.name+(m.id===p.id?' · YOU':''),alive:m.alive,status:m.alive?'ACTIVE':job?(job.blocked?'PAUSED':'REBUILD '+job.remaining.toFixed(1)+'s'):m.reason==='short materials'?'NEEDS MATERIALS':'BODY LOST'}});
 const recovery={visible:!p.alive&&state.phase==='playing',title:job?'BODY RECONSTRUCTION':'BODY LOST',message:job?(job.blocked?'Paused · '+job.blocked:job.remaining.toFixed(1)+'s until your new body is ready'):living.length?'Ask '+living.map(m=>m.name).join(' / ')+' to hold E near a working team chamber.':'No living teammate is available to start reconstruction.',cost:job?'Materials paid from team cache':payment?'Team cache cost · '+amountList(payment.cost,data):'',shortage:!job&&payment&&Object.keys(payment.shortage).length?'Still needed · '+amountList(payment.shortage,data):'',remaining:job?.remaining??null};
 const loads=[p.back,p.hands].filter(Boolean).map(id=>state.carries?.find(c=>c.id===id)||state.components.find(c=>c.id===id)||state.cores.find(c=>c.id===id)).filter(Boolean);
 const carry=loads.map(load=>{const isCore=load.kind==='core'||load.team,def=data.components[load.type],hands=p.hands===load.id,two=def?.carry==='two',carriers=load.carriers||[load.carrier].filter(Boolean),partner=carriers.find(id=>id!==p.id),other=state.players.find(q=>q.id===partner),distance=other?Math.hypot(...other.position.map((v,i)=>v-p.position[i])):0;
  return {id:load.id,two,text:(hands?'HANDS · ':'BACK · ')+(isCore?'Team Core':load.name||def?.name||'Component')+(two?(carriers.length<2?' · WAITING FOR SECOND CARRIER':` · ${other?.name||'Partner'} ${Math.round(distance)}m · stay within 5m`):hands?' · weapon unavailable':''),warning:two&&(carriers.length<2||distance>4.2)};
 });
 return {roster,recovery,carry};
}

export function createMatchTeamUI({hud,context,data}){
 const roster=document.createElement('section');roster.id='match-team-list';roster.setAttribute('aria-label','Team bodies');hud.querySelector('#match-bars').before(roster);
 const recovery=document.createElement('section');recovery.id='match-recovery-view';recovery.hidden=true;recovery.setAttribute('aria-label','Body reconstruction');recovery.innerHTML='<strong></strong><p class="recovery-message" role="status"></p><progress aria-label="Body fabrication" value="0"></progress><p class="recovery-cost"></p><p class="recovery-shortage"></p>';document.body.append(recovery);
 const carry=document.createElement('div');carry.id='match-carry';carry.hidden=true;carry.setAttribute('role','status');context.prepend(carry);
 let previousCarry=null,droppedUntil=0,rosterKey='';
 function render(state){
  const view=teamPresentation(state,data),key=JSON.stringify(view.roster);
  if(key!==rosterKey){rosterKey=key;roster.replaceChildren();for(const m of view.roster){const row=document.createElement('div');row.dataset.player=m.id;row.className=m.alive?'teammate-active':'teammate-down';const name=document.createElement('span'),status=document.createElement('small');name.textContent=m.name;status.textContent=m.status;row.append(name,status);roster.append(row)}}
  recovery.hidden=!view.recovery.visible;if(!recovery.hidden){const v=view.recovery;recovery.querySelector('strong').textContent=v.title;recovery.querySelector('.recovery-message').textContent=v.message;recovery.querySelector('.recovery-cost').textContent=v.cost;recovery.querySelector('.recovery-shortage').textContent=v.shortage;const bar=recovery.querySelector('progress');bar.hidden=v.remaining===null;bar.max=data.bodyBuildSeconds;bar.value=data.bodyBuildSeconds-(v.remaining||0)}
  const shared=view.carry.find(c=>c.two);if(previousCarry&&!view.carry.some(c=>c.id===previousCarry)&&state.me.alive)droppedUntil=performance.now()+3500;previousCarry=shared?.id||null;
  carry.hidden=!state.me.alive||(!view.carry.length&&performance.now()>=droppedUntil);carry.classList.toggle('carry-warning',view.carry.some(c=>c.warning));carry.textContent=view.carry.length?view.carry.map(c=>c.text).join(' / ')+' · J drop':'Shared load set down · approach it and press E to carry again';
 }
 return {render};
}
