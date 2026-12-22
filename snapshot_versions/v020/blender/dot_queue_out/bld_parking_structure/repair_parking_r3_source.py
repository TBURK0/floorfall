"""R3 source-only candidate. No Blender run authorized by merely writing this file."""
import bpy as b,bmesh,json,hashlib,statistics,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
old=p.parent/'candidate_underpass_terrace_r2_exact'
pins={'parking_structure_master.blend':'b60d3570a042194be6b9f178627bc53a4374fe446201f6f7aaad19667fe90ab1','parking_structure_shell.fbx':'e0237b15fb47622749e82a90e890c62c000f6bae5a147c626fc6b7de1f15ff1a','parking_structure_interior.fbx':'b1d80ea1e34bfe2922ffc0e51fbfcd7c60daa73f8606e0e3ec8822e75f51d761','QA_INDEPENDENT.json':'01cfc53ec43a37e07b851ea457d397edddcdfc6c91910c771520fc73c28b1af7','manifest.json':'8aae3506d5e746ea2ce4f18a7cffc3339417b40cea955a26a48f5b3679aa9625'}
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert '--execute-reviewed-r3' in sys.argv, 'Source only until separately authorized'
for fn,h in pins.items():assert digest(old/fn)==h,(fn,'changed parent')
qa=json.loads((old/'QA_INDEPENDENT.json').read_text());m=json.loads((old/'manifest.json').read_text())
maps={fn:v['sha256'] for row in qa['bindings'].values() for fn,v in row.items()}
for fn,h in maps.items():assert digest(old/fn)==h
b.ops.wm.open_mainfile(filepath=str(old/'parking_structure_master.blend'))
groups={k:list(b.data.collections['EXPORT_'+k.upper()].objects) for k in ['shell','interior']}
allobs=groups['shell']+groups['interior'];obs={o.name:o for o in allobs}
assert len(obs)==len(allobs)==2195
for image in b.data.images:
 if image.filepath and Path(image.filepath.replace(chr(92),'/')).name in maps:
  image.filepath=str(old/Path(image.filepath.replace(chr(92),'/')).name)
# Grounded, physical cabinet translation. Original route unchanged.
cab=obs['CC0_P016_00_utility_box_02'];cab.location.x-=2.44
d=next(d for d in m['donor_instances'] if cab.name in d['names']);assert abs(d['origin_m'][0]+12.36)<.0001
d['origin_m'][0]=-14.8
b.context.view_layer.update()
def points(o):return [o.matrix_world@v.co for v in o.data.vertices]
def bounds(o):
 ps=points(o);return [min(v[i] for v in ps) for i in range(3)],[max(v[i] for v in ps) for i in range(3)]
lo,hi=bounds(cab)
assert abs((lo[0]+hi[0])/2+14.8)<.015 and abs(lo[2]-7.6)<.015
for o in allobs:
 if o==cab:continue
 # No actual geometry overlap with relocated cabinet volume, except shared floor boundary.
 ol,oh=bounds(o)
 if all(min(hi[i],oh[i])-max(lo[i],ol[i])>.012 for i in range(3)):
  # Broad phase followed by actual triangle surface intersection; fully-contained mesh is also forbidden.
  def single(a):
   me=a.evaluated_get(b.context.evaluated_depsgraph_get());mm=me.to_mesh()
   vv=[a.matrix_world@v.co for v in mm.vertices];ff=[list(f.vertices) for f in mm.polygons]
   me.to_mesh_clear();return BVHTree.FromPolygons(vv,ff)
  assert not single(cab).overlap(single(o)),('cabinet intersection',o.name)
  assert not all(lo[i]<ol[i] and oh[i]<hi[i] for i in range(3)),('inside cabinet',o.name)
