// Screenshot the actual reference-house geometry and PBR material renderer,
// without the rest of the procedural city. Run via GH Actions or locally.
'use strict';
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const OUT=path.resolve(__dirname,'../visual-qa');
const BASE=process.env.QA_URL||'http://127.0.0.1:3100/house-showroom.html?ci=1&materials=low';
const shots=[
 ['street','day','01-showroom-street-day.png'],
 ['front','dusk','02-showroom-porch-dusk.png'],
 ['living','day','03-showroom-living-day.png'],
 ['kitchen','day','04-showroom-kitchen-day.png'],
 ['upstairs','dusk','05-showroom-upstairs-dusk.png'],
 ['cellar','night','06-showroom-cellar-night.png'],
 ['roof','day','07-showroom-roof-day.png']
];
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});
 const browser=await chromium.launch({headless:true,args:[
 '--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--enable-unsafe-swiftshader',
 '--disable-dev-shm-usage','--no-sandbox'
 ]});
 const page=await browser.newPage({viewport:{width:960,height:600},deviceScaleFactor:1});
 const errors=[],out=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,400))});
 try{
  await page.goto(BASE,{waitUntil:'domcontentloaded',timeout:45000});
  await page.waitForFunction(()=>window.__OTW_HOUSE_SHOWROOM__?.ready,null,{timeout:90000});
  await page.waitForTimeout(1100);
  for(const [view,light,file] of shots){
   const ok=await page.evaluate(({view,light})=>{
    const qa=window.__OTW_HOUSE_SHOWROOM__;
    return qa.setShot(view)&&qa.setLighting(light);
   },{view,light});
   assert.ok(ok,'shot must exist '+file);
   await page.waitForTimeout(450);
   console.log('Capturing WebGL canvas:',file);
   const result=await page.evaluate(()=>{
    const qa=window.__OTW_HOUSE_SHOWROOM__;
    return {render:qa.renderInfo,geometry:qa.geometry};
   });
   // Playwright's native Chromium capture avoids a blocking WebGL readPixels /
   // canvas.toDataURL synchronization in software-rendered CI environments.
   const bytes=await page.locator('#showroom').screenshot({timeout:45000,animations:'disabled'});
   assert.ok(bytes.length>15000,'unexpectedly tiny screenshot '+file+' '+bytes.length+' bytes');
   assert.ok(result.render.calls>0&&result.render.triangles>3000,'WebGL draw calls/triangles required');
   assert.ok(result.geometry.interiorParts>300&&result.geometry.exteriorParts>250,
    'using actual source residential reference building');
   fs.writeFileSync(path.join(OUT,file),bytes);
   out.push({file,view,light,bytes:bytes.length,...result.render,geometry:result.geometry});
  }
  assert.ok(new Set(out.map(x=>x.bytes)).size>=5,'visual presets must produce distinct images');
  assert.deepEqual(errors,[],'runtime JS exceptions must be absent');
  console.log('SHOWROOM VISUAL QA PASSED:',JSON.stringify(out,null,2));
  fs.writeFileSync(path.join(OUT,'showroom-metrics.json'),JSON.stringify({status:'passed',screenshots:out,errors},null,2));
 }catch(e){
  fs.writeFileSync(path.join(OUT,'showroom-metrics.json'),JSON.stringify({status:'failed',exception:String(e),screenshots:out,errors},null,2));
  await page.screenshot({path:path.join(OUT,'showroom-failure.png'),fullPage:true}).catch(()=>{});
  throw e;
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
