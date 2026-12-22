// Safe positions and finite supplies only; drop/throw/pickup remain production commands.
const {FloorfallMatch}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){const p=join.apply(this,args);if(args[0].startsWith('Drop QA')&&!p.dropFixture){p.dropFixture=true;this.npcs=[];p.position=[args[0].endsWith('Beta')?2:0,0,110];p.inventory=args[0].endsWith('Beta')?{}:{scrap:12,parts:2,springLegsCharged:1}}return p};
require('../../server.js');
