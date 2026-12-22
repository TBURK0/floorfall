export function createEntryVisuals({THREE,scene,obstacles}){
 const entries=new Map(),geometry=new THREE.BoxGeometry(1,1,1),steel=new THREE.MeshStandardMaterial({color:'#536873',metalness:.4,roughness:.85}),dark=new THREE.MeshStandardMaterial({color:'#293a43',roughness:.9}),amber=new THREE.MeshBasicMaterial({color:'#e1b883'}),green=new THREE.MeshBasicMaterial({color:'#9cddbf'});
 function part(group,material,x,y,z,w,h,d){const m=new THREE.Mesh(geometry,material);m.position.set(x,y,z);m.scale.set(w,h,d);group.add(m);return m}
 function render(snapshot){
  for(const e of snapshot){
   let item=entries.get(e.id);if(!item){
    const b=e.box,g=new THREE.Group();g.name='service-entry:'+e.id;g.position.set(b.x,b.yMin,b.z);const h=b.yMax-b.yMin;
    const leaf=part(g,steel,0,h/2,0,b.w,h,b.d),seam=part(g,dark,0,h/2,-b.d/2-.005,.08,h,.015);
    const lamp=part(g,amber,0,h+.1,0,b.w+.2,.1,b.d+.1);
    for(const s of [-1,1])part(g,dark,s*(b.w/2+.04),h/2,0,.08,h,b.d+.05);
    const panel=part(g,dark,b.w*.28,1.25,-b.d/2-.04,.32,.46,.08);part(panel,amber,0,0,-.05,.17,.2,.02);
    const obstacle={...b,h:b.yMax,entryId:e.id};item={g,leaf,seam,panel,lamp,obstacle,closed:false};entries.set(e.id,item);scene.add(g);
   }
   const closed=!e.opened;item.g.userData.opened=e.opened;item.leaf.visible=closed;item.seam.visible=closed;item.panel.visible=closed;item.lamp.material=closed?amber:green;
   if(closed!==item.closed){if(closed)obstacles.push(item.obstacle);else{const i=obstacles.indexOf(item.obstacle);if(i!==-1)obstacles.splice(i,1)}item.closed=closed}
  }
 }
 return {render,get blockers(){return [...entries.values()].filter(e=>e.closed).map(e=>e.leaf)}};
}
