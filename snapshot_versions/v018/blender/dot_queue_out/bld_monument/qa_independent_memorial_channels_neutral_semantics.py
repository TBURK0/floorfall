"""Fresh independent reimport: actual mesh, local map, walk route and support contact audit."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from functools import lru_cache
D=Path(__file__).resolve().parent;M=json.loads((D/'manifest.json').read_text())
@lru_cache(None)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
fp=D/'annular_memorial_site.fbx';assert sha(fp)==M['shell_sha256'] and sha(D/'annular_memorial_master.blend')==M['native_sha256']
# The original strict receipt remains untouched. A successor may classify only an actually
# neutral, textureless constant Normal Map as equivalent to no authored normal image.
raw=D/'QA_INDEPENDENT.json';assert sha(raw)=='94c8a0c306efbdf6fb6c73cab222b6562e5815e8bb177a94bc7b7c5512c072be'
assert sha(fp)=='1b0515e10b16a4182e01cedbbb8cee3ee5d42b18dbb9148d49ca63f3730c1d69'
native=D/'annular_memorial_master.blend';assert sha(native)=='91f66a0f0cc2c579f936c22bbb4609faff37f20ccf90198efed96c670537d5c4'
assert sha(D/'manifest.json')=='f0fc3348c06baadef411114f0ce9896d29d9385b760a427511b1e71690ed3c48'
assert sha(D/'build_annular_memorial_exact.py')=='c4397916f908f6f070e119ef9635b644fe40088a0e5613defc37952a7042bfed'
assert all(sha(D/r['file'])==r['sha256'] for r in M['maps'])
raw_fail=json.loads(raw.read_text());assert raw_fail['state']=='FAIL'
flat_names={'Leaf tone 1','Ivy damp senescent','Leaf tone 0','Shallow stagnant water','Standing shallow water','Muted living leaf 2','Cloth','Unpainted dark foil and wet substrate','Muted living leaf 0','Dark olive fern frond','Ivy shadow olive','Dead dust glazing','Leaf tone 2','Ivy muted mature','glow_a','Faded building notes','Muted living leaf 1','Ivy understated midrib'}
assert {x[1] for x in raw_fail['failures']}==flat_names and len(raw_fail['failures'])==18 and all(x[0]=='normal_shader_chain' and x[2]=='NORMAL_MAP' for x in raw_fail['failures'])
def neutral_constant(node,link):
 c=tuple(node.inputs['Color'].default_value);strength=float(node.inputs['Strength'].default_value)
 ok=(node.type=='NORMAL_MAP' and link.from_socket.name=='Normal' and node.space=='TANGENT' and
     not node.inputs['Color'].is_linked and not node.inputs['Strength'].is_linked and c==(.5,.5,1.,1.) and math.isfinite(strength) and 0<=strength<=10)
 return {'pass':bool(ok),'space':node.space,'color':list(c),'strength':strength,'color_linked':node.inputs['Color'].is_linked,'strength_linked':node.inputs['Strength'].is_linked,'output':link.from_socket.name}
# Actual pinned native authoring datablocks, not name-only heuristics. No image node, no
# normal image declaration/link anywhere, and any existing neutral node must itself prove same.
bpy.ops.wm.open_mainfile(filepath=str(native));native_proof={}
for name in sorted(flat_names):
 ma=bpy.data.materials.get(name)
 if not ma or not ma.node_tree:
  native_proof[name]={'pass':False,'reason':'missing native material'};continue
 bs=[n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
 images=[{'node':n.name,'image':n.image.name if n.image else None} for n in ma.node_tree.nodes if n.type=='TEX_IMAGE']
 if len(bs)!=1 or images:
  native_proof[name]={'pass':False,'reason':'native shader not demonstrably textureless','images':images};continue
 links=bs[0].inputs['Normal'].links
 if not links:
  normal={'pass':True,'mode':'unlinked normal input'}
 elif len(links)==1 and links[0].from_node.type=='NORMAL_MAP':
  normal=neutral_constant(links[0].from_node,links[0]);normal['mode']='native tangent-neutral constant'
 else:
  normal={'pass':False,'mode':'native normal shader link not neutral'}
 # Any hidden image, bump, or separate normal graph disqualifies this flat classification.
 bad_nodes=[n.name for n in ma.node_tree.nodes if n.type in {'BUMP','NORMAL_MAP'} and (n.type=='BUMP' or not links or n!=links[0].from_node)]
 native_proof[name]={'pass':bool(normal['pass'] and not bad_nodes),'images':images,'normal':normal,'other_bump_normal_nodes':bad_nodes}
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bpy.ops.import_scene.fbx(filepath=str(fp));bpy.context.view_layer.update()
neutral_imported={}
obs=[o for o in S.objects if o.type=='MESH'];assert obs
fail=[];rows={};bound={};supports={};rout={};maps={v['file']:v for v in M['maps']};xyz=[[],[],[]]
def bad(*a):fail.append(a)
for name,proof in native_proof.items():
 if not proof['pass']:bad('native_flat_channel_unproven',name,proof)
for o in obs:
 me=o.data;me.calc_loop_triangles();u=me.uv_layers.active;ng=nu=0
 if not u:bad('missing_uv',o.name);continue
 for t in me.loop_triangles:
  a,b,c=[o.matrix_world@me.vertices[i].co for i in t.vertices]
  if (b-a).cross(c-a).length<1e-11:ng+=1
  v,w,x=[u.data[li].uv for li in t.loops];d=w-v;e=x-v
  if abs(d.x*e.y-d.y*e.x)<1e-12 or not all(math.isfinite(i) for vv in (v,w,x) for i in vv):nu+=1
  for p in (a,b,c):
   for j in range(3):xyz[j].append(p[j])
 for m in me.materials:
  if not m or not m.use_nodes:continue
  rr=bound.setdefault(m.name,{})
  for node in m.node_tree.nodes:
   if node.type!='TEX_IMAGE' or not node.image:continue
   im=node.image;p=Path(bpy.path.abspath(im.filepath)).resolve()
   if p.parent!=D.resolve() or not p.is_file() or tuple(im.size)!=(2048,2048):bad('map_path_size',m.name,im.name,str(p),list(im.size));continue
   if p.name not in maps or sha(p)!=maps[p.name]['sha256']:bad('map_hash',m.name,p.name)
   links=[[l.to_node.type,l.to_socket.name] for o2 in node.outputs for l in o2.links]
   if not links:bad('unlinked_map',m.name,p.name)
   rr[p.name]={'sha256':sha(p),'size':list(im.size),'links':links,'colorspace':im.colorspace_settings.name}
 n=len(me.loop_triangles);rows[o.name]={'triangles':n,'geometry_zero':ng,'uv_zero':nu}
 if n<1 or n>=17000 or ng or nu:bad('geometry',o.name,n,ng,nu)
bounds=[[min(v) for v in xyz],[max(v) for v in xyz]]
if bounds[0][0]<-24.0001 or bounds[0][1]<-24.0001 or bounds[0][2]<-.48 or bounds[1][0]>24.0001 or bounds[1][1]>24.0001:bad('bounds',bounds)
if len(obs)!=len(M['mesh_audit']) or sum(v['triangles'] for v in rows.values())!=sum(v['triangles'] for v in M['mesh_audit'].values()):bad('mesh_totals')
if S.unit_settings.system!='METRIC' or abs(S.unit_settings.scale_length-1)>.001:bad('units',S.unit_settings.system,S.unit_settings.scale_length)
actualmaps={k for rr in bound.values() for k in rr};expected={k for k,v in maps.items() if 'production' in v['roles']}
if actualmaps!=expected:bad('map_set_difference',sorted(expected-actualmaps),sorted(actualmaps-expected))
for prefix in ('Asphalt02 physically','Moss damp','Weathered ribbed','Corroded exposed','Patched corrugated','Recovered composite'):
 mm=[rr for k,rr in bound.items() if k.startswith(prefix)]
 if not mm:bad('missing_pbr',prefix);continue
 for rr in mm:
  targets={j[1] for v in rr.values() for j in v['links']}
  if not {'Base Color','Color','Roughness'}<=targets:bad('pbr_links',prefix,sorted(targets))

# Additional hard full role gate: individually follow actual fresh Principled sockets to exact map image,
# including Normal Map output -> BSDF Normal and separate opacity -> Alpha. Compare complete signatures
# to the preserved same-material frozen predecessor, not only file names or generic Color input.
FROZEN=D.parent/'candidate_broken_annular_memorial_r2_exact'
fq=FROZEN/'QA_INDEPENDENT.json'
assert sha(fq)=='6a2a7230ec533515108a41fb8b9b3ae6bf454c6fabb72c9ce73f741b608dc53c'
old=json.loads(fq.read_text())
assert old['state']=='FAIL' and old['failures']==[['unsupported','memorial_socket','RaisedMemorialSocket',0.07999999821186066,.025]]
def semantic(name):
 n=name.lower()
 if '_albedo.' in n or '_diff.' in n:return 'Base Color'
 if '_normal_gl.' in n or '_nor_gl.' in n:return 'Normal'
 if '_roughness.' in n or '_rough.' in n:return 'Roughness'
 if '_metalness.' in n or '_metallic.' in n:return 'Metallic'
 if '_opacity.' in n or '_alpha.' in n:return 'Alpha'
 raise AssertionError(('unclassified map role',name))
def actual_signature(ma):
 if not ma.node_tree:return []
 bs=[n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
 if len(bs)!=1:
  if any(n.type=='TEX_IMAGE' and n.image for n in ma.node_tree.nodes):bad('textured_bsdf_count',ma.name,len(bs))
  return []
 bs=bs[0];rr=[]
 for ch in ('Base Color','Roughness','Metallic','Normal','Alpha'):
  links=bs.inputs[ch].links
  if not links:continue
  if len(links)!=1:bad('surface_socket_multiple_links',ma.name,ch);continue
  node=links[0].from_node
  if ch=='Normal':
   if node.type=='NORMAL_MAP' and not node.inputs['Color'].links:
    evidence=neutral_constant(node,links[0]);evidence['native_proof']=native_proof.get(ma.name)
    # Only those explicitly untextured in BOTH pinned receipts and the actual native graph.
    # A mapped material, wrong color, linked strength, wrong tangent space/output, or unproven
    # source remains a hard failure. Neutral [0.5,0.5,1] has no tangent perturbation at any finite strength.
    valid=(ma.name in flat_names and ma.name in old['bindings'] and old['bindings'][ma.name]=={} and
           ma.name in raw_fail['bindings'] and raw_fail['bindings'][ma.name]=={} and
           native_proof.get(ma.name,{}).get('pass') and evidence['pass'] and
           not any(n.type=='TEX_IMAGE' for n in ma.node_tree.nodes))
    evidence['accepted']=bool(valid);neutral_imported[ma.name]=evidence
    if not valid:bad('normal_shader_chain',ma.name,node.type,evidence)
    continue
   if node.type!='NORMAL_MAP' or not node.inputs['Color'].links or links[0].from_socket.name!='Normal':bad('normal_shader_chain',ma.name,node.type);continue
   if len(node.inputs['Color'].links)!=1:bad('multiple_normal_inputs',ma.name);continue
   node=node.inputs['Color'].links[0].from_node
  if node.type!='TEX_IMAGE' or not node.image:bad('shader_channel_missing_image',ma.name,ch,node.type);continue
  im=node.image;p=Path(bpy.path.abspath(im.filepath)).resolve()
  ok=p.parent==D.resolve() and p.is_file() and p.name in maps and sha(p)==maps[p.name]['sha256'] and tuple(im.size)==(2048,2048) and semantic(p.name)==ch
  ok=ok and im.colorspace_settings.name==('sRGB' if ch=='Base Color' else 'Non-Color')
  if not ok:bad('exact_channel_role',ma.name,ch,p.name,str(p),im.colorspace_settings.name)
  rr.append({'channel':ch,'file':p.name,'sha256':sha(p) if p.is_file() else None,'colorspace':im.colorspace_settings.name,'checked':bool(ok)})
 return rr
def sig(rr):return tuple(sorted((r['channel'],r['sha256']) for r in rr))
expected={name:sig([{'channel':semantic(n),'sha256':v['sha256']} for n,v in rr.items()]) for name,rr in old['bindings'].items() if rr}
actual={};channel_roles={}
for ma in {m for ob in obs for m in ob.data.materials if m}:
 rr=actual_signature(ma)
 if not rr:continue
 actual[ma.name]=sig(rr);channel_roles[ma.name]=rr
 if not {'Base Color','Normal','Roughness'}<=set(r['channel'] for r in rr):bad('incomplete_full_PBR',ma.name)
 if 'Ivy/Moss wet cutout' in ma.name and 'Alpha' not in {r['channel'] for r in rr}:bad('missing_real_ivy_alpha',ma.name)
if set(neutral_imported)!=flat_names or not all(x['accepted'] for x in neutral_imported.values()):bad('neutral_placeholder_evidence_incomplete',sorted(set(flat_names)-set(neutral_imported)),sorted(set(neutral_imported)-set(flat_names)))
if actual!=expected:
 bad('material_channel_signature_difference',sorted(set(expected)-set(actual)),sorted(set(actual)-set(expected)),[(name,expected[name],actual[name]) for name in sorted(set(actual)&set(expected)) if actual[name]!=expected[name]])
if any('brick' in name.lower() or 'neon' in name.lower() for name in actual):bad('forbidden_surface_name')
if any(o.type=='LIGHT' for o in S.objects):bad('nonmesh_fixture_in_production')

def tree(objects):
 vs=[];fs=[]
 for o in objects:
  m=o.data;m.calc_loop_triangles();off=len(vs);vs.extend(o.matrix_world@v.co for v in m.vertices);fs.extend(tuple(off+j for j in t.vertices) for t in m.loop_triangles)
 assert fs
 return BVHTree.FromPolygons(vs,fs,all_triangles=True)
ALL=tree(obs)
def pref(*a):return [o for o in obs if o.name.startswith(a)]
def has(*a):return [o for o in obs if all(k.lower() in o.name.lower() for k in a)]
for n,ps in M['declared_routes'].items():
 before=len(fail);probes=steps=sweeps=0;maxstep=0
 for reverse in (False,True):
  path=ps[::-1] if reverse else ps
  for p0,p1 in zip(path,path[1:]):
   a,b=Vector(p0),Vector(p1);d=b-a;side=Vector((-d.y,d.x,0)).normalized();N=max(1,math.ceil(d.length/.18))
   for off in (-.50,-.25,0,.25,.50):
    prev=None
    for j in range(N+1):
     p=a.lerp(b,j/N)+side*off;probes+=1
     g,nn,ii,dd=ALL.ray_cast(p+Vector((0,0,.17)),Vector((0,0,-1)),.36)
     if g is None:bad('route_no_support',n,list(p));prev=None;continue
     if abs(g.z-p.z)>.075:bad('route_grade',n,list(p),g.z)
     h,nn,ii,dd=ALL.ray_cast(Vector((p.x,p.y,g.z+.12)),Vector((0,0,1)),2.05)
     if h is not None:bad('head',n,list(p),list(h))
     cur=Vector((p.x,p.y,g.z))
     if prev is not None:
      steps+=1;dz=abs(cur.z-prev.z);maxstep=max(maxstep,dz)
      if dz>.075:bad('step',n,dz,list(p))
      for z in (.18,.58,1.15,1.95):
       aa=Vector((prev.x,prev.y,max(prev.z,cur.z)+z));bb=Vector((cur.x,cur.y,max(prev.z,cur.z)+z));ray=bb-aa
       h,nn,ii,dd=ALL.ray_cast(aa,ray.normalized(),ray.length);sweeps+=1
       if h is not None:bad('sweep',n,off,z,list(h))
     prev=cur
 rout[n]={'both_directions':True,'clear_width_m':1.0,'probes':probes,'steps':steps,'sweeps':sweeps,'max_step_m':maxstep,'failures':len(fail)-before}
# Real meshed support groups; only accepted contact when actual nearest/overlap, never name alone.
def nearest(o,T):
 b=tree([o])
 if b.overlap(T):return 0.
 return min((q[3] for v in o.data.vertices if (q:=T.find_nearest(o.matrix_world@v.co))[0] is not None),default=1e9)
def contacts(label,subjects,targets,tol):
 if not subjects or not targets:bad('contact_missing',label,len(subjects),len(targets));return
 T=tree(targets);out=[]
 for o in subjects:
  ds=nearest(o,T);out.append({'name':o.name,'nearest_m':ds,'pass':ds<=tol})
  if ds>tol:bad('unsupported',label,o.name,ds,tol)
 supports[label]=out
grade=pref('MainPassage','WestApproachBank','EastMemorialHardstand','PlotBase')
contacts('memorial_footings',pref('MemorialFooting','ToppledFigurePlinth'),grade,.025)
contacts('memorial_socket',pref('RaisedMemorialSocket'),pref('MemorialFooting'),.025)
fin=pref('BrokenNorthTransferFin','LowerFracturedSouthFin')
contacts('fin_seated',fin,pref('RaisedMemorialSocket'),.025)
contacts('ribs_base',pref('VisiblePierRib','MemorialFixedSteelRib'),pref('RaisedMemorialSocket'),.035)
contacts('front_rib_standoffs_fin',pref('VisibleRibStandoff'),fin,.035)
contacts('front_rib_standoffs_rib',pref('VisibleRibStandoff'),pref('VisiblePierRib'),.035)
contacts('cap_rebar',pref('JaggedTipRebar'),fin,.05)
contacts('cap_hooks',pref('HookedTipRebar'),pref('JaggedTipRebar'),.04)
contacts('plaque_back',pref('MemorialPlaqueConcretePad'),fin,.045)
contacts('plaque_plate',pref('MemorialGlyphPlate'),pref('MemorialPlaqueConcretePad'),.045)
carving=has('actualtoppledcc0memorial','carved');foot=has('actualtoppledcc0memorial','bearing')
if not carving or not foot:bad('statue_components_missing',[o.name for o in has('actualtoppledcc0memorial')])
else:
 contacts('donor_carving_on_actual_fragments',carving,foot,.055)
 contacts('donor_footing_on_plaza_plinth',foot,pref('ToppledFigurePlinth'),.065)
contacts('kiosk_grounded',pref('KioskColumn'),grade,.04)
contacts('kiosk_roof_contact',pref('KioskRoof'),pref('KioskColumn'),.04)
contacts('service_footings',pref('ServiceFooting'),grade,.04)
contacts('service_columns',pref('ServiceVertical'),pref('ServiceFooting'),.04)
contacts('service_beams',pref('ServiceRoofLongBeam','ServiceRoofCrossBeam'),pref('ServiceVertical'),.045)
contacts('lamp_footings',pref('LampFooting','MemorialLampFooting'),grade,.04)
contacts('lamp_posts',pref('LampPost','MemorialLampPost'),pref('LampFooting','MemorialLampFooting'),.05)
contacts('cable_mounts_wall',pref('WallCableAnchor'),pref('BoundaryUpperTie','BoundaryPier'),.06)
# Every physical named light lens checked as exact emissive geometry and contact to own case/mount.
for marker in M['lights']:
 name=marker['name'];lens=pref('Lantern_'+name+'_Lens');case=pref('Lantern_'+name+'_Case');mount=pref('Lantern_'+name+'_Mount')
 contacts('light_'+name+'_lens',lens,case,.055);contacts('light_'+name+'_mount',mount,case,.06)
 if not lens or not any('glow_a' in m.name for o in lens for m in o.data.materials):bad('missing_emissive_marker_mesh',name)
 if lens:
  T=tree(lens);p=Vector(marker['xyz']);hit=T.find_nearest(p)
  if hit[0] is None or hit[3]>.055:bad('light_marker_position',name,p[:],hit[3])
# Cable geometry actual endpoints touch hanging anchors; every endpoint chosen by source anchor pattern independently recomputed.
cables=has('batch_cable','Corroded')
if not cables:bad('cable_missing')
else:
 T=tree(cables);a=pref('WallCableAnchor');contacts('cable_endpoints',a,cables,.055)

# Enforce actual independent reimport socket dimensions and the measured 0.010m physical embed.
socket=pref('RaisedMemorialSocket');footing=pref('MemorialFooting')
seat_check={'pass':False}
if len(socket)!=1 or len(footing)!=1:bad('socket_footing_group_count',len(socket),len(footing))
else:
 def bounds1(o):
  v=[o.matrix_world@a.co for a in o.data.vertices]
  return [[min(c[i] for c in v) for i in range(3)],[max(c[i] for c in v) for i in range(3)]]
 sb=bounds1(socket[0]);fb=bounds1(footing[0]);socket[0].data.calc_loop_triangles();nt=len(socket[0].data.loop_triangles);embed=fb[1][2]-sb[0][2];want=((5.1,-1.8,.23),(12.9,7.2,.56))
 t1=tree(socket);t2=tree(footing);hits=[]
 for x in (5.2,9.0,12.8):
  for y in (-1.7,2.7,7.1):
   lo=t1.ray_cast(Vector((x,y,.20)),Vector((0,0,1)),.2)[0];hi=t2.ray_cast(Vector((x,y,.30)),Vector((0,0,-1)),.2)[0]
   hits.append({'xyz':[x,y],'socket_low':lo.z if lo is not None else None,'footing_top':hi.z if hi is not None else None,'pass':bool(lo is not None and hi is not None and .0098<=hi.z-lo.z<=.0102)})
 cp=bool(t1.overlap(t2)) or all(r['pass'] for r in hits)
 ok=all(abs(sb[k][i]-want[k][i])<=1e-4 for k in range(2) for i in range(3)) and abs(fb[1][2]-.24)<=1e-4 and .0098<=embed<=.0102 and nt==12 and cp and all(r['pass'] for r in hits)
 seat_check={'socket_bounds':sb,'footing_bounds':fb,'actual_embed_m':embed,'socket_triangles':nt,'sampled_contact_checks':hits,'mesh_overlap_or_contact':cp,'pass':ok}
 if not ok:bad('actual_socket_seating',seat_check)

res={'state':'PASS' if not fail else 'FAIL','failures':fail,'fbx_sha256':sha(fp),'native_sha256':M['native_sha256'],'mesh_count':len(obs),'triangles':sum(v['triangles'] for v in rows.values()),'max_triangles':max(v['triangles'] for v in rows.values()),'bounds_m':bounds,'mesh_audit':rows,'bindings':bound,'bound_map_count':len(actualmaps),'routes':rout,'physical_supports':supports,'geometry_zero':sum(v['geometry_zero'] for v in rows.values()),'uv_zero':sum(v['uv_zero'] for v in rows.values()),'runtime':'not tested','exact_channel_roles':channel_roles,'expected_frozen_channel_signature_count':len(expected),'actual_channel_signature_count':len(actual),'socket_exact_seat':seat_check}
res['strict_raw_failure_sha256']=sha(raw);res['source_native_flat_proof']=native_proof;res['actual_neutral_untextured_import_proof']=neutral_imported
out=D/'QA_INDEPENDENT_NEUTRAL_SEMANTICS.json';assert not out.exists(),out
out.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
print('FRESH_QA',res['state'],len(fail),fail[:20],flush=True)
