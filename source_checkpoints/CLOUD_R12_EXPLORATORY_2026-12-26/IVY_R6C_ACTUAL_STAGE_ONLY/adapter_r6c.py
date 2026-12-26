"""Frozen R6 Blender adapter, no actions at module import. Exact copy only caller; no render/save.
Separate source adapter checks actual future E2F geometry, materials and nearby obstacles. Fail closed.
"""
from pathlib import Path
import hashlib,json,sys
P=Path(__file__).resolve().parent;ROOT=P.parent;BASE=ROOT/'floorfall_cloud_r12_ivy_r6b_mixed_source';PEER=ROOT/'floorfall_cloud_r12_independent_shutter_peer_dec26';IV=ROOT/'floorfall_cloud_r12_ivy_cluster';OLD=ROOT/'floorfall_cloud_r12_ivy_E2_context_source_r1c'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load():
 for p,h in [(BASE/'R6B_FROZEN.json','03e7f00c50e6ae9a3883d986a61ee013bae672d9bed9b4070b5ce227435ed692'),(BASE/'R6B_SOURCE_PROOF.json','d8637179c6fed7427152560cef092c012efe0bc8a71036b8741b3dbd99f73241'),(BASE/'r6b_source.py','7df24ee88a2112597def4e8eb670b46528b559c641abf3d4b984283a03fe7fbd'),(OLD/'adapter_r1c.py','5bb7c663fdba0c94c73ab345e67b15697aa97d570dc332b85d7c359f66800ef4'),(BASE/'r6b_host_clip.py','3e42bc89b2deecc4a913248d452adae8cdc7dc6da5b398f66f7989dfbe0cc4f3'),(BASE/'R6B_SOURCE_HOST_CLIP_PROOF.json','f7f0b189bbfadf1ee0710569b1e1606ebf49b62a59bd9969ba20720466dd95e4'),(PEER/'R6B_CONTACT_CLEAR.json','6f22da9548db3a8afa8d7225378479bb85d787584a9945e6f1bdaf583f04ee3b'),(IV/'build_blender_r3.py','e4fa6ade6fc8999e41b838cc8af808dc918d6841515281b714710f670cb1689e'),(IV/'ivy_source_r3.py','209030428e192a438c0362e0c39ba1d3b854657383758faf1a0cb561a2f3e2f0'),(IV/'PURE_SOURCE_IVY_R3_RECEIPT.json','c8b74aa1e09e66c208c6c1704a87f9b5ae37e1e2003b472a623aabe734842df8'),(ROOT/'floorfall_cloud_r12_ivy_E1E_context_diagnostic_r1d'/'ACTUAL_CONTEXT_READBACK.json','4672c2ccdba5d0977ada8d35b70a27d92d32bd72f898b89db5b79744f27cfa65')]:
  assert H(p)==h
 return json.loads((BASE/'R6B_FROZEN.json').read_text()),json.loads((BASE/'R6B_SOURCE_PROOF.json').read_text())
