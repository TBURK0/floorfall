const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const server=process.env.QA_URL?null:require('node:child_process').spawn(process.execPath,['server.js'],{cwd:require('node:path').resolve(__dirname,'..'),env:{...process.env,FLOORFALL_PERSIST:'0',PORT:'3127'},stdio:'ignore'});
 const browser=await chromium.launch({headless:true,...(process.env.QA_BROWSER?{executablePath:process.env.QA_BROWSER}:{}),args:['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--enable-unsafe-swiftshader']});
 let diagnosticPage;
 try{
  const page=await browser.newPage({viewport:{width:1100,height:750}}),errors=[];page.on('pageerror',e=>errors.push(e.message));diagnosticPage=page;page.setDefaultTimeout(30000);await page.bringToFront();
  await page.goto(process.env.QA_URL||(process.argv.includes('--district')?'http://127.0.0.1:3127/index.html?world=1&templates=1&district=1&room=FALL01':'http://127.0.0.1:3127/building-playtest.html?seed=floorfall-templates-5'),{waitUntil:'domcontentloaded',timeout:90000});
  await page.waitForURL('**/index.html?**');await page.waitForFunction(()=>window.buildingPlaytest?.ready,null,{timeout:90000});
  await page.evaluate(()=>window.buildingPlaytest.scene.visible=false);
  await page.locator('#start').click();await page.waitForFunction(()=>window.buildingPlaytest.playing);
  await page.waitForFunction(()=>!!document.pointerLockElement);await page.evaluate(()=>document.exitPointerLock());await page.waitForFunction(()=>!document.pointerLockElement);
  // Physics assertions need real controller frames, not a software GPU rendering the entire district.
  await page.evaluate(()=>window.buildingPlaytest.scene.visible=false);
  async function teleport(x,y,z,yaw=0){await page.evaluate(([x,y,z,yaw])=>{const p=window.buildingPlaytest.player;p.pos.set(x,y,z);p.vel.set(0,0,0);p.grounded=true;p.yaw=yaw;p.pitch=0;document.dispatchEvent(new Event('template-teleport'))},[x,y,z,yaw]);await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))}
  const manifest=await page.evaluate(()=>window.buildingPlaytest.manifest),names=manifest.buildings.filter(b=>!process.env.QA_CIVIC||b.gridSpan).map(b=>b.name);
  const warehouse=manifest.buildings.find(b=>b.templateId==='small_warehouse'),house=manifest.buildings.find(b=>b.templateId==='detached_house');
  for(const name of process.env.QA_FAST?[]:names){
   console.log('Entrance',name);
   await page.getByRole('button',{name,exact:true}).click();await page.evaluate(()=>document.activeElement.blur());
   const building=manifest.buildings.find(b=>b.name===name),target=building.z+building.depth/2-3;
   await page.keyboard.down('KeyW');await page.waitForFunction(z=>window.buildingPlaytest.player.pos.z<z,target,{timeout:30000});await page.keyboard.up('KeyW');
   await page.waitForFunction(()=>Math.hypot(window.buildingPlaytest.player.vel.x,window.buildingPlaytest.player.vel.z)<.1&&window.buildingPlaytest.player.grounded);
   await page.keyboard.press('Space');await page.waitForFunction(()=>window.buildingPlaytest.player.pos.y>1.85);await page.waitForFunction(()=>window.buildingPlaytest.player.grounded&&Math.abs(window.buildingPlaytest.player.pos.y)<.02,null,{timeout:90000});
   if(process.env.QA_SCREENSHOT){await page.evaluate(()=>{document.querySelector('#hud').style.visibility='hidden';window.buildingPlaytest.scene.visible=true});await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.screenshot({path:process.env.QA_SCREENSHOT.replace('.png','-'+name.replaceAll(' ','-')+'.png')});await page.evaluate(()=>{document.querySelector('#hud').style.visibility='visible';window.buildingPlaytest.scene.visible=false})}
   if(building.gridSpan){
    await page.keyboard.down('ShiftLeft');await page.keyboard.down('KeyW');
    try{await page.waitForFunction(z=>window.buildingPlaytest.player.pos.z<z,building.z-building.depth/2+6,{timeout:120000})}catch(e){console.error(building.name,await page.evaluate(()=>({pos:window.buildingPlaytest.player.pos,vel:window.buildingPlaytest.player.vel})));throw e}
    assert(await page.evaluate(()=>Math.hypot(window.buildingPlaytest.player.vel.x,window.buildingPlaytest.player.vel.z)>13),'unbroken long sprint route');
    await page.keyboard.up('KeyW');await page.keyboard.up('ShiftLeft');
   }
  }
  if(process.env.QA_SCREENSHOT){const capitol=manifest.buildings.find(b=>b.templateId==='capitol_beacon');await teleport(capitol.x,0,capitol.z+capitol.depth/2+40);await page.evaluate(()=>window.buildingPlaytest.player.pitch=.4);await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));await page.evaluate(()=>{document.querySelector('#hud').style.visibility='hidden';window.buildingPlaytest.scene.visible=true});await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.screenshot({path:process.env.QA_SCREENSHOT.replace('.png','-Capitol-exterior.png')});await page.evaluate(()=>{document.querySelector('#hud').style.visibility='visible';window.buildingPlaytest.scene.visible=false})}

  const ramps=await page.evaluate(()=>window.buildingPlaytest.manifest.navigation.ramps);
  for(const r of process.env.QA_CAMERA?[]:ramps){
   console.log('Ramp',JSON.stringify(r));
   const t=Math.max(0,1-5/Math.abs(r.z1-r.z0));
   await teleport(r.x,r.y0+(r.y1-r.y0)*t,r.z0+(r.z1-r.z0)*t);await page.keyboard.down('KeyW');
   try{await page.waitForFunction(h=>Math.abs(window.buildingPlaytest.player.pos.y-h)<.15,r.y1,{timeout:45000})}catch(e){console.error(await page.evaluate(()=>({pos:window.buildingPlaytest.player.pos,vel:window.buildingPlaytest.player.vel})));throw e}await page.keyboard.up('KeyW');
  }
  // The real acceleration/sprint/slide/jump controller runs in this map.
  await teleport(-160,0,0);await page.keyboard.down('KeyW');await page.waitForFunction(()=>Math.hypot(window.buildingPlaytest.player.vel.x,window.buildingPlaytest.player.vel.z)>8);
  await page.keyboard.down('ShiftLeft');await page.waitForFunction(()=>Math.hypot(window.buildingPlaytest.player.vel.x,window.buildingPlaytest.player.vel.z)>13);
  await page.keyboard.down('ControlLeft');await page.waitForFunction(()=>window.buildingPlaytest.player.slide===1);await page.keyboard.up('ControlLeft');await page.keyboard.up('ShiftLeft');await page.keyboard.up('KeyW');
  await teleport(-160,0,0);await page.keyboard.press('Space');await page.waitForFunction(()=>window.buildingPlaytest.player.pos.y>.6);await page.waitForFunction(()=>window.buildingPlaytest.player.grounded&&Math.abs(window.buildingPlaytest.player.pos.y)<.02,null,{timeout:90000});
  // New upper floors must also allow an ordinary jump without a head strike.
  for(const building of manifest.buildings.filter(b=>b.gridSpan)){
   const slot=manifest.slots.find(s=>s.buildingId===building.templateId&&s.id.endsWith('top-records'));
   await teleport(...slot.approach,Math.PI);await page.keyboard.press('Space');await page.waitForFunction(y=>window.buildingPlaytest.player.pos.y>y+1.85,slot.approach[1]);await page.waitForFunction(y=>window.buildingPlaytest.player.grounded&&Math.abs(window.buildingPlaytest.player.pos.y-y)<.02,slot.approach[1],{timeout:90000});
   if(process.env.QA_SCREENSHOT){await page.evaluate(()=>{document.querySelector('#hud').style.visibility='hidden';window.buildingPlaytest.scene.visible=true});await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await page.screenshot({path:process.env.QA_SCREENSHOT.replace('.png','-'+building.name.replaceAll(' ','-')+'-upper.png')});await page.evaluate(()=>{document.querySelector('#hud').style.visibility='visible';window.buildingPlaytest.scene.visible=false})}
  }
  // Capsule cannot run through a thin wall, and the eye stays outside it.
  const wallX=warehouse.x+warehouse.width/2;
  await teleport(wallX+1.5,0,warehouse.z,Math.PI/2);await page.keyboard.down('KeyW');await page.waitForFunction(x=>window.buildingPlaytest.player.pos.x<x+.7,wallX);await page.keyboard.up('KeyW');
  assert(await page.evaluate(x=>window.buildingPlaytest.player.pos.x>=x+.48&&window.buildingPlaytest.camera.position.x>x+.3,wallX));
  // Strong launches still stop beneath the raised ceiling and pitched roof.
  await teleport(house.x,0,house.z+house.depth/2-3);await page.evaluate(()=>{window.buildingPlaytest.player.vel.y=20;window.buildingPlaytest.player.grounded=false});
  await page.waitForFunction(()=>window.buildingPlaytest.player.pos.y>3&&window.buildingPlaytest.player.vel.y<=0);
  assert(await page.evaluate(h=>window.buildingPlaytest.camera.position.y<h-.1,house.height));
  const ridge=Math.max(...manifest.navigation.roofs.flatMap(r=>[r.y0,r.y1]));
  await teleport(warehouse.x,ridge-3.4,warehouse.z-2);await page.evaluate(()=>{window.buildingPlaytest.player.vel.y=12;window.buildingPlaytest.player.grounded=false});
  await page.waitForFunction(h=>window.buildingPlaytest.player.pos.y>h-2.5&&window.buildingPlaytest.player.vel.y<=0,ridge);
  assert(await page.evaluate(h=>window.buildingPlaytest.camera.position.y<h-.1,ridge),'pitched roof stops the capsule and camera');
  // Mouse spikes caused by pointer-lock transitions cannot flip the camera.
  await teleport(-160,0,0);await page.locator('#game').click({position:{x:600,y:350}});await page.waitForFunction(()=>document.pointerLockElement!==null);
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const rejected=await page.evaluate(()=>{const q=window.buildingPlaytest,old=q.player.yaw,ev=new MouseEvent('mousemove');Object.defineProperty(ev,'movementX',{value:10000});Object.defineProperty(ev,'movementY',{value:-10000});document.dispatchEvent(ev);return {same:old===q.player.yaw,count:q.cameraDebug.rejectedMouse}});
  assert(rejected.same&&rejected.count>0,JSON.stringify(rejected));await page.keyboard.press('KeyF');await page.waitForFunction(()=>window.buildingPlaytest.player.abilityCooldown>0);await page.evaluate(()=>document.exitPointerLock());
  // Physics assertions need real controller frames, not a software GPU rendering the entire district.
  await page.evaluate(()=>window.buildingPlaytest.scene.visible=false);
  // Chest contents and chamber return survive the controller integration.
  const chest=await page.evaluate(()=>window.buildingPlaytest.features.find(f=>f.id==='warehouse-basement'));
  await teleport(chest.approach[0],chest.approach[1],chest.approach[2]);await page.keyboard.press('KeyE');await page.waitForSelector('#yard-loot[open]');
  await page.locator('#yard-take').click();assert(await page.locator('#yard-take').isDisabled());assert(await page.evaluate(()=>Object.keys(window.buildingPlaytest.inventory).length>0));await page.locator('#yard-close').click();
  const chamber=await page.evaluate(()=>window.buildingPlaytest.features.find(f=>f.id==='warehouse-respawn'&&f.active)||window.buildingPlaytest.features.find(f=>f.kind==='respawn'&&f.active));
  await teleport(...chamber.approach);await page.keyboard.press('KeyE');assert(await page.evaluate(()=>window.buildingPlaytest.checkpoint!==null),JSON.stringify(await page.evaluate(()=>({camera:window.buildingPlaytest.camera.position,player:window.buildingPlaytest.player.pos,chamber:window.buildingPlaytest.features.find(f=>f.id==='warehouse-respawn'),hint:document.querySelector('#yard-hint').textContent}))));
  await teleport(warehouse.x,0,warehouse.z+warehouse.depth/2+3);await page.keyboard.press('KeyR');await page.waitForFunction(y=>Math.abs(window.buildingPlaytest.player.pos.y-y)<.02,chamber.position[1]);
  assert.equal(await page.evaluate(()=>window.buildingPlaytest.retro.dimensions.height),540);
  assert.equal(await page.evaluate(()=>getComputedStyle(document.querySelector('#game')).imageRendering),'auto');
  await page.keyboard.press('F9');assert.equal(await page.evaluate(()=>window.buildingPlaytest.retro.enabled),false);await page.keyboard.press('F9');
  assert.equal(await page.evaluate(()=>window.buildingPlaytest.scene.children.filter(o=>o.isPointLight).length),8);
  assert.deepEqual(errors,[]);
  await page.evaluate(()=>window.buildingPlaytest.scene.visible=true);await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  if(process.env.QA_SCREENSHOT)await page.screenshot({path:process.env.QA_SCREENSHOT});
  console.log('PASS template exploration:',process.env.QA_FAST?0:names.length,'entrances and full-height jumps,',process.env.QA_CAMERA?0:ramps.length,'ramp landings; upper-floor headroom; real sprint, slide, jump, ability; wall/ceiling camera checks; mouse spike rejection; loot/chamber; PS2 540p.');
 }catch(error){console.error('Traversal diagnostics',await diagnosticPage?.evaluate(()=>{const q=window.buildingPlaytest;return {position:q?.player.pos.toArray(),velocity:q?.player.vel.toArray(),grounded:q?.player.grounded,playing:q?.playing,sceneVisible:q?.scene.visible,focus:document.activeElement.tagName,visibility:document.visibilityState,locked:!!document.pointerLockElement}}).catch(()=>null));throw error}finally{server?.kill();await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
