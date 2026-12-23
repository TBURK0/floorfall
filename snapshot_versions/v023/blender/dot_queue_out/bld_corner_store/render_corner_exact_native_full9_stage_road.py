"""Corner exact native nine 1920 review views, unchanged package; context stage in memory only."""
import bpy,hashlib,json,math,ast,shutil,struct
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_sump_lantern_market_r4_supported_crate_source';OLD=P.parent/'candidate_sump_lantern_market_r2_exact'
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'corner_store_native.blend':'a63746e9050e4f9c6fe3064d59e61c6369bf8acbfbf5bbf306b0fa34b7e4af41','corner_store_shell.fbx':'e78a5b5548810af6f7d03a84459f58857a88936c5f015bc7be8b4d649d3ab639','corner_store_interior.fbx':'a16768e103b81f74e1b2ab4a09bebef9f388ec883914e3ba03cae05d37f5f351','manifest.json':'250175249751335d1c32c4328a5d7894c7f37641c3291f392b4ef6bec3262218','NATIVE_REOPEN_QA.json':'16a4f0cf19e746dd58d45caf345f7d4b8bf233214e553f81202692af05b14180','REIMPORT_QA_EXACT.json':'bc1a7522b0f8749067719d6526712714b7ca91bfee0ed5978365f11a8c5097e8'}
assert all(hashfile(P/k)==v for k,v in pins.items())
assert hashfile(SRC/'source_sump_lantern_market_r4_supported_crate.py')=='f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d'
assert hashfile(OLD/'render_sump_lantern_market_r2_corrected.py')=='11773516fe009ac27b9e01e6180724d1ef2b13c3e059877a256c737148a5600e'
manifest=json.loads((P/'manifest.json').read_text());qa=json.loads((P/'REIMPORT_QA_EXACT.json').read_text());assert qa['status']=='PASS' and not qa['failures']
for n,r in manifest['source_texture_records'].items():assert hashfile(P/n)==r['sha256'] and (P/n).stat().st_size==r['bytes']
assert shutil.disk_usage(P).free>10.8*2**30
O=P/'exact_native_full9_1920_stage_road';assert not O.exists();O.mkdir()
bpy.ops.wm.open_mainfile(filepath=str(P/'corner_store_native.blend'));sc=bpy.context.scene
orig={o.name:o for o in sc.objects if o.type=='MESH'};assert set(orig)==set(manifest['mesh_audit']) and len(orig)==3219
for o in orig.values():o.data.calc_loop_triangles()
assert sum(len(o.data.loop_triangles) for o in orig.values())==476590
# Exact native material IDs reused for identical prior review-only context; no new building or shader edits.
matnames={'C':'Market neutral pitted concrete005','C2':'Market neutral worn concrete007','RIB':'Weathered ribbed cement','M':'Rusty metal','PAT':'Reclaimed green steel','CORR':'Oxidized corrugation','WET':'Actual basin rainwater','GLASS':'Dead glass','DARK':'Recess darkness'}
globals().update({k:bpy.data.materials[v] for k,v in matnames.items()})
groups={};lights=manifest['lights'];H=3.60;SX=6.02;N=6.04;UF=-9.30
tree=ast.parse((SRC/'source_sump_lantern_market_r4_supported_crate.py').read_text(encoding='utf8'))
# ROAD is the single historical review-only material absent from the exact native. Reconstruct verbatim from original source helper and exact CC0 source maps.
REPO=P.parents[3]
roadpins={'blender/dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png':'9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a','blender/dot_queue_out/mat_wet_cracked_asphalt/input_nor_gl.png':'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e','blender/dot_queue_out/mat_wet_cracked_asphalt/input_rough.png':'778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
assert all(hashfile(REPO/k)==v for k,v in roadpins.items())
def pinned(f):
 f=Path(f);key=f.relative_to(REPO).as_posix();assert key in roadpins and hashfile(f)==roadpins[key];return f
original_material=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='material'];assert len(original_material)==1
exec(compile(ast.Module(body=original_material,type_ignores=[]),str(SRC/'source_sump_lantern_market_r4_supported_crate.py')+' stage-only road material','exec'),globals())
assert 'Photo Asphalt02 true calibrated' not in bpy.data.materials
ROAD=material('Photo Asphalt02 true calibrated',(.08,.10,.08),.58,0,{'diff':REPO/'blender/dot_queue_out/bld_rail_siding/candidate_dead_rail_canyon_r2/asphalt02_calibrated_albedo.png','nor_gl':REPO/'blender/dot_queue_out/mat_wet_cracked_asphalt/input_nor_gl.png','rough':REPO/'blender/dot_queue_out/mat_wet_cracked_asphalt/input_rough.png'},2.8)
helper_names={'mesh','box','beam','tube','cable','slab','seg','opened','rail'}
helpers=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in helper_names]
literals=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('V','F') for t in n.targets)]
assert len(helpers)==9 and len(literals)==2
exec(compile(ast.Module(body=literals+helpers,type_ignores=[]),str(SRC/'source_sump_lantern_market_r4_supported_crate.py')+' context helpers only','exec'),globals())
# Recover exact original bag template from approved native ground donor group and known prior source anchor/rot.
bag=[o for n,o in orig.items() if n.startswith('CC0_Junk_Bags_033_')];assert len(bag)==2
old_stock=next(r for r in manifest['donor_used'] if r['tag']=='CC0_Junk_Bags_033');assert old_stock['at']==[-7.1,-9.15,0]
inv=(Matrix.Translation(Vector(old_stock['at']))@Matrix.Rotation(.14,4,'Z')).inverted()
bag_templates=[]
for ob in bag:
 d=ob.data.copy();d.transform(inv@ob.matrix_world);bag_templates.append(d)
