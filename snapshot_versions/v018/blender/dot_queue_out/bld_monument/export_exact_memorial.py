"""Exact outdoor candidate export from source correction; isolated new directory, independent map byte copies."""
import bpy,math,json,hashlib,shutil,re
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
FROZEN=D.parent/'candidate_broken_annular_memorial_r2_exact'
PINS={'build_annular_memorial_exact.py': '3755972a6c9fc087ce685ac84d32a031f75b52b2ffb66cfab7bf9523509f6e1c', 'export_exact_memorial.py': '7b46a0b13a83f06cca25c8c9707ce00288df7a7d04f301f786d4573b8ccc88a2', 'qa_independent_memorial.py': 'cb2dca9dbb804fe811ffbbf94b227268b4edb03b4e439f79eb7a1e7783822cd8', 'render_exact_memorial.py': '3a5be0063688fa904b8b934d733f11a5f93a26df337aff32c47903f1d43f7179', 'stage_memorial_context.py': 'fb2b5061cb9d4d3a068fd38234a3a20c66a44b3e16da2b6d55d99c154eadab31', 'QA_INDEPENDENT.json': '6a2a7230ec533515108a41fb8b9b3ae6bf454c6fabb72c9ce73f741b608dc53c', 'manifest.json': '60b6edf43e3abbb44466aab74b393ea45cefdcce9eafb2532f029f899404d65c', 'annular_memorial_site.fbx': '42104f1274cee5c6179600f2446adffc6909ae561e17b78f363cee6c0dbde848', 'annular_memorial_master.blend': 'fca69c4abd0916987c5e62deb4f92a65d8fcd2bcce55543d17db389bddf1c937'}
def frozen_sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert all(frozen_sha(FROZEN/f)==h for f,h in PINS.items()),'frozen evidence mismatch'
old_manifest=json.loads((FROZEN/'manifest.json').read_text())
assert all(frozen_sha(FROZEN/r['file'])==r['sha256'] for r in old_manifest['maps'])
assert json.loads((FROZEN/'QA_INDEPENDENT.json').read_text())['state']=='FAIL'
exec(compile((D/'build_annular_memorial_exact.py').read_text(encoding='utf-8'),str(D/'build_annular_memorial_exact.py'),'exec'),globals())
assert not errs,errs
site=list(roles['shell']);assert site
# Author source BVH proof: socket foundation must actually intersect the footing.
from mathutils.bvhtree import BVHTree
def only(n):
 r=[o for o in site if o.name==n];assert len(r)==1,(n,len(r));return r[0]
