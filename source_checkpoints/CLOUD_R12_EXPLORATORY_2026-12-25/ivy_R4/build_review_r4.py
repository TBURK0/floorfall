"""Standalone actual R3 ivy review harness; source-only until authorized. Two physically rooted variants.
Original CC0 atlas color/GL/roughness/opacity, no PIL runtime. No game/native/AAA claim.
"""
import sys,hashlib,json,math,struct,zlib,os
from pathlib import Path
P=Path(__file__).resolve().parent;ORIGINAL=P.parent/'floorfall_cloud_r12_ivy_review';FROZEN=P.parent/'floorfall_cloud_r12_ivy_review_frozen'
OUTPUTS=('IVY_REVIEW.blend','IVY_NORMAL.png','IVY_CLOSE.png','IVY_NORMAL.png.frame.json','IVY_CLOSE.png.frame.json','ACTUAL_IVY_SOURCE_READBACK.json','ACTUAL_IVY_RENDER_RECEIPT.json')
# Before importing Blender or scene operations: exact new output paths absent, launcher log reserved exclusively.
assert all(not os.path.lexists(P/n)for n in OUTPUTS),'HOLD occupied output';log=P/'render_review.log';assert os.environ.get('IVY_REVIEW_GUARDED')=='exact-frozen-r4-guarded-v1' and log.is_file()and not log.is_symlink(),'launch guard required'
sys.path.insert(0,str(ORIGINAL));sys.path.insert(0,str(FROZEN));sys.path.insert(0,str(P));sys.dont_write_bytecode=True
from host_source import H,HOSTS,ROUTE,PLACEMENTS,IVY,SMOOTH,prior
from frozen_r4 import load
assert H(ORIGINAL/'host_source.py')=='2d463ac5af6eddf0c18296a6ed8e8c4539212adeee3fc6f668cfac966675c69b' and H(ORIGINAL/'PURE_HOST_PROOF.json')=='7067a14fb77785343ccdca5169359300148ed9e6e6aea7e7c74309786da54045'
assert H(FROZEN/'frozen_source.py')=='809d0b639b5ab4ab10ec6614670bd45474670ea95814e3d3ff3acfb12425fe44' and H(ORIGINAL/'render_review.log')=='104b937ea9109b0235bc08f8db5410d0d9e355c9c5a24d0fa870699e053fa0dd' and H(FROZEN/'FROZEN_R3_GEOMETRY.json')=='8c2293a576dcf737a9488f1d7e3de7d7f431d9504f73a8c34be8693cfb47cd55'
assert H(P/'frozen_r4.py')=='7ea8b9ce37302935dc81021e14f0fede8f5a4839168bdb96e0405d30115dd065'
variants,source,chips=load();assert source==json.loads((ORIGINAL/'PURE_HOST_PROOF.json').read_text())
import bpy,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from build_blender_r3 import image_materials,stem_material
assert H(IVY/'build_blender_r3.py')=='e4fa6ade6fc8999e41b838cc8af808dc918d6841515281b714710f670cb1689e'
# Exact source atlas cache already exists, image_materials() therefore reads exact files only.
for r in prior['exact_material_dependencies'].values():p=IVY/'bound_atlas_original'/r['archive_member'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and H(p)==r['sha256']
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
s=bpy.context.scene
metric=bpy.data.objects.new('Shared metric wall origin',None);s.collection.objects.link(metric)
HOST=bpy.data.collections.new('IVY REVIEW wall/soil source hosts');s.collection.children.link(HOST)

def node(m,t,label=''):
 n=m.node_tree.nodes.new(t);n.label=label;return n
def put(m,n,k,v):
 a=n.inputs[k]
 if isinstance(v,bpy.types.NodeSocket):m.node_tree.links.new(v,a)
 else:a.default_value=v
def calc(m,op,a,b=None):
 n=node(m,'ShaderNodeMath');n.operation=op;put(m,n,0,a)
 if b is not None:put(m,n,1,b)
 return n.outputs[0]
def rng(m,v,a,b,c,d):
 n=node(m,'ShaderNodeMapRange');n.clamp=True;put(m,n,'Value',v);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;return n.outputs['Result']
def mul(m,a,b):return calc(m,'MULTIPLY',a,b)
def noise(m,v,scale):
 n=node(m,'ShaderNodeTexNoise');put(m,n,'Vector',v);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3.;return n.outputs['Fac']
def mix(m,a,b,f,mode='MIX'):
 n=node(m,'ShaderNodeMixRGB');n.blend_type=mode;put(m,n,0,f);put(m,n,1,a);put(m,n,2,b);return n.outputs[0]
def coords(m):n=node(m,'ShaderNodeTexCoord','Metric world');n.object=metric;v=n.outputs['Object'];p=node(m,'ShaderNodeSeparateXYZ');put(m,p,0,v);return v,p.outputs['X'],p.outputs['Y'],p.outputs['Z']
def mat(n,c,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=0.;bs.inputs['Emission Strength'].default_value=0.;return m,bs
# Existing original Scuffed Cement proxy (floor photograph as fine cement binder, disclosed).
manifest=json.loads((SMOOTH/'SOURCE_MANIFEST.json').read_text());assert manifest['sets']['scuffed_cement']['published_width_m']==1.6
img={};wallrows=[]
for role,r in manifest['sets']['scuffed_cement']['actual_2k_role_files'].items():
 p=SMOOTH/'scuffed_cement'/r['file'];assert p.is_file()and not p.is_symlink()and H(p)==r['sha256']and p.stat().st_size==r['bytes'];im=bpy.data.images.load(str(p),check_existing=True);im.colorspace_settings.name='sRGB'if role=='diff'else'Non-Color';assert tuple(im.size)==(2048,2048);img[role]=im;wallrows.append({'role':role,'source_path':str(p),'sha256':H(p),'colorspace':im.colorspace_settings.name,'size':list(im.size)})
W,bs=mat('Fine cement CC0 proxy | damp source-root wall',(.20,.20,.18),.75);uv=node(W,'ShaderNodeUVMap','Real 1.6m wall source UV');uv.uv_map='Wall_Metric_UV';t={}
for role,im in img.items():n=node(W,'ShaderNodeTexImage','Exact Scuffed Cement '+role);n.image=im;n.extension='REPEAT';n.interpolation='Linear';put(W,n,'Vector',uv.outputs['UV']);t[role]=n.outputs['Color']
hue=node(W,'ShaderNodeHueSaturation','Documented neutral cement tint');hue.inputs['Saturation'].default_value=.45;put(W,hue,'Color',t['diff']);c=mix(W,hue.outputs[0],(.88,.94,1.,1),1.,'MULTIPLY')
# Damp correspond to real source soil niches, downward runoff from hanging lip and sheltered base. No arbitrary green masks or emissive effect.
v,x,y,z=coords(W);front=rng(W,calc(W,'ABSOLUTE',y),.010,.045,1,0);dx=calc(W,'ABSOLUTE',calc(W,'SUBTRACT',x,.75));d=calc(W,'SUBTRACT',2.22,z);side=rng(W,dx,.025,.16,1,0);head=rng(W,d,0,.04,0,1);tail=rng(W,d,.20,.82,1,0);wet=mul(W,mul(W,mul(W,side,head),tail),rng(W,noise(W,v,19),.20,.75,.25,.90));base=mul(W,rng(W,calc(W,'ABSOLUTE',calc(W,'SUBTRACT',x,-.75)),.10,.29,1,0),rng(W,z,.04,.52,1,0));wet=mul(W,calc(W,'MAXIMUM',wet,base),front);c=mix(W,c,(.047,.057,.040,1),mul(W,wet,.48));put(W,bs,'Base Color',c);put(W,bs,'Roughness',calc(W,'SUBTRACT',t['rough'],mul(W,wet,.14)));nm=node(W,'ShaderNodeNormalMap','Exact GL tangent normal');nm.space='TANGENT';nm.uv_map='Wall_Metric_UV';nm.inputs['Strength'].default_value=1.;put(W,nm,'Color',t['nor_gl']);put(W,bs,'Normal',nm.outputs['Normal'])
S,sb=mat('Original damp planting soil – not source scan',(.050,.040,.025),.90);sv,_,_,_=coords(S);sn=noise(S,sv,65);r=node(S,'ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.018,.015,.009,1);r.color_ramp.elements[1].color=(.095,.072,.040,1);put(S,r,'Fac',sn);put(S,sb,'Base Color',r.outputs[0]);bump=node(S,'ShaderNodeBump','Fine soil granules');bump.inputs['Distance'].default_value=.004;bump.inputs['Strength'].default_value=.5;put(S,bump,'Height',sn);put(S,sb,'Normal',bump.outputs['Normal'])
G,gb=mat('Original neutral walkway aggregate – context only',(.10,.109,.104),.84);gv,_,_,_=coords(G);gn=noise(G,gv,85);b=node(G,'ShaderNodeBump','Ground aggregate');b.inputs['Distance'].default_value=.004;put(G,b,'Height',gn);put(G,gb,'Normal',b.outputs['Normal'])
# Exact nominal box geometry. No soil overlay/beam intersections; only butt faces between source boxes.
meshhosts={};walluv=[]
def cuboid(n,lo,hi,role):
 bpy.ops.mesh.primitive_cube_add(size=1,location=tuple((a+b)/2 for a,b in zip(lo,hi)));o=bpy.context.object;o.name=n;o.dimensions=tuple(b-a for a,b in zip(lo,hi));bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 HOST.objects.link(o);o.data.materials.append({'cement':W,'soil':S,'ground':G}[role]);meshhosts[n]=o
 if role=='cement':
  me=o.data;ux=me.uv_layers.new(name='Wall_Metric_UV');count=0;err=0.;normalmat=o.matrix_world.to_3x3().inverted().transposed()
  for p in me.polygons:
   N=(normalmat@p.normal).normalized();V0=Vector((0,0,1))if abs(N.z)<.94 else Vector((0,1,0));V=(V0-N*V0.dot(N)).normalized();U=V.cross(N).normalized();V=N.cross(U).normalized();assert U.cross(V).dot(N)>.999999
   for li in p.loop_indices:
    w=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;ux.data[li].uv=(w.dot(U)/1.6+.23,w.dot(V)/1.6+.16)
   ls=list(p.loop_indices)
   for i,li in enumerate(ls):
    lj=ls[(i+1)%len(ls)];a=o.matrix_world@me.vertices[me.loops[li].vertex_index].co;b=o.matrix_world@me.vertices[me.loops[lj].vertex_index].co;err=max(err,abs((a-b).length-(ux.data[li].uv-ux.data[lj].uv).length*1.6));count+=1
  assert count and err<2e-5;walluv.append({'part':n,'base_edges':count,'metric_error_m':err,'physical_period_m':1.6})
 # Tiny visual bevel only on exposed cap, soil remains exact cuboid for root host proof. Other source wall faces meet exactly.
 if n=='parapet_cap':mod=o.modifiers.new('Exposed coping micro edge','BEVEL');mod.width=.005;mod.segments=2
 return o
for n,(lo,hi,role)in HOSTS.items():cuboid(n,lo,hi,role)
chipproof=[]
for c in chips:
 me=bpy.data.meshes.new(c['name']);me.from_pydata(c['vertices'],[],c['triangles']);me.update();o=bpy.data.objects.new(c['name'],me);HOST.objects.link(o);me.materials.append(W);meshhosts[c['name']]=o
 assert np.array_equal(np.asarray([list(v.co)for v in me.vertices],np.float32),np.asarray(c['vertices'],np.float32)) and [list(poly.vertices)for poly in me.polygons]==c['triangles']
 ux=me.uv_layers.new(name='Wall_Metric_UV');err=0.;count=0
 for poly in me.polygons:
  N=poly.normal.normalized();V0=Vector((0,0,1))if abs(N.z)<.94 else Vector((0,1,0));V=(V0-N*V0.dot(N)).normalized();U=V.cross(N).normalized();V=N.cross(U).normalized();assert U.cross(V).dot(N)>.999999
  for li in poly.loop_indices:
   w=me.vertices[me.loops[li].vertex_index].co;ux.data[li].uv=(w.dot(U)/1.6+.23,w.dot(V)/1.6+.16)
  ls=list(poly.loop_indices)
  for i,li in enumerate(ls):
   lj=ls[(i+1)%len(ls)];a=me.vertices[me.loops[li].vertex_index].co;b=me.vertices[me.loops[lj].vertex_index].co;err=max(err,abs((a-b).length-(ux.data[li].uv-ux.data[lj].uv).length*1.6));count+=1
 assert count and err<2e-5
 # Back face vertices are genuinely contained in at least one original physical host; not just proximity.
 V=np.asarray([list(v.co)for v in me.vertices]);seats=[]
 for n,(lo,hi,role)in HOSTS.items():
  if role not in ('soil','cement'):continue
  ids=[i for i,v in enumerate(V)if np.all(v>np.asarray(lo)) and np.all(v<np.asarray(hi))]
  if ids:seats.append((n,ids))
 assert seats and V[:,1].min()>ROUTE[1][1]
 chipproof.append({'part':c['name'],'actual_f32_source':True,'actual_host_vertex_seats':seats,'metric_error_m':err,'physical_period_m':1.6})
bpy.context.view_layer.update()
# Source geometry and UV exact readback on each Blender base mesh; no duplicate atlas material across variants.
leafmat=image_materials();mats={'ivy_leaf_atlas':leafmat,'ivy_woody_stem':stem_material('review_woody_stem',(.043,.027,.017),(.115,.087,.044)),'ivy_aerial_root':stem_material('review_aerial_root',(.036,.023,.014),(.084,.059,.025)),'ivy_petiole':stem_material('review_petiole',(.034,.052,.017),(.125,.169,.044))}
N=leafmat.node_tree.nodes;L=leafmat.node_tree.links;bs2=N.get('Principled BSDF');out=N.get('Material Output');cut=[n for n in N if n.bl_idname=='ShaderNodeMath' and n.operation=='GREATER_THAN'];assert len(cut)==1;cut=cut[0];assert abs(cut.inputs[1].default_value-127.5/255)<1e-8 and cut.inputs[0].links[0].from_node.name=='Exact source Opacity';assert bs2.inputs['Base Color'].links[0].from_node.name=='Exact source Color' and not bs2.inputs['Alpha'].is_linked
norm=[n for n in N if n.bl_idname=='ShaderNodeNormalMap'];assert len(norm)==1 and norm[0].space=='TANGENT' and norm[0].uv_map=='Ivy_Atlas_UV' and norm[0].inputs['Color'].links[0].from_node.name=='Exact source NormalGL';assert bs2.inputs['Roughness'].links[0].from_node.name=='Exact source Roughness';assert bs2.inputs['Metallic'].default_value==0 and bs2.inputs['Emission Strength'].default_value==0
alpha_mix=out.inputs['Surface'].links[0].from_node;assert alpha_mix.bl_idname=='ShaderNodeMixShader'and alpha_mix.inputs[0].links[0].from_node==cut and alpha_mix.inputs[1].links[0].from_node.bl_idname=='ShaderNodeBsdfTransparent' and alpha_mix.inputs[2].links[0].from_node==bs2
atlasrows=[]
for role,r in prior['exact_material_dependencies'].items():
 im=N['Exact source '+role].image;p=IVY/'bound_atlas_original'/r['archive_member'];assert tuple(im.size)==(2048,2048)and H(p)==r['sha256']and Path(bpy.path.abspath(im.filepath)).resolve()==p and im.colorspace_settings.name==('sRGB'if role=='Color'else'Non-Color');atlasrows.append({'role':role,'source_sha256':H(p),'colorspace':im.colorspace_settings.name,'image_size':list(im.size)})
sourceobjects={};leafproof=[];objects_by_variant={}
for k,(source_meshes,rec)in variants.items():
 C=bpy.data.collections.new('IVY REVIEW exact R4 '+k);s.collection.children.link(C);T=PLACEMENTS[k]['translation'];objects_by_variant[k]=[]
 for m in source_meshes:
  me=bpy.data.meshes.new(m.name);me.from_pydata(m.vertices,[],m.triangles);me.update();assert len(me.vertices)==len(m.vertices)and len(me.polygons)==len(m.triangles);o=bpy.data.objects.new(m.name,me);C.objects.link(o);o.location=T;me.materials.append(mats[m.role]);sourceobjects[m.name]=o;objects_by_variant[k].append(o)
  uv=me.uv_layers.new(name='Ivy_Atlas_UV'if m.role=='ivy_leaf_atlas'else'Ivy_Metric_Source_UV');uv.active_render=True
  for p in me.polygons:
   assert tuple(p.vertices)==m.triangles[p.index];p.use_smooth=True
   for j,li in enumerate(p.loop_indices):uv.data[li].uv=m.uv[p.index][j]
  V=np.asarray([list(v.co)for v in me.vertices],np.float32);assert np.array_equal(V,np.asarray(m.vertices,np.float32));U=np.asarray([[list(uv.data[i].uv)for i in p.loop_indices]for p in me.polygons],np.float32);assert np.array_equal(U,np.asarray(m.uv,np.float32))
  if m.role=='ivy_leaf_atlas':
   ix=np.asarray(m.triangles);Ttri=V[ix].astype(float);u=U.astype(float);e1=Ttri[:,1]-Ttri[:,0];e2=Ttri[:,2]-Ttri[:,0];du1=u[:,1]-u[:,0];du2=u[:,2]-u[:,0];det=du1[:,0]*du2[:,1]-du1[:,1]*du2[:,0];assert det.min()>0
   tangent=(e1*du2[:,1,None]-e2*du1[:,1,None])/det[:,None];bitan=(-e1*du2[:,0,None]+e2*du1[:,0,None])/det[:,None];hand=np.einsum('ij,ij->i',np.cross(tangent,bitan),np.cross(e1,e2));assert hand.min()>0
   a=m.attachment;assert np.array_equal(V[a['exact_card_anchor_vertex']],np.asarray(a['anchor_m'],np.float32));assert prior['actual_nine_leaf_regions'][a['atlas_region']]['actual_anchor_alpha8']>=128
   leafproof.append({'name':o.name,'variant':k,'exact_float32_source_vertices_and_uv':True,'triangle_count':len(ix),'min_positive_UV_determinant':float(det.min()),'min_positive_tangent_handedness':float(hand.min()),'actual_opaque_source_anchor_px':a['actual_mask_anchor_px'],'actual_anchor_alpha8':prior['actual_nine_leaf_regions'][a['atlas_region']]['actual_anchor_alpha8']})
  o['source_no_collision_intent']=True
 assert len(objects_by_variant[k])==rec['mesh_count']
assert len(leafproof)==147
bpy.context.view_layer.update()
# Actual original Blender host mesh bounds (not evaluated bevel or native). Recheck mapped source root centres and root ring vertices nominal inside soil after float32 upload.
def bbox(o):
 v=np.array([list(o.matrix_world@q.co)for q in o.data.vertices]);return [v.min(0),v.max(0)]
def inside(p,b):return np.all(p>b[0])and np.all(p<b[1])
actual_host={n:[list(x)for x in bbox(o)]for n,o in meshhosts.items()};actualcontacts=[]
for row in source['variant_rows']:
 k=row['variant'];soil=actual_host[row['nominal_soil_host']];root=sourceobjects['ivy_'+k+'_main'];pts=np.array([list(root.matrix_world@v.co)for v in root.data.vertices[:8]]);ct=pts.mean(0);assert inside(ct,soil)and sum(inside(q,soil)for q in pts)>0
 tips=[]
 for r in row['actual_four_wall_root_tips']:
  o=sourceobjects[r['root']];b=actual_host[r['host']];p=np.array([list(o.matrix_world@v.co)for v in o.data.vertices[-8:]]);assert inside(p.mean(0),b)and sum(inside(x,b)for x in p)>0;tips.append({'root':r['root'],'host':r['host'],'actual_ring_inside_count':int(sum(inside(x,b)for x in p))})
 rootlet_rows=[]
 for j in range(4):
  o=sourceobjects['ivy_'+k+'_main_r4_soil_rootlet_'+str(j)];rv=np.array([list(o.matrix_world@v.co)for v in o.data.vertices]);assert all(inside(x,soil)for x in rv);rootlet_rows.append({'name':o.name,'actual_all_vertices_in_soil':len(rv)})
 V=np.concatenate([np.array([list(o.matrix_world@v.co)for v in o.data.vertices])for o in objects_by_variant[k]]);assert V[:,1].min()>ROUTE[1][1] and V[:,2].min()>0
 actualcontacts.append({'variant':k,'soil':row['nominal_soil_host'],'actual_initial_ring_inside_count':int(sum(inside(x,soil)for x in pts)),'actual_four_tips':tips,'actual_four_soil_rootlets':rootlet_rows,'nominal_route_clearance_y_m':float(V[:,1].min()-ROUTE[1][1])})
# Human-eye and measured close leaf detail. Two named fixed cameras, neither is claimed to establish actual scene occlusion or game-fit.
def camera(n,eye,target,lens):
 bpy.ops.object.camera_add(location=eye);o=bpy.context.object;o.name=n;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;return o
normal=camera('Fixed human-eye full wall',(.08,-5.5,1.58),(0,0,1.35),38)
leaf=sourceobjects['ivy_parapet_hanging_drape_main_branch_4_leaf_2'];lb=bbox(leaf);target=(lb[0]+lb[1])/2;close=camera('Fixed actual leaf detail',target+np.array([.13,-.61,.09]),target,65)
# Natural visible-sky illumination only, not neon/fake local fill.
w=bpy.data.worlds.new('Neutral cool overcast sky');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.66,.74,.80,1);bg.inputs[1].default_value=.48;bpy.ops.object.light_add(type='SUN',location=(-3,-4,6));sun=bpy.context.object;sun.name='Broad overcast directional sunlight';sun.rotation_euler=(Vector((0,0,1.4))-sun.location).to_track_quat('-Z','Y').to_euler();sun.data.energy=1.15;sun.data.angle=math.radians(38)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=36;s.cycles.use_denoising=False;s.cycles.max_bounces=8;s.cycles.diffuse_bounces=4;s.cycles.transparent_max_bounces=12;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0;s.camera=normal
bpy.context.view_layer.update();verts=[o.matrix_world@v.co for o in list(meshhosts.values())+list(sourceobjects.values())if o.name!='ground_walkway'for v in o.data.vertices];p=np.array([list(world_to_camera_view(s,normal,v))for v in verts]);assert p[:,2].min()>0 and p[:,0].min()>0 and p[:,0].max()<1 and p[:,1].min()>0 and p[:,1].max()<1,p.min(0).tolist()+p.max(0).tolist()
q=np.array([list(world_to_camera_view(s,close,leaf.matrix_world@v.co))for v in leaf.data.vertices]);assert q[:,2].min()>0 and q[:,0].min()>.05 and q[:,0].max()<.95 and q[:,1].min()>.05 and q[:,1].max()<.95
read={'state':'ACTUAL_IVY_REVIEW_SOURCE_HOST_UV_ALPHA_NOT_NATIVE_NOT_ART','exact_source_R3_manifest_sha256':H(IVY/'R3_MANIFEST.json'),'source_only_host_proof_sha256':H(ORIGINAL/'PURE_HOST_PROOF.json'),'frozen_R3_geometry_sha256':H(FROZEN/'FROZEN_R3_GEOMETRY.json'),'frozen_R4_geometry_sha256':H(P/'R4_FROZEN_GEOMETRY.json'),'R4_source_proof_sha256':H(P/'R4_SOURCE_PROOF.json'),'prior_failed_log_sha256':H(ORIGINAL/'render_review.log'),'exclusive_seven_output_guard':True,'no_blender_runtime_source_regeneration':True,'source_atlas_roles':atlasrows,'actual_wall_scan_roles':wallrows,'actual_wall_metric_uv':walluv,'actual_original_blender_host_bounds':actual_host,'actual_nominal_source_host_contact_readback':actualcontacts,'actual_leaf_UV_tangent_alpha_anchor':leafproof,'source_leaf_count':147,'actual_source_mesh_count':361,'actual_chipped_niche_parts':chipproof,'separate_unique_collections':list(objects_by_variant),'separate_opacity_actual_threshold':cut.inputs[1].default_value,'actual_transparent_vs_bsdf_mix_verified':True,'no_Color_alpha':True,'no_PIL_runtime':True,'actual_normal_camera_projection_bounds':[p.min(0).tolist(),p.max(0).tolist()],'actual_close_leaf_target':leaf.name,'actual_close_leaf_projection_bounds':[q.min(0).tolist(),q.max(0).tolist()],'source_leaf_projection_not_occlusion':True,'no_native_collision_or_game_acceptance':True}
with (P/'ACTUAL_IVY_SOURCE_READBACK.json').open('x')as f:json.dump(read,f,indent=2)
s['Evidence']='Standalone R4 clustered ivy sample, exact CC0 opacity/GL atlas, nominal real soil/wall host, not native or AAA.';s.render.filepath=str(P/'IVY_NORMAL.png');assert not os.path.lexists(P/'IVY_REVIEW.blend');bpy.ops.wm.save_as_mainfile(filepath=str(P/'IVY_REVIEW.blend'))
def evidence(p):
 data=p.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n';i=8;k=0
 while i<len(data):
  n=struct.unpack('>I',data[i:i+4])[0];t=data[i+4:i+8];q=data[i+8:i+8+n];assert zlib.crc32(t+q)&0xffffffff==struct.unpack('>I',data[i+8+n:i+12+n])[0];i+=12+n;k+=1
  if t==b'IHDR':h=struct.unpack('>IIBBBBB',q)
  if t==b'IEND':break
 assert i==len(data) and h[:4]==(1920,1080,8,2);return {'sha256':H(p),'bytes':len(data),'dimensions':[1920,1080],'RGB8':True,'all_chunk_crc':True,'chunk_count':k}
frames={}
for camera_,name in [(normal,'IVY_NORMAL.png'),(close,'IVY_CLOSE.png')]:
 s.camera=camera_;s.render.filepath=str(P/name);assert not os.path.lexists(P/name)and not os.path.lexists(P/(name+'.frame.json'));bpy.ops.render.render(write_still=True);ev=evidence(P/name);ev['actual_camera_name']=camera_.name;ev['actual_camera_matrix']=[list(r)for r in camera_.matrix_world];ev['actual_camera_lens']=camera_.data.lens;frames[name]=ev
 with (P/(name+'.frame.json')).open('x')as f:json.dump(ev,f,indent=2)
with (P/'ACTUAL_IVY_RENDER_RECEIPT.json').open('x')as f:json.dump({'state':'ACTUAL_IVY_TWO_VIEW_DIAGNOSTIC_NOT_NATIVE_NOT_AAA','frames':frames,'source_readback_sha256':H(P/'ACTUAL_IVY_SOURCE_READBACK.json'),'blend_sha256':H(P/'IVY_REVIEW.blend'),'actual_147_leaf_cards':True,'source_host_nominal_only':True,'actual_samples':36,'actual_threads':4},f,indent=2)
