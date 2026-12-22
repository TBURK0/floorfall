// Run from project root: node tests/crafting.test.cjs
'use strict';
const assert=require('node:assert/strict');
const src=require('node:fs').readFileSync(require('node:path').join(__dirname,'..','public','crafting.js'),'utf8').replace(/\bexport\s+/g,'');
const c=Function(src+'\nreturn {MODS,SATCHEL_SIZE,createSatchel,addMaterial,satchelCount,canCraft,craftMod,bodyStats};')();
const s=c.createSatchel(),body={};
assert.deepEqual(c.bodyStats(body),{speed:1,sprint:1,jump:1,armor:0,cling:0,jetBursts:0,airJumps:0},'bare body = baseline');
assert.equal(c.craftMod(s,body,'springLegs'),false,'needs materials');
['spring','spring','scrap','spring','wire','cell'].forEach(m=>c.addMaterial(s,m));
assert.ok(c.craftMod(s,body,'springLegs'));assert.equal(c.bodyStats(body).jump,1.25);
assert.ok(c.craftMod(s,body,'sprintServos'));assert.equal(body.legs,'sprintServos','same slot replaces');
assert.equal(c.bodyStats(body).jump,1);assert.equal(c.satchelCount(s),0,'costs consumed');
for(let i=0;i<20;i++)c.addMaterial(s,'scrap');assert.equal(c.satchelCount(s),c.SATCHEL_SIZE,'satchel caps');
assert.ok(c.craftMod(s,body,'plateArmor'));const st=c.bodyStats(body);assert.equal(st.armor,.25);assert.equal(st.speed,.95);
console.log('crafting ok');
{
 const d=Function(src+'\nreturn {createSatchel,addMaterial,dropLootBag,lootBag,satchelCount};')();
 const s=d.createSatchel(),body={legs:'springLegs'},cr={level:40,heat:2};
 d.addMaterial(s,'scrap');d.addMaterial(s,'cell');
 const bag=d.dropLootBag(s,body,cr);
 assert.equal(d.satchelCount(s),0);assert.deepEqual(body,{});assert.equal(cr.level,0);assert.equal(bag.crystal,20,'half crystal lost');
 body.legs='sprintServos';
 assert.equal(d.lootBag(bag,s,body,cr),false,'occupied slot keeps mod in bag');
 assert.equal(d.satchelCount(s),2);assert.equal(cr.level,20);assert.equal(bag.mods.legs,'springLegs');
 delete body.legs;assert.equal(d.lootBag(bag,s,body,cr),true);assert.equal(body.legs,'springLegs');
 console.log('loot bag ok');
}
{
 const f=Function(src+'\nreturn {chargeMod,bodyStats,modName,CHARGE_COST,dropLootBag,createSatchel};')();
 const body={legs:'springLegs',torso:'plateArmor'},cr={level:30,heat:0};
 assert.ok(f.chargeMod(body,'legs',cr));assert.equal(cr.level,30-f.CHARGE_COST);
 assert.equal(f.modName(body.legs),'CHARGED SPRING LEGS');
 assert.equal(f.chargeMod(body,'torso',cr),false,'needs crystal');assert.equal(f.chargeMod(body,'legs',{level:99}),false,'no double charge');
 assert.equal(f.bodyStats(body).jump,1.5);
 body.torso='plateArmor+';assert.equal(f.bodyStats(body).speed,1,'charged armor drops speed penalty');
 assert.equal(f.dropLootBag(f.createSatchel(),body,cr).mods.legs,'springLegs+','charge survives death');
 console.log('forge ok');
}
{
 // Slice 4: rare Exo-Frame fills legs + arms, counts once, and survives loot bags whole.
 const e=Function(src+'\nreturn {MODS,createSatchel,addMaterial,craftMod,bodyStats,dropLootBag,lootBag,chargeMod,uniqueSlots,satchelCount};')();
 const s=e.createSatchel(),body={},cr={level:50,heat:0};
 ['scrap','scrap','scrap','cell'].forEach(m=>e.addMaterial(s,m));
 assert.equal(e.craftMod(s,body,'servoExo'),false,'exo needs the Overclocked Robot Core');
 e.addMaterial(s,'robotCore');assert.ok(e.craftMod(s,body,'servoExo'));
 assert.deepEqual(Object.keys(body).sort(),['arms','legs'],'exo fills both slots');
 assert.equal(e.bodyStats(body).speed,1.3,'exo counted once, not twice');
 assert.deepEqual(e.uniqueSlots(body),['legs'],'HUD/forge list it once');
 assert.ok(e.chargeMod(body,'legs',cr));assert.equal(body.arms,'servoExo+','charge covers every slot');
 assert.equal(e.bodyStats(body).speed,1.5);
 // Claws in arms replace the exo: it fills legs too, so legs empty as well.
 e.addMaterial(s,'scrap');e.addMaterial(s,'scrap');e.addMaterial(s,'spring');
 assert.ok(e.craftMod(s,body,'gripClaws'));assert.deepEqual(body,{arms:'gripClaws'},'arms mod scraps the whole exo');
 // Loot round trip: exo dropped from a full body comes back whole, or not at all.
 body.legs='springLegs';const bag2=e.dropLootBag(s,body,cr);
 assert.deepEqual(bag2.mods,{legs:'springLegs',arms:'gripClaws'});
 const b={legs:'sprintServos'};assert.equal(e.lootBag({materials:{},mods:{arms:'servoExo'},crystal:0},s,b,cr),false,'blocked exo stays in bag');
 assert.equal(b.arms,undefined,'no half-equipped exo');
 const bag3={materials:{},mods:{legs:'servoExo',arms:'servoExo'},crystal:0};
 assert.equal(e.lootBag(bag3,s,{},cr),true,'free body takes the whole exo');
 assert.equal(e.bodyStats({arms:'gripClaws'}).cling,2,'claws = 2s cling');
 assert.equal(e.bodyStats({arms:'gripClaws+'}).cling,Infinity,'charged claws = infinite cling');
 // Sandbox bodies ignore rifle/tool ids from the match and never throw; loot never destroys crystal.
 assert.equal(e.bodyStats({weapon:'rifle',tool:'tool',arms:'gripClaws'}).cling,2,'non-body ids are skipped');
 const ov={materials:{},mods:{},crystal:20},rc={level:95,heat:0},rs=e.createSatchel(),rb={};
 assert.equal(e.lootBag(ov,rs,rb,rc),false,'overflow stays in the bag');assert.equal(rc.level,100);assert.equal(ov.crystal,15,'only 5 fit; 15 remain');
 assert.equal(e.lootBag(ov,rs,rb,{level:0,heat:0}),true,'remaining crystal is recovered later');
 console.log('exo ok');
}
{
 const r=Function(src+'\nreturn {createSatchel,addMaterial,craftMod,bodyStats,chargeMod};')();
 const s=r.createSatchel(),body={};['jetTurbine','cell','cell','gravityLens','spring','spring'].forEach(m=>r.addMaterial(s,m));
 assert.ok(r.craftMod(s,body,'jetPack'));assert.ok(r.craftMod(s,body,'gravBoots'));
 assert.deepEqual([body.pack,body.legs],['jetPack','gravBoots']);
 let st=r.bodyStats(body);assert.equal(st.jetBursts,3);assert.equal(st.airJumps,1);assert.equal(st.jump,1);
 const cr={level:40};r.chargeMod(body,'pack',cr);r.chargeMod(body,'legs',cr);st=r.bodyStats(body);
 assert.equal(st.jetBursts,5);assert.equal(st.airJumps,2);assert.equal(st.jump,1.15);
 console.log('rares ok');
}
