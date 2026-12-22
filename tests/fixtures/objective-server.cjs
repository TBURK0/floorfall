// Seeded assembly supplies only; the production server validates every build, carry, install and defended win.
const {FloorfallMatch,DATA}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){
 const p=join.apply(this,args),route=this.seed.startsWith('BEAC')?'beacon':'ascension',station=this.stations.find(s=>s.id===route);
 if(['Objective QA','Objective Ally','Objective Opponent'].includes(args[0])&&!p.objectivePlaced){p.objectivePlaced=true;p.position=[station.position[0]+(args[0]==='Objective Opponent'?3:0),station.position[1],station.position[2]+2.8]}
 if(args[0]==='Objective QA'&&!p.objectiveFixture){p.objectiveFixture=true;this.npcs=[];p.inventory={...DATA.objectives[route].cost};const core=this.teams.blue.core;core.charge=75;core.position=[station.position[0]+.6,station.position[1],station.position[2]+1.5];
  DATA.objectives[route].components.forEach((type,i)=>this.components.push({id:'qa-'+type,kind:'component',type,name:DATA.components[type].name,position:[station.position[0]-.6,station.position[1],station.position[2]+1.5+i*.5],carriers:[]}));
 }
 return p;
};
require('../../server.js');