# True source triangle repair: only these ten imported CC0 cover/wheel sets and chair.
repairs=[]
cars=[d for d in m['donor_instances'] if d['asset']=='covered_car'];assert len(cars)==10
chair=next(d for d in m['donor_instances'] if d['asset']=='plastic_monobloc_chair_01')
targets=[obs[n] for d in cars+[chair] for n in d['names']]
def repair(o):
 me=o.data;me.calc_loop_triangles();assert all(len(f.vertices)==3 for f in me.polygons)
 bm=bmesh.new();bm.from_mesh(me)
 bad=[f for f in bm.faces if f.calc_area()<=1e-10]
 gone=len(bad)
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY');bm.to_mesh(me);me.update()
 bm.free();u=me.uv_layers.active;assert u;scales=[]
 for f in me.polygons:
  loops=list(f.loop_indices);uv=[u.data[k].uv.copy() for k in loops]
  if abs((uv[1]-uv[0]).cross(uv[2]-uv[0]))<=1e-11:continue
  xyz=[me.vertices[me.loops[k].vertex_index].co for k in loops]
  for i,j in [(0,1),(1,2),(2,0)]:
   gl=(xyz[j]-xyz[i]).length;ul=(uv[j]-uv[i]).length
   if gl>1e-8 and ul>1e-8:scales.append(ul/gl)
 assert scales;density=statistics.median(scales);fixed=0;allzero=0
 for f in me.polygons:
  loops=list(f.loop_indices);uv=[u.data[k].uv.copy() for k in loops]
  if abs((uv[1]-uv[0]).cross(uv[2]-uv[0]))>1e-11:continue
  xyz=[me.vertices[me.loops[k].vertex_index].co for k in loops]
  i,j=max([(0,1),(0,2),(1,2)],key=lambda ij:(uv[ij[1]]-uv[ij[0]]).length)
  if (uv[j]-uv[i]).length<=1e-8:
   i,j=max([(0,1),(0,2),(1,2)],key=lambda ij:(xyz[ij[1]]-xyz[ij[0]]).length)
   edge=xyz[j]-xyz[i];assert edge.length>1e-8
   uv[j]=uv[i]+Vector((edge.length*density,0));u.data[loops[j]].uv=uv[j];allzero+=1
  k=3-i-j;ab=uv[j]-uv[i];edge=xyz[j]-xyz[i];v=xyz[k]-xyz[i]
  assert ab.length>1e-8 and edge.length>1e-8
  t=v.dot(edge)/edge.length_squared;alt=(v-edge*t).length;assert alt>1e-8
  u.data[loops[k]].uv=uv[i]+ab*t+Vector((-ab.y,ab.x)).normalized()*(alt*ab.length/edge.length)
  a,c,e=[u.data[k0].uv for k0 in loops];assert abs((c-a).cross(e-a))>1e-11
  fixed+=1
 if gone or fixed:repairs.append({'name':o.name,'removed':gone,'uv_repaired':fixed,'all_same_uv':allzero,'intact_density':density})
for o in targets:repair(o)
assert sum(r['removed'] for r in repairs)==22,repairs
assert sum(r['uv_repaired'] for r in repairs)==1360,repairs
assert sum(r['all_same_uv'] for r in repairs)==40,repairs
# Correct actual source material channel bindings. A source zero-metal factor is zero,
# not a blue ARM texture interpreted as metallic; retain pinned map evidence node.
zero={'fern_02','old_tyre','rusted_wheel_rim_01','rusted_wheel_rim_02','trashbag','weed_plant_02'}
processed=set()
for d in m['donor_instances']:
 a=d['asset']
 for n in d['names']:
  for mat in obs[n].data.materials:
   if not mat or mat in processed:continue
   processed.add(mat);nt=mat.node_tree;assert nt
   bs=next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED')
   for socket,fn,space in [('Base Color',a+'_diff_1k.jpg','sRGB'),('Roughness',a+'_1k_roughness.png','Non-Color'),('Metallic',a+'_1k_metalness.png','Non-Color'),('Normal',a+'_nor_gl_1k.jpg','Non-Color')]:
    assert fn in maps
    im=next((i for i in b.data.images if Path(i.filepath.replace(chr(92),'/')).name==fn),None)
    if im is None:im=b.data.images.load(str(old/fn),check_existing=True)
    im.colorspace_settings.name=space
    node=next((no for no in nt.nodes if no.type=='TEX_IMAGE' and no.image==im),None) or nt.nodes.new('ShaderNodeTexImage')
    node.image=im
    for l in list(bs.inputs[socket].links):nt.links.remove(l)
    if socket=='Metallic' and a in zero:bs.inputs[socket].default_value=0.;continue
    if socket=='Normal':
     normal=next((no for no in nt.nodes if no.type=='NORMAL_MAP'),None) or nt.nodes.new('ShaderNodeNormalMap')
     for l in list(normal.inputs['Color'].links):nt.links.remove(l)
     nt.links.new(node.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],bs.inputs[socket])
    else:nt.links.new(node.outputs['Color'],bs.inputs[socket])