def stock(role,group,at,rot=0):
 assert role=='review' and group=='Junk_Bags'
 for i,d in enumerate(bag_templates):
  me=d.copy();me.transform(Matrix.Translation(Vector(at))@Matrix.Rotation(rot,4,'Z'));o=bpy.data.objects.new('ReviewRecoveredExactBag_'+str(i),me);sc.collection.objects.link(o)
# Prior context/lighting/camera framing copied verbatim, plus one already accepted upper-stock support view.
marker='# Context only: authentic geometry'
tail=marker+(OLD/'render_sump_lantern_market_r2_corrected.py').read_text(encoding='utf8').split(marker)[1]
tail=tail.replace("sc.render.resolution_x=640;sc.render.resolution_y=360","sc.render.resolution_x=1920;sc.render.resolution_y=1080")
tail=tail.replace("('stair_route',(SX,N+.38,H+1.68),(SX,1.15,1.6),22)]","('stair_route',(SX,N+.38,H+1.68),(SX,1.15,1.6),22),('upper_stock_support',(SX,6.68,H+1.68),(8.28,7.25,H+.23),24)]")
tail=tail.replace("('shop_counter','backstock','upper_caretaker','stair_route')","('shop_counter','backstock','upper_caretaker','stair_route','upper_stock_support')")
tail=tail.replace(" if n not in ('street_eye','market_window','wide_plot'):continue\n","")
tail=tail.replace("P/('corrected_lod_'+n+'.png')","O/('preview_r4_exact_'+n+'.png')")
assert 'resolution_x=1920' in tail and 'if n not in' not in tail and 'upper_stock_support' in tail
exec(compile(tail,str(OLD/'render_sump_lantern_market_r2_corrected.py')+' [review stage only]','exec'),globals())
assert all(hashfile(P/k)==v for k,v in pins.items())
for n,r in manifest['source_texture_records'].items():assert hashfile(P/n)==r['sha256']
assert all(hashfile(REPO/k)==v for k,v in roadpins.items())
images={f.name:{'sha256':hashfile(f),'bytes':f.stat().st_size,'dimensions':list(struct.unpack('>II',f.read_bytes()[16:24]))} for f in O.glob('*.png')}
assert len(images)==9 and all(x['dimensions']==[1920,1080] for x in images.values())
context_count=sum(o.type=='MESH' and o.name not in orig for o in sc.objects)
receipt={'status':'All 9 actual pinned exact native review renders complete; independent hero/modular art gate pending','pins':pins,'source_helper_sha256':'f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d','prior_review_context_sha256':'11773516fe009ac27b9e01e6180724d1ef2b13c3e059877a256c737148a5600e','sidecars_verified':len(manifest['source_texture_records']),'actual_model_meshes':3219,'actual_model_triangles':476590,'review_only_context_meshes':context_count,'review_only_stage_road_sources':roadpins,'stage_road_not_in_native_or_FBX':True,'images':images,'native_not_resaved':True}
(O/'RENDER_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
print('CORNER_EXACT_NATIVE_FULL9',len(images),context_count,flush=True)

