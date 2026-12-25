"""G narrow local repair correction: keep F actual fine main substrate, same geometry/camera/light.
No raw image edits; old E rough repair color calibrated to F substrate, physically bounded tie/real edge chip masks.
"""
from pathlib import Path
import bpy,hashlib,json
G=Path(__file__).resolve().parent;F=G.parent/'floorfall_cloud_r12_material_F';CC=G.parent/'floorfall_cloud_cc0_r12';PLAIN=G.parent/'floorfall_cloud_cc0_plaincast_r12';SMOOTH=G.parent/'floorfall_cloud_cc0_smoothcast_r12';SRC=F/'R12_material_F.blend'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(SRC)=='98f6606809a7308b7d4ae753b24e03ed9c8adddd7b69abcbc3fc18152689109d' and Path(bpy.data.filepath).resolve()==SRC
assert sha(F/'ACTUAL_F_RECEIPT.json')=='eefd63d2d0137bea7795eec075559c1e7ff305f6e85847eef6c65ec23a62eaaa' and sha(F/'F_ACTUAL_SOURCE_MATERIAL_READBACK.json')=='06d8efcbddb2c34a5cc2af1ca8ceb813889fa8aeb63b3c150b79111f03991380'
assert sha(CC/'SOURCE_MANIFEST.json')=='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6' and sha(PLAIN/'SOURCE_MANIFEST.json')=='76cdc12188b7053ea0d6a25f7b74783e91fbec9ccfaaadbc06a2a506fa9b443a' and sha(SMOOTH/'SOURCE_MANIFEST.json')=='8e08c54f495535017740f07f7c42fab52e2013dda409e6d1bd8d4d39d01d1dd4'
read=json.loads((F/'F_ACTUAL_SOURCE_MATERIAL_READBACK.json').read_text());s=bpy.context.scene;cam=s.camera;sun=bpy.data.objects['Broad overcast directional sunlight'];world=s.world;metric=bpy.data.objects['Metric world origin (1 Blender unit = 1 metre)']

def controls():return {'camera_matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens,'sun_matrix':[list(r)for r in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle,'world_bg':list(world.node_tree.nodes.get('Background').inputs[0].default_value),'world_strength':world.node_tree.nodes.get('Background').inputs[1].default_value,'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]}
old=controls();assert old==read['exact_E_camera_daylight'];raw=[]
for r in read['actual_source_images']:
 p=Path(r['path']);assert p.is_absolute()and p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and sha(p)==r['sha256'];n=bpy.data.images[r['asset']+' exact '+r['role']];assert Path(bpy.path.abspath(n.filepath)).resolve()==p and tuple(n.size)==(2048,2048)and n.colorspace_settings.name==r['colorspace'];raw.append(r)
assert len(raw)==13

def node(m,t,name):n=m.node_tree.nodes.new(t);n.label=name;return n

def get(n,k):a=n.inputs[k];assert a.is_linked and len(a.links)==1;return a.links[0].from_socket

def one(m,name):a=[n for n in m.node_tree.nodes if n.label==name];assert len(a)==1,(m.name,name);return a[0]

def put(m,n,k,v):
 a=n.inputs[k]
 for l in list(a.links):m.node_tree.links.remove(l)
 if isinstance(v,bpy.types.NodeSocket):m.node_tree.links.new(v,a)
 else:a.default_value=v

def mn(m,op,a,b=None,name=''):
 n=node(m,'ShaderNodeMath',name);n.operation=op;put(m,n,0,a)
 if b is not None:put(m,n,1,b)
 return n.outputs[0]
