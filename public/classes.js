// Class data lives independently from the movement/camera baseline.
// Add future roles here and implement their F ability in useClassAbility (movement.js).
export const CLASS_DEFS = Object.freeze({
  basic: Object.freeze({
    id:'basic',name:'BASIC',title:'The Generalist',color:'#d1c4ac',
    description:'Your original Playtest 14 movement. No stat changes or tradeoffs.',
    passive:'Baseline movement and camera, unchanged.',
    abilityName:'Momentum Step',abilityDescription:'F · Short directional burst, including a small hop.',
    cooldown:4.5,airControlMultiplier:1,wallLiftMultiplier:1
  }),
  crafter: Object.freeze({
    id:'crafter',name:'CRAFTER',title:'The Builder',color:'#83d7ba',
    description:'Build traversal tools and make routes for the squad.',
    passive:'Standard movement; utility comes from your equipment.',
    abilityName:'Field Launch Pad',abilityDescription:'F · Place a temporary launch pad ahead of you.',
    cooldown:9,airControlMultiplier:1,wallLiftMultiplier:1
  }),
  fighter: Object.freeze({
    id:'fighter',name:'FIGHTER',title:'The Vanguard',color:'#ee9d7c',
    description:'Commit to forward pressure and aggressive repositioning.',
    passive:'Standard movement; a more forceful active burst.',
    abilityName:'Breach Rush',abilityDescription:'F · Powerful forward charge with short momentum protection.',
    cooldown:7,airControlMultiplier:1,wallLiftMultiplier:1
  }),
  acrobat: Object.freeze({
    id:'acrobat',name:'ACROBAT',title:'The Free Runner',color:'#9cb8ff',
    description:'Specializes in air control, rapid aerial repositioning and wall traversal.',
    passive:'25% stronger air steering, 15% higher wall rebounds.',
    abilityName:'Air Dash',abilityDescription:'F · Directional midair dash. Jump or launch first.',
    cooldown:5.5,airControlMultiplier:1.25,wallLiftMultiplier:1.15
  })
});
export const DEFAULT_CLASS_ID='basic';
export function getClass(id){return CLASS_DEFS[id]||CLASS_DEFS[DEFAULT_CLASS_ID]}
