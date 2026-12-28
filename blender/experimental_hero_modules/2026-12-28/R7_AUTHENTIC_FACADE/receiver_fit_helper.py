"""R7 near-branch authentic Poly Haven wall/window pair replacement.
Use only after caller root grants actual Blender slot. Rigid source transform; no donor mesh/UV/normal changes.
Preflight returns HOLD without edits if a target intersects retained geometry or protected route.
"""
from pathlib import Path
import hashlib,json,collections,math
import bpy
from mathutils import Vector,Matrix
R6_SHA='7fb54bfaf876681998b3986ef6afd70fde3d388b0eab3d11ddd4c53d76627cec'
DONOR_SHA='dd9d23585c8f9ec5462883217ad0c0a49e294f58e18b4cfb43c5035cbcc71b03'
MANIFEST_SHA='e05c871d2924078a918a8088899c75e890cfb1190c44dda7e71127385b2a1925'
PREFIX='Near branch retained bay'
FACE_X=8.886666666666667
FRONT=-3.16
REAR=9.04
PITCH=3.6
DY=(REAR-FRONT)/3
EPS=.0006
TOL=.002
PAIR={'double':('wall_window_centered_double_03','window_centered_double_03'),'large':('wall_window_centered_large_03','window_centered_large_03')}
EXPECTED={'spandrel':1,'lintel':1,'jamb':2,'inset glazing':1,'track':2,'mullion':1,'sill':1}
DEFAULT_ROUTE=[[[9.5066666667,-4.63,.20],[12.4233333333,15.2,2.60]]]
def need(x,m):
 if not x:raise RuntimeError(str(m))
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify_sources(r6,donor,manifest):
 need(sha(r6)==R6_SHA and sha(donor)==DONOR_SHA and sha(manifest)==MANIFEST_SHA,'exact R6, final donor, donor manifest')
 q=json.loads(Path(manifest).read_text());need(q['source_normals_and_original_UV_preserved']is True and q['source_selection']['source_all_14_sha_md5_passed']is True,'verified original CC0 wrapper')
 return q
def closebox(a,b,tol=TOL):return all(abs(a[i][j]-b[i][j])<=tol for i in range(2)for j in range(3))
def bbox(points):
 q=list(points);need(q,'nonempty mesh')
 return [[min(v[i]for v in q)for i in range(3)],[max(v[i]for v in q)for i in range(3)]]
def worldbox(o,M=None):
 M=o.matrix_world if M is None else M
 if o.type=='MESH':return bbox(M@v.co for v in o.data.vertices)
 return bbox(M@Vector(v)for v in o.bound_box)
def aabb_overlap(a,b):
 return all(min(a[1][k],b[1][k])-max(a[0][k],b[0][k])>EPS for k in range(3))
def mid(a,k):return (a[0][k]+a[1][k])*.5
def load_templates(donor,manifest):
 """Load only four donor objects, leave them unlinked. Caller may instead pass same exact appended mapping."""
 need(sha(donor)==DONOR_SHA,'final donor file pin')
 names=[n for pair in PAIR.values()for n in pair]
 with bpy.data.libraries.load(str(donor),link=False)as (src,dst):
  need(set(names)<=set(src.objects),'required exact donor object names')
  dst.objects=names
 return {n:o for n,o in zip(names,dst.objects)}
def source_matrices(kind,templates,manifest):
 names=PAIR[kind];stats={x['name']:x for x in manifest['actual_import_stats']};base={}
 for n in names:
  o=templates[n];q=stats[n];o.data.calc_loop_triangles()
  need(o.type=='MESH' and o['source_name']==n and len(o.data.loop_triangles)==q['tris'] and o.data.has_custom_normals and [u.name for u in o.data.uv_layers]==q['uv_names'],'exact donor metadata '+n)
  # Material suffixed names are possible after appending; preserve the actual source slots, not invented look.
  need(len(o.data.materials)==len(q['materials']) and all(m and (m.name==v or m.name.startswith(v+'.'))for m,v in zip(o.data.materials,q['materials'])),'exact selected donor material slots '+n)
  m=list(o['source_base_matrix_identical_catalog_reset']);need(len(m)==16 and all(abs(a-b)<1e-6 for a,b in zip(m,q['source_matrix'])),'source catalog-reset matrix '+n)
  base[n]=Matrix([m[i:i+4]for i in range(0,16,4)])
  need(closebox(worldbox(o),q['gallery_world_bounds']),'exact donor gallery transform before rigid re-placement '+n)
 group=next(x for x in manifest['gallery_groups']if x['nodes']==list(names))
 b=bbox(base[n]@v.co for n in names for v in templates[n].data.vertices)
 need(closebox(b,group['source_common_bounds'])and abs(b[1][0]-b[0][0]-3)<TOL and abs(b[1][2]-b[0][2]-3)<TOL,'actual unit-scale 3x3 source pair')
 return names,base,b
