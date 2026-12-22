// Named interaction fixture only: finite inventory and initial health; healing uses production commands.
const {FloorfallMatch}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){const p=join.apply(this,args);if(args[0].startsWith('Heal QA')&&!p.healFixture){p.healFixture=true;this.npcs=[];p.position=[args[0].endsWith('Enemy')?-3:0,0,110];p.invulnerableUntil=0;if(!args[0].endsWith('Enemy')){p.health=40;p.inventory={syringe:2,medkit:1,bioflesh:3,dust:16}}}return p};require('../../server.js');
