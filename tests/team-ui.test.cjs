const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),data=require('../public/floorfall-data.json');
const helpers=import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync(path.join(__dirname,'../public/match-team-ui.js'))).toString('base64'));
const snapshot=()=>({phase:'playing',me:{id:'a',name:'Alpha',team:'blue',alive:false,position:[0,0,0],hands:null,back:null},players:[{id:'b',name:'Beta',team:'blue',alive:true,position:[3,0,0]}],teamStatus:{members:[{id:'a',name:'Alpha',alive:false,reason:'short materials'},{id:'b',name:'Beta',alive:true,reason:'alive'}],payment:{cost:data.bodyCost,shortage:{scrap:3}}},pending:[],carries:[],components:[],cores:[]});
test('death view uses server payment shortages and names living teammates',async()=>{
 const {teamPresentation}=await helpers,s=snapshot(),v=teamPresentation(s,data);assert(v.recovery.visible);assert(v.recovery.message.includes('Beta'));assert(v.recovery.shortage.includes('3 Scrap'));assert.equal(v.roster[0].status,'NEEDS MATERIALS');
 s.pending=[{player:'a',station:'pod',remaining:3.5,blocked:'enemy nearby'}];const job=teamPresentation(s,data);assert.equal(job.recovery.remaining,3.5);assert.equal(job.recovery.message,'Paused · enemy nearby');assert.equal(job.recovery.shortage,'');assert.equal(job.roster[0].status,'PAUSED');
 s.me.alive=true;s.teamStatus.members[0].alive=true;s.pending=[];assert.equal(teamPresentation(s,data).recovery.visible,false);
});
test('hand and two-person loads show server carriers without authorizing a transfer',async()=>{
 const {teamPresentation}=await helpers,s=snapshot();s.me.alive=true;s.me.hands='load';s.carries=[{id:'load',kind:'component',type:'beaconHousing',carriers:['a'],position:[0,0,0]}];let v=teamPresentation(s,data);assert(v.carry[0].warning);assert(v.carry[0].text.includes('WAITING FOR SECOND CARRIER'));
 s.carries[0].carriers.push('b');v=teamPresentation(s,data);assert(!v.carry[0].warning);assert(v.carry[0].text.includes('Beta 3m'));s.players[0].position=[4.8,0,0];assert(teamPresentation(s,data).carry[0].warning);
 s.carries[0].type='engine';s.carries[0].carriers=['a'];assert(teamPresentation(s,data).carry[0].text.includes('weapon unavailable'));s.me.hands=null;s.carries[0].carriers=[];assert.equal(teamPresentation(s,data).carry.length,0);
});