def select_receiver(scene,floor,cell):
 need(floor in range(3) and cell in range(3),'near branch original 3 floors, 3 cells')
 yl=FRONT+cell*DY;yh=yl+DY;zl=floor*PITCH+.141;zh=(floor+1)*PITCH-.141
 selected=[];counts=collections.Counter();by={}
 for o in scene.objects:
  if o.type!='MESH':continue
  roles=[k for k in EXPECTED if o.name.startswith(PREFIX+' branch side '+k)]
  if len(roles)!=1:continue
  b=worldbox(o);role=roles[0]
  if yl+EPS<mid(b,1)<yh-EPS and zl-EPS<mid(b,2)<zh+EPS:
   selected.append(o);counts[role]+=1;by.setdefault(role,[]).append((o,b))
 need(dict(counts)==EXPECTED,('exact receiver 9-piece selection',floor,cell,dict(counts),[o.name for o in selected]))
 sp=by['spandrel'][0][1];li=by['lintel'][0][1]
 field=[[sp[0][0],sp[0][1],sp[0][2]],[sp[1][0],sp[1][1],li[1][2]]]
 need(abs(field[1][0]-FACE_X)<TOL and abs(field[1][0]-field[0][0]-.26)<TOL and abs(field[0][1]-(yl+.005))<TOL and abs(field[1][1]-(yh-.005))<TOL and abs(field[0][2]-zl)<TOL and abs(field[1][2]-zh)<TOL and abs(li[0][1]-sp[0][1])<TOL and abs(li[1][1]-sp[1][1])<TOL,'actual measured shared structural field')
 return selected,field
def structural_clip(scene,field,floor,cell,excluded):
 """Keep existing front pier and rear return, terminate new infill at their actual inner boundary."""
 low,high=field[0][1],field[1][1];seats=[]
 for o in scene.objects:
  if o.name in excluded or o.type!='MESH':continue
  role='street-side cast column segment'if cell==0 else 'back partition'if cell==2 else None
  if role is None or not o.name.startswith(PREFIX+' '+role):continue
  b=worldbox(o)
  if abs(b[0][2]-field[0][2])>TOL or abs(b[1][2]-field[1][2])>TOL:continue
  if b[0][0]>field[0][0]+TOL or b[1][0]<field[1][0]-TOL:continue
  if cell==0 and b[0][1]<low and b[1][1]>low:
   low=max(low,b[1][1]);seats.append({'name':o.name,'bounds':b,'end':'front'})
  if cell==2 and b[0][1]<high and b[1][1]>high:
   high=min(high,b[0][1]);seats.append({'name':o.name,'bounds':b,'end':'rear'})
 return low,high,seats
def filler(name,b,mat,collection):
 l,h=b;v=[(x,y,z)for x,y,z in [(l[0],l[1],l[2]),(h[0],l[1],l[2]),(h[0],h[1],l[2]),(l[0],h[1],l[2]),(l[0],l[1],h[2]),(h[0],l[1],h[2]),(h[0],h[1],h[2]),(l[0],h[1],h[2])]]
 f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(name,m);collection.objects.link(o);m.materials.append(mat)
 # Only the new structural infill uses a metric UV; no donor UV or source normal edits.
 uv=m.uv_layers.new(name='Neutral metric cement 1.2m')
 for poly in m.polygons:
  ax=max(range(3),key=lambda k:abs(poly.normal[k]));sgn=1 if poly.normal[ax]>=0 else -1
  for li in poly.loop_indices:
   p=m.vertices[m.loops[li].vertex_index].co
   u,w=(p.y*sgn,p.z)if ax==0 else (-p.x*sgn,p.z)if ax==1 else (p.x,p.y)
   uv.data[li].uv=(u/1.2,w/1.2)
 o['R7_receiver_infill_not_donor']=True
 return o
