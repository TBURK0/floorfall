// Crystal: personal physical reserve (see Floorfall design doc).
// Level 0..100 scales movement; 50 = unchanged Playtest 14 baseline feel.
// Heat Syringe burns crystal for a short boost.
export const CRYSTAL={start:50,max:100,syringeCost:15,syringeTime:6,syringeBoost:.25};
export function createCrystal(level=CRYSTAL.start){return {level,heat:0}}
export function crystalMultiplier(c){return .8+.4*c.level/CRYSTAL.max+(c.heat>0?CRYSTAL.syringeBoost:0)}
export function useSyringe(c){if(c.level<CRYSTAL.syringeCost)return false;c.level-=CRYSTAL.syringeCost;c.heat=CRYSTAL.syringeTime;return true}
export function tickCrystal(c,dt){c.heat=Math.max(0,c.heat-dt)}
