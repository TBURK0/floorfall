// Run from project root: node --test tests/hold-heartbeat.test.cjs
// The chamber hold survives a slow heartbeat (up to 2 s) and is cancelled after that.
// The window must stay below the hold time (2.5 s), or a single press could finish a rebuild without holding E.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

test('a chamber hold survives a slow heartbeat and is cancelled after the window',()=>{
 assert.equal(DATA.holdHeartbeatMs,2000);
 assert.ok(DATA.holdHeartbeatMs<DATA.chamberHoldSeconds*1000,'a single press must never finish a hold');
 const m=new FloorfallMatch(manifest,'hold-test',10000);m.npcs=[];
 const a=m.join('Alpha','blue'),b=m.join('Beta','blue');a.invulnerableUntil=0;a.inventory={scrap:50,parts:50,boards:50,dust:50};b.invulnerableUntil=0;b.shield=0;b.health=1;m.damage(b,999,'test');m.teams.blue.stock={...DATA.bodyCost};
 const station=m.stations.find(s=>s.kind==='fabricator'&&s.team==='blue');
 a.position=[station.position[0],0,station.position[2]+1.8];
 let t=10000;const cmd=(action,extra={})=>{t+=50;return m.command(a.id,{seq:a.seq+1,action,...extra},t)};
 cmd('beginChamber',{target:station.id});
 t+=1500;m.tick(t);
 assert.ok(a.channel,'still holding after a 1.5 s gap');
 cmd('holdChamber',{target:station.id});
 t+=1500;m.tick(t);
 assert.ok(a.channel,'heartbeat resets the window');
 t+=2500;m.tick(t);
 assert.equal(a.channel,null,'cancelled after more than 2 s without a heartbeat');
 assert.equal(a.interactionNotice,'Chamber hold cancelled');
});