def rng(m,x,a,b,c,d,name=''):
 n=node(m,'ShaderNodeMapRange',name);n.clamp=True;put(m,n,'Value',x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;return n.outputs['Result']
def prod(m,a,b):return mn(m,'MULTIPLY',a,b)
def absd(m,a,b):return mn(m,'ABSOLUTE',mn(m,'SUBTRACT',a,b))
def noise(m,v,scale,detail):
 n=node(m,'ShaderNodeTexNoise','G irregular fracture edge only');put(m,n,'Vector',v);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.72;return n.outputs['Fac']
def coords(m):
 n=node(m,'ShaderNodeTexCoord','G metric anchored fracture masks');n.object=metric;p=node(m,'ShaderNodeSeparateXYZ','G world x,z local repair');put(m,p,0,n.outputs['Object']);return n.outputs['Object'],p.outputs['X'],p.outputs['Y'],p.outputs['Z']

def tie_mask(m,v,x,z,px,pz,rx,rz,weight,scale):
 dx=absd(m,x,px);dz=absd(m,z,pz);u=mn(m,'DIVIDE',dx,rx);w=mn(m,'DIVIDE',dz,rz);r=mn(m,'SQRT',mn(m,'ADD',prod(m,u,u),prod(m,w,w)))
 # Noise warps ONLY within compact anchor envelope. Outer hard proof: dx>=1.2rx OR dz>=1.2rz => zero exactly.
 n=noise(m,v,scale,3);warp=rng(m,n,.18,.82,-.18,.20);r=mn(m,'ADD',r,warp);irregular=rng(m,r,.28,.97,1,0);bound=prod(m,rng(m,dx,rx,rx*1.2,1,0),rng(m,dz,rz,rz*1.2,1,0));gran=prod(m,rng(m,n,.25,.72,.24,1),weight)
 return prod(m,prod(m,irregular,bound),gran)

def chip_mask(m,v,x,z):
 # Actual B lower repair right-edge 21mm×110mm chip at x2.24,z.39. Narrow irregular wedge around exposed cut only.
 dx=absd(m,x,2.24);dz=absd(m,z,.39);n=noise(m,v,85,3);edge=prod(m,rng(m,dx,.015,.044,1,0),rng(m,dz,.038,.080,1,0));return prod(m,prod(m,edge,rng(m,n,.25,.72,.30,1)),.80)

# Verify actual tie/edge source geometry object anchors, without changing any geometry.
def bbox(o):
 from mathutils import Vector
 v=[o.matrix_world@Vector(x)for x in o.bound_box];return [[min(p[i]for p in v)for i in range(3)],[max(p[i]for p in v)for i in range(3)]]
def tiecheck(x,z):
 a=[]
 for o in s.objects:
  if not o.name.startswith('Retained cast tie plug'):continue
  b=bbox(o);c=((b[0][0]+b[1][0])/2,(b[0][2]+b[1][2])/2)
  if abs(c[0]-x)<1e-4 and abs(c[1]-z)<1e-4:a.append({'name':o.name,'actual_bounds':b})
 assert len(a)==1,(x,z,a);return a[0]
# Source B actual geometric chipped edge preserved; corroborate original source receipt.
B=G.parent/'floorfall_cloud_r12_material_B';assert sha(B/'B_ACTUAL_SOURCE_READBACK.json')=='e2e5e403d7f7a5628e291951e9b948d1a660ae432a471f563a0f1c683e02eb10';b=json.loads((B/'B_ACTUAL_SOURCE_READBACK.json').read_text());chips=[r for r in b['actual_changes']if r.get('physical_edge_spall')=='Real panel: right repair lower'];assert len(chips)==1 and chips[0]['edge_x']==2.24 and chips[0]['z']==.39 and chips[0]['depth_m']==.021 and chips[0]['height_m']==.11 and chips[0]['base_mesh_manifold_edge_incidence'];assert len(bpy.data.objects['Real panel: right repair lower'].data.vertices)==chips[0]['actual_vertices']

rows=[]
for name,tint,anchors,chip in [('Cast concrete | weathered warm grey',(.58,.535,.565),[(-1.95,.82,.058,.041,.62,57)],False),('Precast patch | pale mottled cement',(.56,.512,.535),[(.40,.72,.046,.040,.57,67),(1.98,.72,.061,.044,.67,49)],True)]:
 m=bpy.data.materials[name];bs=m.node_tree.nodes.get('Principled BSDF');repair=one(m,'local old spall and exposed aggregate');assert get(bs,'Base Color').node==repair
 # Only the repair branch gets radiometric correction. F actual broad diffuse and normal graph remain unchanged.
 old_rough=get(repair,2);assert old_rough.node.label=='E explicit linear base multiplier | not baked shadow';cm=node(m,'ShaderNodeMixRGB','G matched local repair linear diffuse calibration');cm.blend_type='MULTIPLY';cm.inputs[0].default_value=1.;put(m,cm,1,old_rough);put(m,cm,2,(*tint,1));put(m,repair,2,cm.outputs[0])
 # Exact B local mask has been reused by F across color/roughness/normal/physical-patch bump. Replace its source with compact physically anchored support.
 bump=one(m,'Local coarse aggregate spall depth');h=get(bump,'Height').node;assert h.operation=='MULTIPLY';oldlocal=get(h,0);factor=get(repair,0).node;assert factor.operation=='MULTIPLY'and get(factor,0)==oldlocal and abs(factor.inputs[1].default_value-.82)<1e-6
 oldlinks=[(l.to_node,l.to_socket)for l in list(oldlocal.links)];assert len(oldlinks)>=3
 v,x,y,z=coords(m);front=rng(m,absd(m,y,0),.010,.035,1,0);new=0.;bounds=[]
 for px,pz,rx,rz,w,scale in anchors:
  witness=tiecheck(px,pz);new=mn(m,'MAXIMUM',new,tie_mask(m,v,x,z,px,pz,rx,rz,w,scale));bounds.append({'anchor':witness,'kind':'compact irregular worn actual cast tie','world_x_bounds':[px-rx*1.2,px+rx*1.2],'world_z_bounds':[pz-rz*1.2,pz+rz*1.2],'world_y_bounds':[-.035,.035],'mask_max':w,'no_claim_new_physical_hole':True})
 if chip:new=mn(m,'MAXIMUM',new,chip_mask(m,v,x,z));bounds.append({'anchor':chips[0],'kind':'actual pre-existing geometry edge spall','world_x_bounds':[2.196,2.284],'world_z_bounds':[.31,.47],'world_y_bounds':[-.035,.035],'mask_max':.80})
 new=prod(m,new,front)
 for n,to in oldlinks:
  for lk in list(to.links):assert lk.from_socket==oldlocal;m.node_tree.links.remove(lk)
  m.node_tree.links.new(new,to)
 # Calibrated local repair retains its exact 1.2m old UV and original map bytes. Exact original mask scalar still couples F repair diffuse/rough/normal; now all driven by compact support above.
 rows.append({'material':name,'repair_linear_rgb_multiplier_approx_source_median_match':tint,'source_sample_calibration':{'rough_cast_linear_rgb_median':[.29594149,.30189198,.25828291],'fine_cast_linear_rgb_median':[.17126367,.16158375,.14603969],'rough_repair_linear_rgb_median':[.32505049,.32547729,.27370279],'fine_repair_linear_rgb_median':[.18294074,.16674068,.14603969],'source_sample_method':'actual original diffuse JPEG 8px grid, sRGB decoded to linear, approximate HSV saturation multiplier and prior shader tint; no source pixel edit or exact photometric claim'},'replaced_old_local_mask_consumer_count':len(oldlinks),'per_region_exact_zero_outside_support':bounds,'unsupported_old_base_oval_seam_ovals_removed':True,'F_main_fine_substrate_source_nodes_unchanged':True,'same_compact_mask_drives_all_three_local_PBR_roles_and_existing_patch_bump':True})
assert controls()==old and bpy.data.objects['Real panel: middle cast'].data.materials[0].name=='D one old board-form insert | CC0 slab scan'
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.threads_mode='FIXED';s.render.threads=4;s.render.filepath=str(G/'R12_material_G.png');assert not (G/'R12_material_G.blend').exists()and not(G/'R12_material_G.png').exists();s['Evidence']='G narrow local repair color/material support correction; F broad actual substrate, prior geometry and exact camera/daylight unchanged; not native or AAA.'
bpy.ops.wm.save_as_mainfile(filepath=str(G/'R12_material_G.blend'))
(G/'G_ACTUAL_LOCAL_REPAIR_READBACK.json').write_text(json.dumps({'state':'ACTUAL_G_COMPACT_REPAIR_MATERIAL_SOURCE_NOT_ART_NOT_NATIVE','exact_F_blend_sha256':sha(SRC),'exact_F_camera_daylight':old,'actual_source_images':raw,'actual_repair_scope_rows':rows,'existing_boardform_and_steel_untouched':True,'geometry_unchanged':True,'prior_uv_unchanged':True,'outside_old_and_new_local_repair_masks_main_shader_unchanged':True,'no_new_emission_or_global_color_normal_change':True},indent=2))
bpy.ops.render.render(write_still=True)
