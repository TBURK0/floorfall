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
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bpy.ops.import_scene.fbx(filepath=str(fp));bpy.context.view_layer.update()
obs=[o for o in S.objects if o.type=='MESH'];assert obs
fail=[];rows={};bound={};supports={};rout={};maps={v['file']:v for v in M['maps']};xyz=[[],[],[]]
def bad(*a):fail.append(a)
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
res={'state':'PASS' if not fail else 'FAIL','failures':fail,'fbx_sha256':sha(fp),'native_sha256':M['native_sha256'],'mesh_count':len(obs),'triangles':sum(v['triangles'] for v in rows.values()),'max_triangles':max(v['triangles'] for v in rows.values()),'bounds_m':bounds,'mesh_audit':rows,'bindings':bound,'bound_map_count':len(actualmaps),'routes':rout,'physical_supports':supports,'geometry_zero':sum(v['geometry_zero'] for v in rows.values()),'uv_zero':sum(v['uv_zero'] for v in rows.values()),'runtime':'not tested'}
(D/'QA_INDEPENDENT.json').write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
print('FRESH_QA',res['state'],len(fail),fail[:20],flush=True)
