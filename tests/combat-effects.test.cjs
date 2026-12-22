const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const helpers=import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync(path.join(__dirname,'../public/match-combat-effects.js'))).toString('base64'));
test('damage direction stays attached to its world source when the player turns',async()=>{
 const {damageBearing}=await helpers,p={x:0,z:0};assert.equal(damageBearing(p,0,[0,0,-4]),0);assert.equal(damageBearing(p,0,[4,0,0]),90);assert.equal(damageBearing(p,0,[-4,0,0]),-90);assert.equal(damageBearing(p,0,[0,0,4]),-180);assert.equal(damageBearing(p,Math.PI/2,[-4,0,0]),0);assert.equal(damageBearing(p,Math.PI*4,[0,0,-4]),0);
});
test('NPC presentation has distinct roles and uses current model health defaults',async()=>{
 const {combatStyle}=await helpers;assert.equal(new Set(['robot','gang','zombie','human'].map(k=>combatStyle(k).label)).size,4);assert.equal(combatStyle('robot').health,120);assert.equal(combatStyle('zombie').health,110);assert.equal(combatStyle('human').health,80);assert.equal(combatStyle('player').health,100);
});
