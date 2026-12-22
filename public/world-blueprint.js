import {buildWorldLayout} from './world-layout.js';

// Metadata-only blueprint. One land cell is a tile; a site owns one or more
// cells, and a site can contain multiple separate building models.
export const WORLD_CHUNK_CELLS=6;
export function buildWorldBlueprint(map,seed=map.seed,chunkCells=WORLD_CHUNK_CELLS){
 if(!map||!Array.isArray(map.tiles)||!Number.isFinite(map.tileMeters))throw Error('A generated world map is required');
 if(!Number.isInteger(chunkCells)||chunkCells<2)throw Error('Invalid chunk size');
 const layout=buildWorldLayout(map,seed),T=map.tileMeters,n=map.diameter,mid=(n-1)/2;
 const chunks=new Map(),terrain=[],sites=layout.sites,buildings=layout.buildings;
 const findChunk=(x,z)=>{
  const cx=Math.floor(x/chunkCells),cz=Math.floor(z/chunkCells),key=cx+','+cz;
  if(!chunks.has(key))chunks.set(key,{key,cx,cz,tiles:[],sites:[],buildings:[]});
  return chunks.get(key);
 };
 for(const t of layout.tiles){
  if(!t)continue;
  const cell={...t,worldX:(t.x-mid)*T,worldZ:(t.z-mid)*T};
  terrain.push(cell);findChunk(t.x,t.z).tiles.push(cell);
 }
 for(const site of sites){
  const centerX=site.tileMinX+(site.tilesX-1)*.5,centerZ=site.tileMinZ+(site.tilesZ-1)*.5;
  findChunk(centerX,centerZ).sites.push(site);
 }
 for(const building of buildings){
  const x=building.worldX/T+mid,z=building.worldZ/T+mid;
  findChunk(x,z).buildings.push(building);
 }
 const counters={
  road:layout.terrainStats.roads,bridge:layout.terrainStats.bridge,
  water:layout.terrainStats.water,park:layout.terrainStats.park,
  filler:sites.filter(s=>!s.essential&&!s.outdoor).length,
  essential:sites.filter(s=>s.essential).length,
  sites:sites.length,buildings:buildings.length,
  multiBlock:sites.filter(s=>s.tilesX*s.tilesZ>=4).length,
  housingBlocks:sites.filter(s=>s.type==='neighborhood_block').length
 };
 return {
  seed:String(seed),map,layout,diameter:n,tileMeters:T,chunkCells,
  lots:terrain,sites,buildings,chunks,counters,chunkCount:chunks.size,
  getChunk(cx,cz){return chunks.get(cx+','+cz)||null},
  getLot(x,z){if(!Number.isInteger(x)||!Number.isInteger(z)||x<0||z<0||x>=n||z>=n)return null;return layout.tiles[z*n+x]},
  getSite(id){return layout.getSite(id)}
 };
}
