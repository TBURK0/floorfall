// Real Chromium WebGL screenshot run against the playable 3D game.
// Run: npm install --no-save playwright && npx playwright install chromium
//      node server.js                 (separate terminal)
//      node tests/house-visual-browser.test.cjs
'use strict';
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const OUT=path.resolve(__dirname,'../visual-qa');
const BASE=process.env.QA_URL||'http://127.0.0.1:3100/index.html?world=1&house=1&visual=1&seed=house-visual-21';
const SHOTS=[
 {view:'street',light:'day',name:'01-street-day.png'},
 {view:'front',light:'dusk',name:'02-porch-dusk.png'},
 {view:'living',light:'day',name:'03-living-day.png'},
 {view:'kitchen',light:'day',name:'04-kitchen-day.png'},
 {view:'upstairs',light:'dusk',name:'05-upstairs-dusk.png'},
 {view:'cellar',light:'night',name:'06-cellar-night.png'},
 {view:'roof',light:'day',name:'07-roof-day.png'}
];
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});
 const errors=[],browser=await chromium.launch({headless:true,args:[
  '--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--enable-unsafe-swiftshader',
  '--disable-dev-shm-usage','--no-sandbox'
 ]});
 const page=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1});
 page.on('pageerror',e=>errors.push('BROWSER: '+e.message));
 page.on('console',m=>{if(m.type()==='error')errors.push('CONSOLE: '+m.text().slice(0,300))});
 const results=[];
 try{
  await page.goto(BASE,{waitUntil:'domcontentloaded',timeout:45000});
  await page.waitForFunction(()=>window.__OTW_HOUSE_VISUAL_QA__?.ready,null,{timeout:90000});
  const start=page.locator('#start');
  await start.waitFor({state:'visible',timeout:90000});
  await start.click();
  await page.waitForFunction(()=>window.__OTW_HOUSE_VISUAL_QA__?.active,null,{timeout:20000});
  await page.waitForTimeout(2200); // local textures, shadow maps & CC0 furniture
  for(const shot of SHOTS){
   const updated=await page.evaluate(({view,light})=>{
    const api=window.__OTW_HOUSE_VISUAL_QA__;
    return api.setShot(view)&&api.setLighting(light);
   },shot);
   assert.ok(updated,'missing camera/light preset '+shot.name);
   await page.waitForTimeout(550);
   const pixels=await page.evaluate(()=>window.__OTW_HOUSE_VISUAL_QA__.capture());
   assert.ok(pixels.startsWith('data:image/png;base64,'),'Game renderer PNG output');
   const image=Buffer.from(pixels.slice('data:image/png;base64,'.length),'base64');
   assert.ok(image.length>15000,'render is unexpectedly blank or tiny: '+shot.name+' ('+image.length+' bytes)');
   fs.writeFileSync(path.join(OUT,shot.name),image);
   const info=await page.evaluate(()=>{
    const a=window.__OTW_HOUSE_VISUAL_QA__;
    return {renderInfo:a.renderInfo,camera:a.lastRender};
   });
   assert.ok(info.renderInfo.calls>0&&info.renderInfo.triangles>1000,'real 3D scene rendered');
   results.push({...shot,bytes:image.length,drawCalls:info.renderInfo.calls,triangles:info.renderInfo.triangles});
  }
  const distinct=new Set(results.map(x=>x.bytes));
  assert.ok(distinct.size>=4,'different camera/light renders should differ');
  assert.equal(errors.length,0,'unexpected Javascript runtime errors: '+errors.join('; '));
  console.log('VISUAL QA PASS '+JSON.stringify({url:BASE,screenshots:results},null,2));
  fs.writeFileSync(path.join(OUT,'metrics.json'),JSON.stringify({status:'passed',url:BASE,screenshots:results,errors},null,2));
 }catch(error){
  fs.writeFileSync(path.join(OUT,'metrics.json'),JSON.stringify({status:'failed',url:BASE,errors,exception:String(error),screenshots:results},null,2));
  await page.screenshot({path:path.join(OUT,'failure-browser.png'),fullPage:true}).catch(()=>{});
  throw error;
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