def replace_near_bay(scene,collection,templates,manifest,floor,cell,kind,route_volumes=DEFAULT_ROUTE,face_recess=0.):
 """Plan and install one whole source pair; HOLD with no edit on any positive-AABB or route clash.
 Rigid +90° Z maps donor outward -Y to receiver +X. Source real 3x3 unchanged.
 Optional recess must be explicitly chosen by caller; default true old exterior face alignment.
 """
 need(kind in PAIR and 0<=face_recess<=.085,'explicit measured face recess range')
 selected,field=select_receiver(scene,floor,cell);excluded={o.name for o in selected}
 names,base,common=source_matrices(kind,templates,manifest)
 rot=Matrix.Rotation(math.pi/2,4,'Z')
 wall_source=worldbox(templates[names[0]],base[names[0]])
 need(abs(wall_source[1][1]-wall_source[0][1]-.18)<TOL,'measured original wall depth')
 center_y=mid(field,1);center_z=mid(field,2)
 # R(+90): x'=-y, y'=x, z'=z. Source wall front -Y plane is set to measured old face.
 face=field[1][0]-face_recess
 shift=Vector((face+wall_source[0][1],center_y-mid(common,0),center_z-mid(common,2)))
 transforms={n:Matrix.Translation(shift)@rot@base[n] for n in names}
 pieces=[]
 for n in names:
  bb=worldbox(templates[n],transforms[n]);need(abs(transforms[n].to_3x3().determinant()-1)<1e-6,'rigid determinant +1')
  pieces.append({'role':'authentic donor','source':n,'bounds':bb})
 wb=pieces[0]['bounds'];need(abs(wb[1][0]-face)<TOL and abs(wb[1][1]-wb[0][1]-3)<TOL and abs(wb[1][2]-wb[0][2]-3)<TOL,'true rigid wall alignment')
 low,high,seats=structural_clip(scene,field,floor,cell,excluded)
 yl,yh=wb[0][1],wb[1][1];zl,zh=wb[0][2],wb[1][2];a,b=field[0][2],field[1][2];xl=field[0][0];xh=face
 need(low<=yl+EPS and high>=yh-EPS and zl>a and zh<b and xh-xl>.12,'true receiver surrounds unchanged module')
 fills=[('front narrow cast return',[[xl,low,zl],[xh,yl,zh]]),('rear narrow cast return',[[xl,yh,zl],[xh,high,zh]]),('lower cast field',[[xl,low,a],[xh,high,zl]]),('upper cast field',[[xl,low,zh],[xh,high,b]])]
 for label,bb in fills:
  need(all(bb[1][k]-bb[0][k]>.02 for k in range(3)),('positive structural infill dimension',label,bb))
  pieces.append({'role':'structural infill','source':label,'bounds':bb})
 # Conservative broad-phase: do not delete/shift existing utility, roof, street, other hero, existing route.
 retained=[]
 for o in scene.objects:
  if o.name in excluded or o.type not in ('MESH','CURVE'):continue
  # Actual scene bounds include untouched old mesh data and applied transforms; curve bound_box includes pipe thickness.
  bb=worldbox(o);retained.append((o.name,bb))
 hits=[]
 for p in pieces:
  for n,bb in retained:
   if aabb_overlap(p['bounds'],bb):hits.append({'candidate':p['source'],'incumbent':n,'incumbent_bounds':bb})
  for j,bb in enumerate(route_volumes):
   if aabb_overlap(p['bounds'],bb):hits.append({'candidate':p['source'],'protected_route':j,'route_bounds':bb})
 if hits:
  return {'state':'HOLD_NO_EDIT_CONSERVATIVE_POSITIVE_AABB','floor':floor,'cell':cell,'kind':kind,'field':field,'face_recess':face_recess,'planned':pieces,'structural_seats':seats,'hits':hits,'removed':[]}
 # All preflight clear; only now remove the exact nine selected predecessor fields.
 old=[{'name':o.name,'bounds':worldbox(o)}for o in selected]
 mat=next((m for m in templates[names[0]].data.materials if m and m.name.startswith('DONOR neutral ash cement rebind | CC0 rough_concrete')),None)
 need(mat is not None,'existing verified neutral scan material for narrow structural infill')
 for o in selected:bpy.data.objects.remove(o,do_unlink=True)
 actual=[]
 for n in names:
  source=templates[n];o=source.copy();o.data=source.data;o.name=f'R7 near F{floor} J{cell} {n}';collection.objects.link(o);o.matrix_world=transforms[n]
  need(o.data is source.data and o.data.has_custom_normals,'shared original donor mesh normals/UV no transform apply')
  o['R7_exact_donor_SHA256']=DONOR_SHA;o['R7_receiver_floor']=floor;o['R7_receiver_cell']=cell
  actual.append(o)
 for label,bb in fills:
  actual.append(filler(f'R7 near F{floor} J{cell} {label}',bb,mat,collection))
 bpy.context.view_layer.update()
 for o,p in zip(actual,pieces):need(closebox(worldbox(o),p['bounds']),'actual native placed object bounds equal preflight '+o.name)
 return {'state':'PAIRED_UNIT_SCALE_RECEIVER_REPLACED_NATIVE_BOUNDS_CLEAR_NOT_ART','floor':floor,'cell':cell,'kind':kind,'receiver_field':field,'face_recess':face_recess,'removed':old,'structural_seats':seats,'placed':[{'name':o.name,**p}for o,p in zip(actual,pieces)],'route_AABB_clear':True,'donor_transform':'rigid Z+90 determinant +1; shared mesh/UV/custom normals','donor_mesh_SHA256':DONOR_SHA}
