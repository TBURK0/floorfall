import bpy,math,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
m=json.loads((d/'manifest.json').read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
roles={}
for role in ('shell','interior'):
 old=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(d/('capitol_beacon_'+role+'.fbx')))
 roles[role]=[o for o in bpy.context.scene.objects if o.type=='MESH' and o not in old]
 assert roles[role]
b=bpy.context.scene
assert b.unit_settings.system=='METRIC' and abs(b.unit_settings.scale_length-1)<1e-5
obs=roles['shell']+roles['interior']; vv=[]; pp=[]; maps=set(); counts={}
for o in obs:
 src=o.data;src.calc_loop_triangles();nt=len(src.loop_triangles);counts[o.name]=nt
 assert 0<nt<17000 and nt==m['triangles_by_object'][o.name],(o.name,nt)
 active=src.uv_layers.active;assert active
 assert not any(not math.isfinite(px) for v in active.data for px in v.uv),o.name
 for t in src.loop_triangles:
  a,c,e=[active.data[j].uv for j in t.loops]
  assert abs((c.x-a.x)*(e.y-a.y)-(c.y-a.y)*(e.x-a.x))>1e-12,(o.name,t.index)
 for mat in src.materials:
  if mat and mat.use_nodes:
   for node in mat.node_tree.nodes:
    if node.type=='TEX_IMAGE' and node.image:
     im=node.image; assert tuple(im.size)==(2048,2048), (im.name,im.size); maps.add(str(Path(bpy.path.abspath(im.filepath)).resolve()).lower())
 o0=len(vv);vv.extend(o.matrix_world@v.co for v in src.vertices);pp.extend([tuple(o0+i for i in f.vertices) for f in src.polygons])
bounds=[[min(p[i] for p in vv) for i in range(3)],[max(p[i] for p in vv) for i in range(3)]]
assert min(bounds[0][0:2])>=-12 and max(bounds[1][0:2])<=12,bounds
assert len([o for o in obs if o.name.startswith(('Lantern_','Sign_','Blade_'))])==3
for lamp in m['lights']:
 obj=next(x for x in obs if x.name==lamp['mesh'])
 assert len(obj.data.materials)==1 and obj.data.materials[0].name.split('.')[0]=='glow_a'
 pts=[obj.matrix_world@v.co for v in obj.data.vertices]
 anchor=[(max(v[i] for v in pts)+min(v[i] for v in pts))*.5 for i in range(3)]
 assert (Vector(anchor)-Vector(lamp['xyz'])).length<.01
tree=BVHTree.FromPolygons(vv,pp)
def ray(p,di,dist):return tree.ray_cast(Vector(p),Vector(di),dist)[0]
assert ray((0,3.8,1.5),(0,0,1),3.6) is None # open roof, no invisible ceiling at court center
assert ray((0,-5.2,1.5),(0,0,1),3.6) is not None # covered center hall
def check_path(name,points):
 steps=0; minH=20.; minZ=20.; maxZ=-20.; centers=[]; lane_prev={}
 for p,q in zip(points,points[1:]):
  a=Vector(p); c=Vector(q); L=math.hypot(c.x-a.x,c.y-a.y)
  if L<.001:continue
  perp=Vector((-(c.y-a.y)/L,(c.x-a.x)/L,0)); N=math.ceil(L/.13)
  lane_prev={}
  for j in range(N+1):
   w=a.lerp(c,j/N)
   for off in (-.40,-.20,0,.20,.40):
    x,y,_=w+perp*off; foot=ray((x,y,1.5),(0,0,-1),1.72)
    assert foot is not None,(name,'no support',x,y)
    assert -.02<=foot.z<=.68 and abs(foot.z-w.z)<.31,(name,'elevation',x,y,foot.z,w.z)
    top=ray((x,y,foot.z+.038),(0,0,1),5)
    H=round(top.z-foot.z,4) if top else 20
    assert H>=2.10,(name,'headroom',x,y,foot.z,H)
    for hz in (.43,1.03,1.74):
     point=Vector((x,y,foot.z+hz)); k=(off,hz)
     if k in lane_prev:
      old=lane_prev[k]; dz=point-old; blocker=ray(old,dz.normalized(),dz.length-.001) if dz.length>.003 else None
      assert blocker is None,(name,'horizontal body sweep',k,point,blocker)
     lane_prev[k]=point
    if off==0:
     if centers and (Vector((x,y,0))-centers[-1].xy.to_3d()).length<.16:assert abs(centers[-1].z-foot.z)<.19,(name,'riser',centers[-1],foot)
     centers.append(Vector((x,y,foot.z)))
    minH=min(minH,H);minZ=min(minZ,foot.z);maxZ=max(maxZ,foot.z);steps+=1
 print('LIVE_EXPORT_GEOMETRY_ROUTE',name,steps,round(minZ,4),round(maxZ,4),minH,flush=True)
for name,points in m['walking_paths'].items():
 check_path(name+'_out',points);check_path(name+'_back',list(reversed(points)))
for stairs in m['short_stairs']:
 a=Vector(stairs['start']);c=Vector(stairs['finish']);uv=(c-a);uv.z=0;uv.normalize()
 expected=[.185,.345,.505,.665]; own=[]
 for i in range(4):
  pt=a + uv*(.144+.29*i)
  # The side stairs' declared starts are their risers, and first probes physically pick each tread.
  ft=ray((pt.x,pt.y,1.55),(0,0,-1),1.61)
  assert ft and abs(ft.z-expected[i])<.025,(stairs['id'],i,pt,ft)
  own.append(round(ft.z,4))
 print('EXACT_TREADS',stairs['id'],own,flush=True)
for c in m['chest_slots']:
 x,y,z=c['xyz'];W,L=c['footprint_clear_m']
 assert all((f:=ray((x+dx,y+dy,1.52),(0,0,-1),1.6)) and abs(f.z-z)<.04 for dx in (-W*.45,0,W*.45) for dy in (-L*.45,0,L*.45))
print('CAPITOL59_ROUNDTRIP',len(roles['shell']),len(roles['interior']),sum(counts.values()),max(counts.values()),len(maps),bounds,flush=True)
