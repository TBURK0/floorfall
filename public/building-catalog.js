// One authoritative, editable size/height/interior catalog. Each tile is 24 m by default.
// A "district" spans many tiles; large sites reserve 4–6 underlying land cells.
export const BUILDING_CATALOG={
 capitol_beacon:{templateTiles:[3,3],templateFloors:3,templateInterior:true,tiles:[1,1],floors:[1,1],height:[65,65],basementChance:0,interior:false,landmark:true},
 hospital:{tiles:[3,2],floors:[3,4],basementChance:.9,interior:true,landmark:true,style:'medical'},
 transit_hub:{tiles:[3,2],floors:[2,3],basementChance:.65,interior:true,landmark:true,style:'transit'},
 data_center:{tiles:[2,3],floors:[2,4],basementChance:.9,interior:true,landmark:true,style:'technical'},
 city_landmark:{tiles:[2,3],floors:[4,7],basementChance:.55,interior:true,landmark:true,style:'tower'},
 signal_core:{tiles:[2,2],floors:[2,3],basementChance:.5,interior:true,landmark:true,style:'technical'},
 industrial_landmark:{tiles:[2,3],floors:[2,3],basementChance:.6,interior:true,landmark:true,style:'industrial'},
 warehouse_hub:{tiles:[3,2],floors:[2,3],basementChance:.55,interior:true,landmark:true,style:'industrial'},
 factory:{tiles:[3,2],floors:[2,3],basementChance:.6,interior:true,landmark:true,style:'industrial'},
 fuel_depot:{tiles:[2,2],floors:[1,2],basementChance:.2,interior:true,style:'industrial'},
 power_substation:{tiles:[2,2],floors:[2,2],basementChance:.55,interior:true,style:'technical'},
 neighborhood_landmark:{tiles:[2,2],floors:[2,3],basementChance:.45,interior:true,landmark:true,style:'civic'},
 clinic:{tiles:[2,2],floors:[2,3],basementChance:.75,interior:true,style:'medical'},
 grocery:{tiles:[2,2],floors:[1,2],basementChance:.2,interior:true,style:'retail'},
 safehouse:{tiles:[1,1],floors:[2,2],basementChance:.85,interior:true,style:'residential'},
 garage:{tiles:[1,1],floors:[1,1],basementChance:.35,interior:true,style:'industrial'},
 detached_house:{tiles:[1,1],floors:[1,2],basementChance:.55,interior:true,style:'residential'},
 rowhouse:{tiles:[1,1],floors:[2,3],basementChance:.6,interior:true,style:'residential'},
 lowrise_apartment:{tiles:[1,1],floors:[3,4],basementChance:.65,interior:true,style:'residential'},
 corner_store:{tiles:[1,1],floors:[1,2],basementChance:.4,interior:true,style:'retail'},
 boarded_building:{tiles:[1,1],floors:[1,3],basementChance:.7,interior:true,style:'residential'},
 community_center:{tiles:[1,1],floors:[2,2],basementChance:.4,interior:true,style:'civic'},
 small_warehouse:{tiles:[2,1],floors:[1,2],basementChance:.4,interior:true,style:'industrial'},
 light_factory:{tiles:[2,2],floors:[1,2],basementChance:.4,interior:true,style:'industrial'},
 workshop:{tiles:[1,1],floors:[1,2],basementChance:.3,interior:true,style:'industrial'},
 industrial_office:{tiles:[1,1],floors:[2,4],basementChance:.45,interior:true,style:'industrial'},
 apartment_tower:{tiles:[1,2],floors:[5,8],basementChance:.65,interior:true,style:'tower'},
 office_tower:{tiles:[2,2],floors:[5,10],basementChance:.75,interior:true,style:'tower'},
 hotel:{tiles:[2,1],floors:[4,7],basementChance:.6,interior:true,style:'tower'},
 retail_block:{tiles:[2,1],floors:[2,3],basementChance:.35,interior:true,style:'retail'},
 parking_structure:{tiles:[2,2],floors:[3,4],basementChance:.3,interior:true,style:'industrial'},
 construction_site:{tiles:[2,2],floors:[2,4],basementChance:.4,interior:true,style:'industrial'},
 government_office:{tiles:[2,2],floors:[3,5],basementChance:.8,interior:true,style:'civic'},
 security_checkpoint:{tiles:[1,1],floors:[1,2],basementChance:.4,interior:true,style:'civic'},
 neighborhood_block:{tiles:[2,2],floors:[1,3],basementChance:.45,interior:true,style:'residential',subBuildings:[3,4]},
 residential_compound:{tiles:[2,3],floors:[2,3],basementChance:.6,interior:true,style:'residential',subBuildings:[3,5]},
 // Outdoor site types: floor-only geometry, with vegetation, scrap, benches or open water.
 small_park:{tiles:[2,2],outdoor:true,style:'park'},
 park:{tiles:[2,2],outdoor:true,style:'park'},
 riverbank:{tiles:[1,1],outdoor:true,style:'park'},
 plaza:{tiles:[2,2],outdoor:true,style:'plaza'},
 civic_plaza:{tiles:[2,2],outdoor:true,style:'plaza'},
 parking_lot:{tiles:[1,2],outdoor:true,style:'concrete'},
 vacant_lot:{tiles:[2,1],outdoor:true,style:'scrap'},
 storage_yard:{tiles:[2,2],outdoor:true,style:'scrap'},
 rail_siding:{tiles:[1,2],outdoor:true,style:'industrial'},
 monument:{tiles:[2,2],outdoor:true,style:'plaza'}
};
export function buildingSpec(type){
 return BUILDING_CATALOG[type]||{tiles:[1,1],floors:[1,2],basementChance:.25,interior:true,style:'generic'};
}
export const OPEN_SITE_TYPES=new Set(Object.keys(BUILDING_CATALOG).filter(k=>BUILDING_CATALOG[k].outdoor));
export const STYLE_PALETTE={
 residential:['#80796c','#a19a81','#7e8b85','#9b8678','#87817b'],
 industrial:['#687679','#746e68','#85755e','#677b80','#767c75'],
 medical:['#849390','#a3a19a','#6f888b'],
 civic:['#988c7b','#a59f90','#8a8d8d'],
 tower:['#657783','#737f8b','#707778','#7c8b8b'],
 retail:['#968776','#887d75','#7f8f88'],
 transit:['#7d898a','#8e8980','#717b7c'],
 technical:['#5f7c82','#829092','#77848b'],
 generic:['#879087','#8c8980'],
 park:['#566f54','#61795a'],plaza:['#858478'],concrete:['#666d6d'],scrap:['#776f61']
};
