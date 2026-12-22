// Test-only NPC positions; combat, damage, shots, collision and loot use the production model/API.
const {FloorfallMatch}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){
 const p=join.apply(this,args);
 if(args[0]==='Combat QA'&&!p.combatFixture){
  p.combatFixture=true;p.position=[22.5,0,58];
  this.npcs=[['robot',[22.5,0,54]],['gang',[17,0,54]],['zombie',[28,0,54]],['human',[22.5,0,62]],['robot',[30,0,49]]].map(([kind,position],i)=>({id:'qa-npc-'+i,name:kind==='robot'?'Security robot':kind==='gang'?'Gang defender':kind==='zombie'?'Mutated human':'Survivor',kind,position,home:[...position],health:kind==='robot'?120:kind==='zombie'?110:80,hostile:false,state:'idle',targetId:null,attackAt:0,lastAttackAt:0,lostFor:0}));
 }
 return p;
};
require('../../server.js');
