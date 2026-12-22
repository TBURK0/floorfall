// Deterministic test supplies/loads; carry, firing, hold timing and paid reconstruction remain production actions.
const {FloorfallMatch,DATA}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){
 const p=join.apply(this,args),fab=this.stations.find(s=>s.id==='blue-fabricator');
 if(['Team QA','Team Ally','Team Opponent'].includes(args[0])&&!p.teamPlaced){p.teamPlaced=true;p.position=[fab.position[0]+(args[0]==='Team Opponent'?-3:args[0]==='Team Ally'?2:0),0,fab.approach[2]]}
 if(args[0]==='Team QA'&&!p.teamFixture){p.teamFixture=true;this.npcs=[];this.teams.blue.stock={...DATA.bodyCost};this.components.push({id:'qa-engine',kind:'component',type:'engine',name:'Engine block',position:[fab.position[0]-2,0,fab.approach[2]+2],carriers:[]},{id:'qa-beacon',kind:'component',type:'beaconHousing',name:'Beacon core housing',position:[fab.position[0]+2,0,fab.approach[2]+2],carriers:[]})}
 return p;
};
require('../../server.js');
