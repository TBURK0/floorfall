'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const {createIpLimiter,LIMITS,WINDOW_MS,MAX_IPS}=require('../lib/floorfall-limits.cjs');
test('IP limits share a transport address across tokens and ignore spoofed forwarding headers',()=>{
 let now=0;const allow=createIpLimiter(()=>now),req={socket:{remoteAddress:'192.0.2.1'},headers:{}};
 for(let i=0;i<LIMITS.join;i++){req.headers.authorization='Bearer '+i;req.headers['x-forwarded-for']='198.51.100.'+i;assert(allow(req,'join'))}
 assert.equal(allow(req,'join'),false);assert(allow(req,'read'));assert(allow({socket:{remoteAddress:'192.0.2.2'}},'join'));
 now=WINDOW_MS;assert(allow(req,'join'));
});
test('IP accounting has a fixed memory bound and expires idle addresses',()=>{
 let now=0;const allow=createIpLimiter(()=>now);for(let i=0;i<MAX_IPS;i++)assert(allow({socket:{remoteAddress:'test-'+i}},'read'));
 assert.equal(allow({socket:{remoteAddress:'overflow'}},'read'),false);assert(allow({socket:{remoteAddress:'test-0'}},'read'));
 now=WINDOW_MS;assert(allow({socket:{remoteAddress:'overflow'}},'read'));
});
