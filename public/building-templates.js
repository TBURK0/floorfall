import {BUILDING_CATALOG} from './building-catalog.js';

// Pending entries are design briefs, never advertised as built templates.
const purposes={
 capitol_beacon:'Citywide evacuation relay and exposed final objective',
 hospital:'Triage, treatment wards and secured medical recovery floors',
 transit_hub:'Ticket concourse, platforms and underground service circulation',
 data_center:'Server halls, cooling plant and secure technician access',
 city_landmark:'Public atrium, vertical civic circulation and skyline marker',
 signal_core:'Protected relay machinery and maintenance access',
 industrial_landmark:'Large production machinery and overhead inspection routes',
 warehouse_hub:'Multiple loading bays, bulk freight and dispatch mezzanines',
 factory:'Assembly lines, material staging and separated worker circulation',
 fuel_depot:'Tank apron, pump controls and protected service shelter',
 power_substation:'Switchgear yard, control room and cable basement',
 neighborhood_landmark:'Communal gathering hall and local emergency coordination',
 clinic:'Small treatment bays, pharmacy and optional recovery chamber',
 grocery:'Sales aisles, refrigeration, checkout and receiving stockroom',
 safehouse:'Defensible rest space, supplies and concealed recovery room',
 garage:'Vehicle service bays, inspection trench and tool storage',
 detached_house:'Living/kitchen space, sleeping suite and household storage',
 rowhouse:'Narrow street entry, stacked domestic rooms and rear escape',
 lowrise_apartment:'Shared stairs, repeated homes and utility cellar',
 corner_store:'Readable retail aisles, checkout and secure stockroom',
 boarded_building:'Abandoned domestic shell with breached access and sealed zones',
 community_center:'Assembly hall, service rooms and emergency aid station',
 small_warehouse:'Freight receiving, pallet storage, basement plant and upper dispatch gallery',
 light_factory:'Workshop floor, component storage and maintenance gallery',
 workshop:'Repair benches, machine tools and spare-parts storage',
 industrial_office:'Dispatch desks, records and production overlook',
 apartment_tower:'Vertical residential circulation and repeated living clusters',
 office_tower:'Lobby, flexible office plates and technical service floors',
 hotel:'Reception, shared corridors, guest rooms and laundry basement',
 retail_block:'Connected storefronts with shared receiving access',
 parking_structure:'Vehicle ramps, parking decks and service core',
 construction_site:'Unfinished floor plates, scaffolds and material staging',
 government_office:'Public processing counters, archives and secure administration',
 security_checkpoint:'Inspection lanes, control shelter and impound storage',
 neighborhood_block:'Clustered homes with shared courtyard and multiple escapes',
 residential_compound:'Perimeter housing, central services and communal recovery space',
 small_park:'Sheltered paths and park-maintenance cache',park:'Open green relief and service shelter',
 riverbank:'Flood-edge route and salvage caches',plaza:'Open gathering space with utility kiosks',
 civic_plaza:'Civic approach, landmark sightlines and emergency kiosks',
 parking_lot:'Vehicle lanes, abandoned cars and maintenance cache',
 vacant_lot:'Rubble, salvage and limited temporary cover',storage_yard:'Outdoor freight stacks and guarded dispatch hut',
 rail_siding:'Rail loading apron, cargo lines and signal equipment',monument:'Civic focal object and concealed maintenance access'
};
const recovery=new Set(['hospital','clinic','safehouse','community_center','residential_compound','small_warehouse','warehouse_hub','security_checkpoint','capitol_beacon','government_office','transit_hub','city_landmark']);
export const BUILDING_TEMPLATES=Object.entries(BUILDING_CATALOG).map(([id,spec])=>({
 id,status:['small_warehouse','clinic','safehouse','garage','workshop','rowhouse','grocery','community_center','lowrise_apartment','industrial_office','capitol_beacon','government_office','hospital','transit_hub','data_center','city_landmark'].includes(id)?'playable-template':['detached_house','corner_store'].includes(id)?'basic-template':'pending',
 purpose:purposes[id],floorRange:spec.templateFloors?[spec.templateFloors,spec.templateFloors]:spec.floors||[0,0],basementChance:spec.basementChance||0,
 reservations:{loot:['detached_house','corner_store'].includes(id)?1:id==='clinic'?2:id==='government_office'?6:spec.outdoor?1:spec.landmark?6:3,respawn:recovery.has(id)?{count:id==='hospital'?2:1,chance:id==='hospital'?.8:['clinic','safehouse'].includes(id)?.65:id==='community_center'?.55:.5}:null,special:{count:1,chance:.35}},
 designRule:'Reserve support, standing access, headroom and routes before dressing; optional absence never permits filling the reserved volume.'
}));