def bt(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def bb(o):
 v=[o.matrix_world@v.co for v in o.data.vertices];return [[min(c[i] for c in v) for i in range(3)],[max(c[i] for c in v) for i in range(3)]]
socket,foot=only('RaisedMemorialSocket'),only('MemorialFooting')
sb,fb=bb(socket),bb(foot)
expected=((5.1,-1.8,.23),(12.9,7.2,.56))
assert all(abs(sb[j][i]-expected[j][i])<1e-5 for j in range(2) for i in range(3)),sb
assert abs(fb[1][2]-.24)<1e-5 and .00999<fb[1][2]-sb[0][2]<.01001,(sb,fb)
assert bt(socket).overlap(bt(foot)) or all(bt(foot).ray_cast(Vector((x,y,.30)),Vector((0,0,-1)),.20)[0] is not None for x in (5.2,9.0,12.8) for y in (-1.7,2.7,7.1))
print('SEATED_SOCKET_AUTHOR_BOUNDS',sb,fb,flush=True)
role='stage';exec(compile((D/'stage_memorial_context.py').read_text(encoding='utf-8'),str(D/'stage_memorial_context.py'),'exec'),globals())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
# Real evaluated geometry normalized once. Retain material subdivisions and valid UVs; drop only zero-area faces;
# reproject mathematically degenerate UV triangles using actual triangle metric axes.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rows={};dropped=0;repaired=0
for o in site:
 old=o.data;me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.calc_loop_triangles();u=me.uv_layers.active
 verts=[tuple(v.co) for v in me.vertices];faces=[];uvs=[];smooth=[];mats=[];fixed=lost=0
 for t in me.loop_triangles:
  a,b,c=[Vector(verts[i]) for i in t.vertices];normal=(b-a).cross(c-a)
  if normal.length<1e-11:lost+=1;continue
  tex=[tuple(u.data[li].uv) for li in t.loops] if u else [(0,0)]*3
  a2,b2,c2=[Vector(v) for v in tex];d1=b2-a2;d2=c2-a2
  if not all(math.isfinite(x) for vv in tex for x in vv) or abs(d1.x*d2.y-d1.y*d2.x)<1e-12:
   ax=max(range(3),key=lambda i:abs(normal[i]));xx,yy=[i for i in range(3) if i!=ax];rep=me.materials[t.material_index].get('repeat_m',1.0);tex=[(v[xx]/rep,v[yy]/rep) for v in (a,b,c)];fixed+=1
  faces.append(tuple(t.vertices));uvs.append(tex);smooth.append(me.polygons[t.polygon_index].use_smooth);mats.append(t.material_index)
 assert faces and len(faces)<17000,(o.name,len(faces))
 nn=bpy.data.meshes.new(o.name+'_metric_normalized');nn.from_pydata(verts,[],faces);nn.update()
 for m in me.materials:nn.materials.append(m)
 uu=nn.uv_layers.new(name='MetricUV')
 for p in nn.polygons:
  p.material_index=mats[p.index];p.use_smooth=smooth[p.index]
  for j,li in enumerate(p.loop_indices):uu.data[li].uv=uvs[p.index][j]
 o.modifiers.clear();o.data=nn
 bpy.data.meshes.remove(me)
 if old.users==0:bpy.data.meshes.remove(old)
 nn.calc_loop_triangles();dropped+=lost;repaired+=fixed
 rows[o.name]={'triangles':len(nn.loop_triangles),'zero_geometry_removed':lost,'zero_uv_reprojected':fixed}
# True footprint check now, not after archiving. Any empty unused vertex excluded from bound test only when not in triangles.
bounds=[[],[],[]]
for o in site:
 me=o.data;used={v for t in me.loop_triangles for v in t.vertices}
 for i in used:
  w=o.matrix_world@me.vertices[i].co
  for j in range(3):bounds[j].append(w[j])
world_bounds=[[min(a) for a in bounds],[max(a) for a in bounds]]
assert rows==old_manifest['mesh_audit'], 'unintended mesh count or normalization change'
assert all(abs(world_bounds[j][i]-old_manifest['author_world_bounds'][j][i])<1e-5 for j in range(2) for i in range(3)), 'unintended footprint or height change'
assert json.loads(json.dumps(routes))==old_manifest['declared_routes'] and json.loads(json.dumps(lights))==old_manifest['lights'], 'unintended route or light changes'
print('AUTHOR_BOUND',world_bounds,'TRIS',sum(v['triangles'] for v in rows.values()),'MESH',len(rows),'UV',repaired,'GEOM',dropped,flush=True)
assert world_bounds[0][0]>=-24.0001 and world_bounds[0][1]>=-24.0001 and world_bounds[0][2]>=-.48 and world_bounds[1][0]<=24.0001 and world_bounds[1][1]<=24.0001,world_bounds
# Preflight actual bound nodes only; byte-copy each digest once for whole native, preserving stage-only roles.
bound={};image_paths={};map_records=[];used_images={}
for name,objects in [('production',site),('review',roles['stage'])]:
 for o in objects:
  if o.type!='MESH':continue
  for mat in o.data.materials:
   if not mat or not mat.use_nodes:continue
   for node in mat.node_tree.nodes:
    if node.type!='TEX_IMAGE' or not node.image:continue
    im=node.image
    if im not in used_images:used_images[im]=set()
    used_images[im].add(name)
for im,rr in used_images.items():
 p=Path(bpy.path.abspath(im.filepath)).resolve()
 assert p.is_file() and tuple(im.size)==(2048,2048),(im.name,p,im.size)
 h=sha(p);n=p.stat().st_size
 if h not in bound:
  basename=re.sub(r'[^A-Za-z0-9_.-]','_',p.name);name=h[:10]+'_'+basename
  target=D/name;assert not target.exists()
  with p.open('rb') as f,target.open('xb') as g:shutil.copyfileobj(f,g)
  assert sha(target)==h and target.stat().st_nlink==1
  bound[h]={'file':name,'bytes':n,'sha256':h,'roles':sorted(rr),'source':str(p.relative_to(Q)) if p.is_relative_to(Q) else str(p)}
 else:bound[h]['roles']=sorted(set(bound[h]['roles'])|rr)
 target=D/bound[h]['file'];im.filepath=str(target);im.reload();image_paths[im.name]=bound[h]['file']
 map_records.append({'image':im.name,'file':bound[h]['file'],'sha256':h,'roles':sorted(rr)})
# Export exact production objects; stage only context/light excluded. All mesh coordinates remain m.
bpy.ops.object.select_all(action='DESELECT')
for o in site:o.select_set(True)
bpy.context.view_layer.objects.active=site[0]
fp=D/'annular_memorial_site.fbx';assert not fp.exists()
bpy.ops.export_scene.fbx(filepath=str(fp),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,path_mode='RELATIVE',embed_textures=False)
for im in used_images:im.filepath='//'+image_paths[im.name]
native=D/'annular_memorial_master.blend';assert not native.exists()
manifest={'job':'bld_monument','kind':'outdoor','plot_m':[48,48],'origin_m':[0,0,0],'units':'m','up':'Z','declared_routes':routes,'lights':lights,'donors':donors,'mesh_audit':rows,'author_world_bounds':world_bounds,'maps':sorted(bound.values(),key=lambda r:r['file']),'map_references':map_records,'native_stage_roles':'context geometry and review lights not exported','quality':'bounded modular candidate; HERO RETURN 43/100; independent fresh reimport required; no Studio/runtime','normalization':{'removed_zero_geometry':dropped,'reprojected_degenerate_uv':repaired}}
# Native retains stage materials and review atmosphere; all local textures pinned, hide context in editing view only.
for o in roles['stage']:o.hide_render=True;o.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=str(native))
manifest['shell_sha256']=sha(fp);manifest['native_sha256']=sha(native)
(D/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print('EXACT_EXPORTED',len(site),'TRIS',sum(v['triangles'] for v in rows.values()),'MAPS',len(bound),manifest['shell_sha256'],manifest['native_sha256'],flush=True)
