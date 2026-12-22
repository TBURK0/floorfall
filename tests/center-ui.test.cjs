const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const modulePromise=import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync(path.join(__dirname,'../public/match-centers.js'))).toString('base64'));
test('center identity reflects authoritative occupation without a client reroll',async()=>{
 const {centerPresentation}=await modulePromise,occupations=['human','abandoned','gang','zombie','robot'];
 const views=occupations.map(occupation=>centerPresentation({id:'site',name:'Community center',occupation}));assert.equal(new Set(views.map(v=>v.variant)).size,5);assert(views[0].detail.includes('Neutral'));assert(views[2].detail.includes('Armed'));
 assert.deepEqual(centerPresentation({id:'site',name:'Same seed',occupation:'gang'}),centerPresentation({id:'site',name:'Same seed',occupation:'gang'}));assert.equal(centerPresentation({id:'site',occupation:'future'}).variant,'unknown');
 assert.equal(centerPresentation({id:'site',occupation:'human',status:'destroyed'}).variant,'destroyed');
});
