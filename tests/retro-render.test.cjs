// node tests/retro-render.test.cjs
// PS-era visual rendering controls use original shader art, not ripped assets.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../public');
const js=fs.readFileSync(path.join(root,'retro-render.js'),'utf8').replaceAll('export ','');
let disposed=0;const madeMaterials=[],madeTargets=[];
class Vector2{constructor(x,y){this.set(x,y)}set(x,y){this.x=x;this.y=y}}
class Scene{constructor(){this.children=[]}add(o){this.children.push(o)}}
class Cam{}
class Geometry{dispose(){disposed++}}
class Material{constructor({uniforms,vertexShader,fragmentShader}){this.uniforms=uniforms;this.vertexShader=vertexShader;this.fragmentShader=fragmentShader;madeMaterials.push(this)}dispose(){disposed++}}
class Mesh{constructor(g,m){this.geometry=g;this.material=m}}
class Target{constructor(w,h,options){this.width=w;this.height=h;this.options=options;this.texture={};this.disposed=false;madeTargets.push(this)}dispose(){disposed++;this.disposed=true}}
const THREE={Vector2,Scene,OrthographicCamera:Cam,PlaneGeometry:Geometry,ShaderMaterial:Material,Mesh,
 WebGLRenderTarget:Target,NearestFilter:1,LinearFilter:3,RGBAFormat:2,SRGBColorSpace:'srgb',NoToneMapping:0};
const maker=Function('THREE',js+'\nreturn createRetroRenderer;')(THREE);
const calls=[];
const renderer={toneMapping:7,toneMappingExposure:1.44,info:{render:{calls:0,triangles:0}},
 setRenderTarget:x=>calls.push(['target',x?.width||0]),
 clear:()=>calls.push(['clear']),render:(s,c)=>{
  renderer.info.render.calls=s===scene?12:1;
  renderer.info.render.triangles=s===scene?4800:2;
  calls.push(['render',s.constructor.name]);
 }};
const effect=maker(THREE,renderer,{enabled:true,height:288});
effect.resize(1280,720);assert.deepEqual(effect.dimensions,{width:512,height:288});
const scene=new Scene(),camera=new Cam();
effect.draw(scene,camera);
assert.equal(effect.frames,1);
assert.equal(effect.stats.calls,12,'stats must show true 3D scene draw calls');
assert.equal(effect.stats.triangles,4800,'stats must ignore fullscreen two triangles');
assert.equal(calls.filter(x=>x[0]==='render').length,2,'scene + pixel shader must both render');
assert.equal(renderer.toneMapping,7,'normal renderer tone mapping restored');
assert.equal(renderer.toneMappingExposure,1.44,'normal exposure restored');
effect.setEnabled(false);calls.length=0;effect.draw(scene,camera);
assert.equal(calls.filter(x=>x[0]==='render').length,1,'hi-res view bypasses postprocess');
effect.setEnabled(true);effect.resize(900,900);
assert.deepEqual(effect.dimensions,{width:288,height:288});
effect.dispose();
assert.ok(disposed>=4,'render targets and shader resources must be disposed');
assert.ok(js.includes('bayer(')&&js.includes('texture2D('),'shader must perform color dither');
assert.equal(madeMaterials[0].uniforms.uLevels.value,22,'legacy palette unchanged');
const ps2=maker(THREE,renderer,{height:540,profile:'ps2'});ps2.resize(1280,720);
assert.deepEqual(ps2.dimensions,{width:960,height:540});
assert.equal(madeMaterials.at(-1).uniforms.uLevels.value,128);
assert.equal(madeMaterials.at(-1).uniforms.uStrength.value,.12);
assert.equal(madeMaterials.at(-1).uniforms.uPixelSnap.value,0);
assert.equal(madeTargets.at(-1).samples,4);
assert.equal(madeTargets.at(-1).options.magFilter,THREE.LinearFilter);
ps2.dispose();
console.log('PASS PS-era retro renderer: 288p aspect, dither, toggles, A/B safety and GPU cleanup');
