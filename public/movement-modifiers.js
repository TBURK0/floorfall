// Match snapshots already combine crystal, equipment and carrying penalties.
export function movementModifiers(mode,matchStats={},sandboxStats={}){
 if(mode==='match')return {speed:matchStats.speed??1,jump:matchStats.jump??1,sprint:1,cling:matchStats.cling==='unlimited'?Infinity:matchStats.cling||0,jetBursts:matchStats.jetBursts||0,airJumps:matchStats.airJumps||0};
 if(mode==='world')return {speed:1,jump:1,sprint:1,cling:0,jetBursts:0,airJumps:0};
 return {speed:1,jump:1,sprint:1,cling:0,jetBursts:0,airJumps:0,...sandboxStats};
}
export function applyWallCling(player,limit,dt){
 player.clingLeft=Math.max(0,limit-player.clingUsed);
 if(player.clingLeft<=0||player.vel.y>0)return false;
 player.vel.y=0;player.clingUsed+=Math.min(dt,player.clingLeft);player.clingLeft=Math.max(0,limit-player.clingUsed);return true;
}
