// Run from project root: node tests/crystal.test.cjs
'use strict';
const assert=require('node:assert/strict');
const src=require('node:fs').readFileSync(require('node:path').join(__dirname,'..','public','crystal.js'),'utf8').replace(/\bexport\s+/g,'');
const {CRYSTAL,createCrystal,crystalMultiplier,useSyringe,tickCrystal}=Function(src+'\nreturn {CRYSTAL,createCrystal,crystalMultiplier,useSyringe,tickCrystal};')();
const c=createCrystal();
assert.equal(crystalMultiplier(c),1,'starting crystal keeps baseline movement');
assert.ok(crystalMultiplier(createCrystal(0))<1&&crystalMultiplier(createCrystal(100))>1);
assert.ok(useSyringe(c));assert.equal(c.level,CRYSTAL.start-CRYSTAL.syringeCost);
assert.ok(crystalMultiplier(c)>1,'syringe boosts');
tickCrystal(c,CRYSTAL.syringeTime);assert.ok(crystalMultiplier(c)<1,'boost expires, reserve stays burned');
assert.equal(useSyringe(createCrystal(5)),false,'cannot inject without reserve');
console.log('crystal ok');