def material_set(deps):
 import bpy
 from mathutils import Vector
 sources={}
 for role,row in deps.items():
  p=IV/'bound_atlas_original'/row['archive_member'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and H(p)==row['sha256']
  image=bpy.data.images.load(str(p),check_existing=True);assert tuple(image.size)==(2048,2048)
  assert image.colorspace_settings.name==('sRGB'if role=='Color'else'Non-Color'),(image.name,image.colorspace_settings.name)
  sources[role]=image
 mats={};roles={}
 # Muted leaf age/occlusion grades: genuine image venation, real mapped opacity proof, no material emission.
 for role,sat,val in [('leaf_shaded',.48,.45),('leaf_mid',.64,.62),('leaf_young',.66,.72),('leaf_aged',.48,.64)]:
  name='R6 Opaque exact scan '+role;assert not bpy.data.materials.get(name)
  m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=False;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0;bs.inputs['Emission Strength'].default_value=0
  bs.inputs['Subsurface Weight'].default_value=.035;bs.inputs['Subsurface Radius'].default_value=(.025,.04,.012)
  uv=n.new('ShaderNodeUVMap');uv.uv_map='Ivy_R6_Atlas_UV'
  tex={}
  for r in ('Color','NormalGL','Roughness'):
   t=n.new('ShaderNodeTexImage');t.name='Exact R6 opaque interior '+r;t.label=t.name;t.image=sources[r];t.extension='CLIP';l.new(uv.outputs['UV'],t.inputs['Vector']);tex[r]=t
  hsv=n.new('ShaderNodeHueSaturation');hsv.name='Muted shade age, no glow';hsv.inputs['Saturation'].default_value=sat;hsv.inputs['Value'].default_value=val
  l.new(tex['Color'].outputs['Color'],hsv.inputs['Color']);l.new(hsv.outputs['Color'],bs.inputs['Base Color'])
  # Keep real roughness variation but suppress glossy plastic; no blanket glossy finish.
  rough=n.new('ShaderNodeMath');rough.operation='MULTIPLY_ADD';rough.inputs[1].default_value=.36;rough.inputs[2].default_value=.46
  l.new(tex['Roughness'].outputs['Color'],rough.inputs[0]);l.new(rough.outputs[0],bs.inputs['Roughness'])
  nm=n.new('ShaderNodeNormalMap');nm.uv_map='Ivy_R6_Atlas_UV';nm.space='TANGENT';nm.inputs['Strength'].default_value=.62;l.new(tex['NormalGL'].outputs['Color'],nm.inputs['Color']);l.new(nm.outputs[0],bs.inputs['Normal'])
  assert bs.inputs['Opacity'].is_linked is False if 'Opacity'in bs.inputs else not bs.inputs['Alpha'].is_linked
  mats[role]=m;roles[role]={'actual_material_name':m.name,'sat':sat,'value':val,'true_opaque_geometry':True,'actual_exact_map_paths':{r:str(Path(bpy.path.abspath(t.image.filepath)).resolve())for r,t in tex.items()}}
 # Original procedural stems from exact existing adapter, without invoking its separate asset placement.
 import importlib.util
 spec=importlib.util.spec_from_file_location('R6_prior_stem_material_source',IV/'build_blender_r3.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 for r,c0,c1 in [('ivy_woody_stem',(.023,.018,.013),(.083,.071,.044)),('ivy_aerial_root',(.020,.016,.011),(.069,.052,.028)),('ivy_petiole',(.029,.047,.018),(.088,.124,.048))]:
  mats[r]=mod.stem_material('R6_'+r,c0,c1)
 return mats,roles
def apply_R6C(scene):
 import bpy,numpy as np
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 sys.path.insert(0,str(OLD));import adapter_r1c as ad
 frozen,proof=load();bpy.context.view_layer.update()
 def near(a,b,t=2e-5):return np.max(np.abs(np.asarray(a)-np.asarray(b)))<t
 def exact(n):o=bpy.data.objects.get(n);assert o is not None and o.name==n,n;return o
 before=set(o.name for o in scene.objects);lights={o.name:([list(r)for r in o.matrix_world],o.data.energy,list(o.data.color)) for o in scene.objects if o.type=='LIGHT'};old_world=scene.world.name;old_cam={o.name:([list(r)for r in o.matrix_world],o.data.lens)for o in scene.objects if o.type=='CAMERA'}
 # Old R3 foliage removal exactly scoped by real source names/hash. Other two clusters stay.
 cols=bpy.data.collections;oldcol=cols.get('R12_IVY_SOURCE_ONLY_parapet_hanging_drape');assert oldcol and len(oldcol.objects)==61
 oldsource=json.loads((IV/'PURE_SOURCE_IVY_R3_RECEIPT.json').read_text())['variants']['parapet_hanging_drape'];assert set(o.name for o in oldcol.objects)==set(oldsource['geometry'])
 assert all(near(o.location,(2.18,0,5.82)) and len(o.users_collection)==1 and len(o.data.polygons)==oldsource['geometry'][o.name]['triangles'] for o in oldcol.objects)
 cradlerows=[('Ivy real cast cradle seated back',(2.18,-.019,5.813),(.13,.064,.075)),('Ivy cradle real bottom',(2.18,-.075,5.773),(.16,.10,.025)),('Ivy real fractured niche side',(2.108,-.075,5.808),(.016,.10,.07)),('Ivy real fractured niche side.001',(2.252,-.075,5.808),(.016,.10,.07)),('Ivy real low retaining edge',(2.18,-.125,5.795),(.16,.015,.043)),('Ivy damp rooted soil pocket',(2.18,-.047,5.808),(.129,.09,.045))]
 cradle=[]
 for n,loc,dim in cradlerows:
  o=exact(n);assert near(o.location,loc)and near(o.dimensions,dim);cradle.append(o)
 soil=cradle[-1].data.materials[0];assert soil is not None
 seam=exact('repaired vertical cast seam.006');assert near(seam.location,(2.40,-.025,4.74))and near(seam.dimensions,(.075,.055,2.64))
 oldhosts={};FC=None
 for k,row in proof['placements'].items():
  h=row['host_source'];o=exact(h['host']);V=np.asarray([list(o.matrix_world@v.co)for v in o.data.vertices]);assert near([V.min(0),V.max(0)],h['bounds']) and len(o.data.polygons)==6 and len(o.data.materials)==1 and len(o.users_collection)==1
  mat=o.data.materials[0];assert mat.name=='CC0 FineScuffed cast substrate proxy actual 2K';FC=FC or mat;assert FC==mat;oldhosts[k]=(o,o.users_collection[0])
 assert FC and FC.node_tree.nodes['Principled BSDF'].inputs['Normal'].is_linked
 # Prior actual cast UV material scan roles must be exact original raw scan bytes from E1E diagnostic.
 e1read=json.loads((ROOT/'floorfall_cloud_r12_ivy_E1E_context_diagnostic_r1d'/'ACTUAL_CONTEXT_READBACK.json').read_text())
 for row in e1read['actual_unchanged_FC_images']:
  im=FC.node_tree.nodes[row['node']].image;q=Path(bpy.path.abspath(im.filepath)).resolve();assert q==Path(row['source_path']) and H(q)==row['sha256'] and tuple(im.size)==(2048,2048) and im.colorspace_settings.name==row['colorspace']
 mats,matrows=material_set(proof['exact_CC0_atlas_roles'])
 removals=[o for o,_ in oldhosts.values()]+cradle+[seam]+list(oldcol.objects);removed=[o.name for o in removals];assert len(set(removed))==71
 for o in removals:bpy.data.objects.remove(o,do_unlink=True)
 cols.remove(oldcol)
 assert all(n not in bpy.data.objects for n in removed)
 # Only named source host replacements; identical exterior texture mapping in world metres.
 def build_mesh(name,V,F,mat,col):
  assert name not in bpy.data.objects;me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(mat)
  assert np.array_equal(np.asarray([list(v.co)for v in me.vertices],np.float32),np.asarray(V,np.float32)) and [list(f.vertices)for f in me.polygons]==F
  return o
 out=[];hostobjs={};castrows=[]
 for k,hs in frozen['hosts'].items():
  hostobjs[k]=[]
  for h in hs:
   mat=FC if h['role']=='cast'else soil;o=build_mesh(h['name'],h['vertices'],h['triangles'],mat,oldhosts[k][1]);out.append(o);hostobjs[k].append(o);o['R6_host_role']=h['role']
   if mat==FC:
    me=o.data;uv=me.uv_layers.new(name='ScanMetricPBR');uv.active_render=True;expected=np.empty((len(me.loops),2),np.float32);metric_error=0.;axes={}
    for poly in me.polygons:
     N=poly.normal.normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized()
     for i in poly.loop_indices:
      w=o.matrix_world@me.vertices[me.loops[i].vertex_index].co;expected[i]=(w.dot(T)/1.6,w.dot(B)/1.6);uv.data[i].uv=expected[i];axes[i]=(T,B)
     for i,j in zip(poly.loop_indices,list(poly.loop_indices)[1:]+list(poly.loop_indices)[:1]):
      a=me.vertices[me.loops[i].vertex_index].co;b=me.vertices[me.loops[j].vertex_index].co;metric_error=max(metric_error,abs((a-b).length-(uv.data[i].uv-uv.data[j].uv).length*1.6))
    ad.exact_named_uv(me,'ScanMetricPBR',expected);me.calc_tangents(uvmap='ScanMetricPBR');actual=ad.exact_named_uv(me,'ScanMetricPBR',expected);d,hand=ad.positive_tri_uv(me,actual);basis=ad.actual_loop_positive(me);md=min(min(lp.tangent.dot(axes[lp.index][0]),lp.bitangent.dot(axes[lp.index][1])) for lp in me.loops);assert md>.999 and metric_error<2e-5;me.free_tangents();ad.exact_named_uv(me,'ScanMetricPBR',expected);castrows.append({'name':o.name,'new_role':FC.name,'physical_UV_repeat_m':1.6,'actual_tangent_min_dot':md,'metric_error_m':metric_error,'actual_positive_uv_det':d,'actual_positive_hand':hand,'actual_tangent_basis':basis})
 plantcols={};leafrows=[]
 for k,plant in frozen['plants'].items():
  c=bpy.data.collections.new('R6 exact mixed foliage '+k);scene.collection.children.link(c);plantcols[k]=c
  for m in plant:
   o=build_mesh(m['name'],m['vertices'],m['triangles'],mats[m['role']],c);out.append(o);me=o.data;o['R6_role']=m['role'];uvname='Ivy_R6_Atlas_UV'if m['role'].startswith('leaf_')else'Ivy_R6_Stem_UV';uv=me.uv_layers.new(name=uvname);uv.active_render=True;expected=np.empty((len(me.loops),2),np.float32)
   for po in me.polygons:
    po.use_smooth=True
    for j,li in enumerate(po.loop_indices):expected[li]=m['uv'][po.index][j];uv.data[li].uv=expected[li]
   ad.exact_named_uv(me,uvname,expected)
   if m['role'].startswith('leaf_'):
    assert np.array_equal(np.asarray(list(me.vertices[0].co),np.float32),np.asarray(m['attachment']['anchor_m'],np.float32));me.calc_tangents(uvmap=uvname);actual=ad.exact_named_uv(me,uvname,expected);d,hand=ad.positive_tri_uv(me,actual);basis=ad.actual_loop_positive(me);me.free_tangents();ad.exact_named_uv(me,uvname,expected);leafrows.append({'name':o.name,'role':m['role'],'actual_positive_uv_det':d,'actual_positive_hand':hand,'actual_signed_corner_basis':basis})
 bpy.context.view_layer.update();assert len(out)==611 and len(leafrows)==244 and len(castrows)==69
 # Actual after-assignment material face readback, not merely created shader metadata.
 actual_face_bindings=[];matproof={}
 def scalar(a,b,t=2e-6):assert abs(float(a)-b)<t,(a,b)
 def incoming(socket,node,output=None):
  assert socket.is_linked and len(socket.links)==1 and socket.links[0].from_node==node
  if output is not None:assert socket.links[0].from_socket.name==output
 def actual_leaf_material(mat,role):
  n=mat.node_tree.nodes;bs=n['Principled BSDF'];out=n['Material Output'];assert mat.name=='R6 Opaque exact scan '+role and mat.use_nodes and not mat.use_backface_culling
  incoming(out.inputs['Surface'],bs,'BSDF');assert not bs.inputs['Alpha'].is_linked and not bs.inputs['Emission Strength'].is_linked and not bs.inputs['Metallic'].is_linked
  scalar(bs.inputs['Alpha'].default_value,1);scalar(bs.inputs['Emission Strength'].default_value,0);scalar(bs.inputs['Metallic'].default_value,0);scalar(bs.inputs['Subsurface Weight'].default_value,.035)
  assert not any(o.type in {'BSDF_TRANSPARENT','EMISSION'}for o in n)
  uv=[o for o in n if o.type=='UVMAP'];assert len(uv)==1 and uv[0].uv_map=='Ivy_R6_Atlas_UV';uv=uv[0];maps={}
  for source_role in ('Color','NormalGL','Roughness'):
   t=n['Exact R6 opaque interior '+source_role];assert t.type=='TEX_IMAGE' and t.extension=='CLIP';incoming(t.inputs['Vector'],uv,'UV')
   im=t.image;row=proof['exact_CC0_atlas_roles'][source_role];p=Path(bpy.path.abspath(im.filepath)).resolve();expected=(IV/'bound_atlas_original'/row['archive_member']).resolve()
   assert p==expected and p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and H(p)==row['sha256'] and im.source=='FILE' and tuple(im.size)==(2048,2048) and im.colorspace_settings.name==('sRGB'if source_role=='Color'else'Non-Color')
   maps[source_role]={'actual_image':im.name,'actual_path':str(p),'actual_sha256':H(p),'actual_bytes':p.stat().st_size,'actual_colorspace':im.colorspace_settings.name,'actual_named_uv':uv.uv_map,'actual_texture_node':t.name,'actual_dimensions':list(im.size)}
  hsv=n['Muted shade age, no glow'];assert hsv.type=='HUE_SAT';incoming(hsv.inputs['Color'],n['Exact R6 opaque interior Color'],'Color');incoming(bs.inputs['Base Color'],hsv,'Color')
  sat,val={'leaf_shaded':(.48,.45),'leaf_mid':(.64,.62),'leaf_young':(.66,.72),'leaf_aged':(.48,.64)}[role];scalar(hsv.inputs['Hue'].default_value,.5);scalar(hsv.inputs['Saturation'].default_value,sat);scalar(hsv.inputs['Value'].default_value,val);scalar(hsv.inputs['Fac'].default_value,1.)
  rr=bs.inputs['Roughness'].links[0].from_node;assert rr.type=='MATH' and rr.operation=='MULTIPLY_ADD';incoming(bs.inputs['Roughness'],rr,'Value');incoming(rr.inputs[0],n['Exact R6 opaque interior Roughness'],'Color');assert not rr.inputs[1].is_linked and not rr.inputs[2].is_linked;scalar(rr.inputs[1].default_value,.36);scalar(rr.inputs[2].default_value,.46)
  nm=bs.inputs['Normal'].links[0].from_node;assert nm.type=='NORMAL_MAP' and nm.space=='TANGENT' and nm.uv_map=='Ivy_R6_Atlas_UV';incoming(nm.inputs['Color'],n['Exact R6 opaque interior NormalGL'],'Color');incoming(bs.inputs['Normal'],nm,'Normal');scalar(nm.inputs['Strength'].default_value,.62)
  return {'actual_material_name':mat.name,'actual_raw_roles':maps,'actual_link_chain':'UVMap→three exact images→HSV or roughness MUL_ADD or tangent NormalMap→Principled→Surface','actual_HSV':[float(hsv.inputs[q].default_value)for q in ('Hue','Saturation','Value','Fac')],'actual_roughness_multiplier':float(rr.inputs[1].default_value),'actual_roughness_add':float(rr.inputs[2].default_value),'actual_normal_strength':float(nm.inputs['Strength'].default_value),'actual_normal_space':nm.space,'actual_normal_uv':nm.uv_map,'actual_alpha_opaque':True,'actual_emission_strength':0}
 def face_binding(o,expected,role):
  me=o.data;assert len(me.materials)==len(o.material_slots)==1 and me.materials[0] is not None and me.materials[0]==expected and o.material_slots[0].material==expected and all(f.material_index==0 and me.materials[f.material_index]==expected for f in me.polygons)
  actual_face_bindings.append({'actual_object':o.name,'expected_role':role,'actual_material':me.materials[0].name,'actual_face_count':len(me.polygons),'actual_all_faces_material_index_zero':True})
 for k,hs in frozen['hosts'].items():
  for hsrc,o in zip(hs,hostobjs[k]):
   assert o.name==hsrc['name'] and o['R6_host_role']==hsrc['role'];face_binding(o,FC if hsrc['role']=='cast'else soil,hsrc['role'])
 for k,plant in frozen['plants'].items():
  for m in plant:
   o=exact(m['name']);role=m['role'];assert o['R6_role']==role;expected=mats[role];face_binding(o,expected,role)
   if role.startswith('leaf_'):
    assert o.data.uv_layers.get('Ivy_R6_Atlas_UV') is not None and o.data.uv_layers['Ivy_R6_Atlas_UV'].active_render
    if role not in matproof:matproof[role]=actual_leaf_material(o.data.materials[0],role)
   else:
    assert expected.name=='R12_IVY_R6_'+role and expected.use_nodes and not expected.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].is_linked
    scalar(expected.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value,0.)
 assert len(actual_face_bindings)==611 and set(matproof)=={'leaf_shaded','leaf_mid','leaf_young','leaf_aged'}
 assert set(o.name for o in scene.objects)==before.difference(removed)|set(o.name for o in out)
 assert lights=={o.name:([list(r)for r in o.matrix_world],o.data.energy,list(o.data.color)) for o in scene.objects if o.type=='LIGHT'} and old_world==scene.world.name and old_cam=={o.name:([list(r)for r in o.matrix_world],o.data.lens)for o in scene.objects if o.type=='CAMERA'}
 # Re-read actual same source root and grip ring seats; verify non-host evaluated mesh/curves at all broadphase hits.
 def contain(q,Hs,role):
  q=np.asarray(q)
  for h in Hs:
   if h['role']!=role or not h['depth'][0]+1e-6<q[1]<h['depth'][1]-1e-6:continue
   p=np.asarray(h['source_front_polygon']);e=np.roll(p,-1,axis=0)-p;v=q[[0,2]]-p
   if min(e[:,0]*v[:,1]-e[:,1]*v[:,0])>=-1e-10:return h['name']
  return None
 dep=bpy.context.evaluated_depsgraph_get();seatrows={};allnear={};actual_host_clips={};sys.path.insert(0,str(BASE));from r6b_host_clip import actual_clip
 source_clips=json.loads((BASE/'R6B_SOURCE_HOST_CLIP_PROOF.json').read_text());peer_clips=json.loads((PEER/'R6B_CONTACT_CLEAR.json').read_text())['placements']
 for k,plant in frozen['plants'].items():
  C=plantcols[k];h=proof['placements'][k]['host_source'];rv=exact(plant[0]['name'])
  # Actual F32 host halfspaces reconstructed from actual reload geometry, not frozen polygon coordinates.
  Hs=[]
  for hsrc,ho in zip(frozen['hosts'][k],hostobjs[k]):
   vv=np.asarray([list(ho.matrix_world@v.co)for v in ho.data.vertices],np.float32);ff=[list(f.vertices)for f in ho.data.polygons];N=len(vv)//2
   assert ff==hsrc['triangles'] and np.array_equal(vv,np.asarray(hsrc['vertices'],np.float32)) and ho['R6_host_role']==hsrc['role'] and ho.name==hsrc['name']
   Hs.append({'name':ho.name,'role':ho['R6_host_role'],'vertices':vv.tolist(),'triangles':ff,'source_front_polygon':vv[:N][:,[0,2]].tolist(),'depth':[float(vv[:,1].min()),float(vv[:,1].max())]})
  ap=[]
  for m in plant:
   o=exact(m['name']);vv=np.asarray([list(o.matrix_world@v.co)for v in o.data.vertices],np.float32);ff=[list(f.vertices)for f in o.data.polygons]
   assert np.array_equal(vv,np.asarray(m['vertices'],np.float32)) and ff==m['triangles'] and o['R6_role']==m['role']
   ap.append({'name':o.name,'role':o['R6_role'],'vertices':vv.tolist(),'triangles':ff,'attachment':m['attachment']})
  hostclip=actual_clip(ap,Hs,np.float32);assert not hostclip['actual_unexpected_positive_area_interior_clips'],('R6C actual non-seat host penetration',k,hostclip['actual_unexpected_positive_area_interior_clips'])
  pin=source_clips[k]['float32'];allowed=hostclip['allowed_root_soil_or_grip_cast_positive_clips'];prior=pin['allowed_root_soil_or_grip_cast_positive_clips'];peer=peer_clips[k]
  def clip_id(row):return row['plant'],row['tri'],row['host'],row['role']
  actual_ids={clip_id(row):row['clipped_triangle_inside_area_m2']for row in allowed};source_ids={clip_id(row):row['clipped_triangle_inside_area_m2']for row in prior}
  expected_counts={'near_shutter_damp_seam':(185,180),'near_shopfront_lower_seam':(154,154),'upper_l1_old_ivy_replacement':(198,198)}[k]
  assert len(actual_ids)==len(allowed)==len(source_ids)==len(prior)==expected_counts[1] and hostclip['triangle_prism_aabb_pairs_checked']==pin['triangle_prism_aabb_pairs_checked']==expected_counts[0]
  assert set(actual_ids)==set(source_ids) and max(abs(actual_ids[key]-source_ids[key])for key in actual_ids)<1e-12 and peer['known_intended_root_soil_or_grip_cast_count']==len(allowed) and not peer['unexpected_host_clipped_triangle_rows']
  hostclip['actual_exact_F32_allowed_clip_ids_and_areas_match_pinned_source']=True;hostclip['actual_source_and_independent_peer_counts_match']=True;actual_host_clips[k]=hostclip
  rr=[contain(list(rv.matrix_world@v.co),Hs,'soil')for v in rv.data.vertices[:8]];assert all(rr)
  gr=[]
  for m in plant:
   if m['role']!='ivy_aerial_root':continue
   o=exact(m['name']);gt=[contain(list(o.matrix_world@v.co),Hs,'cast')for v in o.data.vertices[-8:]];assert all(gt);gr.append({'name':o.name,'actual_cast_seats':gt})
  pv=[];pf=[]
  for o in C.objects:
   off=len(pv);pv.extend([o.matrix_world@v.co for v in o.data.vertices]);pf.extend([tuple(off+i for i in f.vertices)for f in o.data.polygons])
  V=np.asarray([list(q)for q in pv]);lo=V.min(0);hi=V.max(0);assert lo[1]>-.31 and lo[2]>.25;tree=BVHTree.FromPolygons(pv,pf,all_triangles=True);excluded=set(hostobjs[k])|set(C.objects);checks=[]
  for o in scene.objects:
   if o in excluded or o.type not in {'MESH','CURVE'}:continue
   ev=o.evaluated_get(dep);b=np.asarray([list(ev.matrix_world@Vector(v))for v in ev.bound_box]);g=np.maximum(b.min(0)-hi,lo-b.max(0))
   if g.max()>0:continue
   me=ev.to_mesh()
   try:
    me.calc_loop_triangles();vv=[ev.matrix_world@x.co for x in me.vertices];ff=[tuple(x.vertices)for x in me.loop_triangles]
    if not vv or not ff:continue
    other=BVHTree.FromPolygons(vv,ff,all_triangles=True);hits=tree.overlap(other);assert not hits,('R6 actual nonhost obstruction',k,o.name,len(hits));checks.append({'nonhost_actual_object':o.name,'evaluated_triangle_surface_overlap':0})
   finally:ev.to_mesh_clear()
  seatrows[k]={'actual_root_soil_ring':rr,'actual_grip_cast_rings':gr,'actual_world_bounds':[lo.tolist(),hi.tolist()],'protected_y_band_clearance_m':float(lo[1]+.445)}
  allnear[k]=checks
 return {'state':'ACTUAL_R6C_SAVED_COPY_SCOPED_GEOMETRY_MATERIAL_UV_HOST_CLIP_AND_NONHOST_BVH_NOT_NATIVE_NOT_ART','removed_exact_names':removed,'actual_cast_map_bindings':castrows,'actual_opaque_geometry_leaf_tangents':leafrows,'actual_material_roles_created':matrows,'actual_material_role_graph_readback':matproof,'actual_all_611_face_material_slot_bindings':actual_face_bindings,'actual_root_and_grip_seats':seatrows,'actual_scene_near_evaluated_nonhost_checks':allnear,'actual_full_f32_own_host_triangle_prism_clips':actual_host_clips,'actual_no_camera_light_or_world_changes':True,'scope':'No full-scene containment, gameplay, render, or production proof; caller must pin exact input and save only a separate copy after all actual checks.'}
