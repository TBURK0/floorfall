// Only starting materials change; transactions and recovery use the production API.
const {FloorfallMatch}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){const p=join.apply(this,args);if(args[0]==='Session QA'&&!p.sessionFixture){p.sessionFixture=true;p.inventory={ammo:18,scrap:16,dust:12,bioflesh:1};this.npcs=[]}return p};require('../../server.js');