# Pre-export full evaluated geometry, unchanged chunk limit and aggregate limit.
tri={};badg=[];badu=[];dg=b.context.evaluated_depsgraph_get()
for o in allobs:
 ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();u=me.uv_layers.active
 tri[o.name]=len(me.loop_triangles)
 for t in me.loop_triangles:
  if t.area<=1e-10:badg.append((o.name,t.index))
  if u is None:badu.append((o.name,t.index));continue
  a,c,e=[u.data[i].uv for i in t.loops]
  if abs((c-a).cross(e-a))<=1e-11:badu.append((o.name,t.index))
 ev.to_mesh_clear()
assert not badg and not badu,(badg[:20],badu[:20])
assert max(tri.values())<=17000 and sum(tri.values())<=500000
# Independently exercise the blocked exact route on evaluated native geometry,
# plus the relocated cabinet's five original support test locations before export.
def evaluated_tree(objects):
 vertices=[];polygons=[];names=[];dg=b.context.evaluated_depsgraph_get()
 for o in objects:
  ev=o.evaluated_get(dg);me=ev.to_mesh();k=len(vertices)
  vertices.extend(o.matrix_world@v.co for v in me.vertices)
  for f in me.polygons:polygons.append([k+i for i in f.vertices]);names.append(o.name)
  ev.to_mesh_clear()
 return BVHTree.FromPolygons(vertices,polygons),names
bt,ns=evaluated_tree(allobs)
st,sn=evaluated_tree([o for o in allobs if not o.name.startswith('CC0_')])
for u,v in [(0,0),(-.22,-.22),(-.22,.22),(.22,-.22),(.22,.22)]:
 x=(hi[0]+lo[0])/2+u*(hi[0]-lo[0]);y=(hi[1]+lo[1])/2+v*(hi[1]-lo[1])
 h,normal,idx,dist=st.ray_cast(Vector((x,y,lo[2]+.045)),Vector((0,0,-1)),.09)
 assert h is not None and abs(h.z-lo[2])<=.045 and sn[idx].startswith('Central parking reinforced deck'),('cabinet support',x,y,h)
path=[(-11.7,0,7.6),(-12.65,3,7.6),(-12.65,8.95,7.6),(-11.7,8.95,7.6)]
import math
for pp in (path,path[::-1]):
 for a,c in zip(pp,pp[1:]):
  a,c=Vector(a),Vector(c);delta=c-a;dist=delta.length;perp=Vector((-delta.y,delta.x,0)).normalized();N=max(1,math.ceil(dist/.16))
  for i in range(N+1):
   for off in (-.17,0,.17):
    pos=a.lerp(c,i/N)+perp*off
    h,normal,idx,dd=bt.ray_cast(pos+Vector((0,0,.09)),Vector((0,0,-1)),.18)
    assert h is not None and abs(h.z-pos.z)<=.09,('native route floor',pos)
    top,normal,idx,dd=bt.ray_cast(Vector((pos.x,pos.y,h.z+.045)),Vector((0,0,1)),2.055)
    assert top is None,('native route head',pos,ns[idx] if idx is not None else None)
  for off in (-.17,0,.17):
   for height in (.28,1.05,2.1):
    h,normal,idx,dd=bt.ray_cast(a+perp*off+Vector((0,0,height)),delta.normalized(),max(0,dist-.01))
    assert h is None,('native route sweep',height,ns[idx] if idx is not None else None)
# Export ONLY after actual preflight. Independently re-import both roles using validator.
for k,oo in groups.items():
 b.ops.object.select_all(action='DESELECT')
 for o in oo:o.select_set(True)
 b.context.view_layer.objects.active=oo[0]
 b.ops.export_scene.fbx(filepath=str(p/('parking_structure_'+k+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',apply_unit_scale=True)
m['triangles_by_object']=tri;m['status']='R3 candidate, pending independent QA and visual review';m['repair_receipt']=repairs
(p/'manifest.json').write_text(json.dumps(m,indent=2))
b.ops.wm.save_as_mainfile(filepath=str(p/'parking_structure_master.blend'))

