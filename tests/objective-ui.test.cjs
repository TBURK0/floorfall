const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),data=require('../public/floorfall-data.json');
const helpers=import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync(path.join(__dirname,'../public/match-objectives.js'))).toString('base64'));
test('assembly checklist follows physical server state and never predicts victory',async()=>{
 const {objectivePresentation}=await helpers,s={id:'ascension',route:'ascension',name:'Ascension assembly pad',team:'blue',built:false,installed:[],progress:0,active:false},state={phase:'playing',winner:null,reason:'',cores:[{id:'blue-core',charge:75,station:null}]};
 let v=objectivePresentation(s,state,data);assert.equal(v.steps.length,5);assert.equal(v.next,'Build machine frame');s.built=true;s.installed=['housing'];v=objectivePresentation(s,state,data);assert.equal(v.next,'Deliver Engine block');s.installed.push('engine');assert.equal(objectivePresentation(s,state,data).steps.find(s=>s.id==='core').done,false,'a charged Core must be physically installed');
 state.cores[0].station=s.id;v=objectivePresentation(s,state,data);assert(v.steps.find(s=>s.id==='core').done);s.active=true;s.progress=30;assert.equal(objectivePresentation(s,state,data).won,false,'a client timer never wins the match');
 state.phase='finished';state.winner='blue';state.reason=s.name;state.cores[0].charge=0;v=objectivePresentation(s,state,data);assert(v.won);assert(v.steps.every(s=>s.done),'winning energy consumption does not uncheck the installed Core');
});
test('Beacon uses its own component and defense duration',async()=>{
 const {objectivePresentation}=await helpers,v=objectivePresentation({id:'beacon',route:'beacon',name:'Capital Beacon coupler',built:true,installed:[],progress:2,active:true,contested:true},{phase:'playing',cores:[]},data);assert.equal(v.steps.length,4);assert.equal(v.duration,45);assert(v.contested);assert(v.next.includes('Beacon core housing'));
});
test('published ordered objective status drives the checklist, while activation still needs a server win',async()=>{
 const {objectivePresentation}=await helpers,s={id:'ascension',route:'ascension',name:'Ascension assembly pad',team:'blue',built:false,installed:[],progress:30,active:true,objectiveStatus:{steps:[{id:'frame',label:'Server frame requirement',done:true},{id:'charge',label:'Server charge requirement',done:false},{id:'activate',label:'Activate and defend',done:true}]}},state={phase:'playing',cores:[]};
 let v=objectivePresentation(s,state,data);assert.equal(v.steps[0].done,true);assert.equal(v.next,'Server charge requirement');assert(!v.steps[2].done);state.phase='finished';state.winner='blue';state.reason=s.name;v=objectivePresentation(s,state,data);assert(v.steps.every(s=>s.done));
});
