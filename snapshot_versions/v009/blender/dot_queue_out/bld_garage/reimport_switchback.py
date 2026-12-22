"""Fresh re-import independent audit of both exact FBX artifacts and manifest, no export modifications."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;out=P/'reimport.json';assert not out.exists()
m=json.loads((P/'manifest.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
receipt={'files':{},'meshes':[],'routes':{},'doors':{},'lamps':{},'textures':[],'bindings':[],'failures':[]}
for role in ('shell','interior'):
 f=P/('switchback_'+role+'.fbx');receipt['files'][role]=hashlib.sha256(f.read_bytes()).hexdigest()
 old=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(f),use_manual_orientation=False,global_scale=1)
 for ob in s.objects:
  if ob not in old and ob.type=='MESH':ob['qa_role']=role
obs=[o for o in s.objects if o.type=='MESH'];deps=bpy.context.evaluated_depsgraph_get()
for ob in obs:
 me=ob.data;me.calc_loop_triangles();tri=len(me.loop_triangles);uv=me.uv_layers.active
 geo=0;bad=0
 for t in me.loop_triangles:
  a,b,c=[me.vertices[i].co for i in t.vertices]
  if (b-a).cross(c-a).length*.5<=1e-10:geo+=1
  if uv:
   p,q,r=[uv.data[i].uv for i in t.loops]
   if abs((q-p).cross(r-p))<=1e-12:bad+=1
  else:bad+=1
 mn=[min((ob.matrix_world@v.co)[k] for v in me.vertices) for k in range(3)]
 mx=[max((ob.matrix_world@v.co)[k] for v in me.vertices) for k in range(3)]
 receipt['meshes'].append({'name':ob.name,'role':ob['qa_role'],'tris':tri,'geo_zero':geo,'uv_zero':bad,'bounds':[mn,mx]})
 if not(0<tri<17000) or geo or bad:receipt['failures'].append(['mesh',ob.name,tri,geo,bad])
 if mn[0]<-12.01 or mn[1]<-12.01 or mx[0]>12.01 or mx[1]>12.01:receipt['failures'].append(['footprint',ob.name,mn,mx])
# Evaluate real link images and inspect local decoded sizes (2K primary, 1K donors marked).
materials={m for o in obs for m in o.data.materials if m}
def image_from(node,seen=None):
 if seen is None:seen=set()
 if node in seen:return None
 seen.add(node)
 if node.type=='TEX_IMAGE':return node.image
 for sk in node.inputs:
  for link in sk.links:
   q=image_from(link.from_node,seen)
   if q:return q
 return None
for mt in materials:
 if not mt.use_nodes:continue
 bs=next((n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not bs:continue
 for q in ('Base Color','Normal','Roughness','Metallic','Alpha'):
  sk=bs.inputs[q]
  if not sk.is_linked:continue
  im=image_from(sk.links[0].from_node)
  if im:
   f=Path(bpy.path.abspath(im.filepath));receipt['bindings'].append([mt.name,q,f.name,list(im.size)])
   if not f.is_file() or not all(im.size):receipt['failures'].append(['missing/malformed image',mt.name,q,str(f)])
for fn,meta in m['textures'].items():
 f=P/'textures'/fn
 if not f.is_file():receipt['failures'].append(['missing local texture',fn]);continue
 im=bpy.data.images.load(str(f),check_existing=True)
 actual=hashlib.sha256(f.read_bytes()).hexdigest();receipt['textures'].append([fn,list(im.size),actual])
 if list(im.size)!=meta['size_m'] or actual!=meta['sha256']:receipt['failures'].append(['texture hash/size mismatch',fn])
# Physical sample support, clear column and bidirectional sweep at each 0.20m route location.
def ray(p,vec,d):
 yes,loc,n,index,obj,ma=s.ray_cast(deps,Vector(p),Vector(vec),distance=d)
 return (loc,obj,n) if yes else (None,None,None)
def probe(p,dx,dy):
 x,y,z=p;z0=z+.24
 hit,obj,n=ray((x+dx,y+dy,z0),(0,0,-1),.39)
 if hit is None:return 'unsupported'
 if abs(hit.z-z)>.072 or n.z<.6:return 'step/tilted support:'+obj.name
 head,ob,nn=ray((x+dx,y+dy,hit.z+.07),(0,0,1),2.04)
 if head is not None:return 'head intrusion:'+ob.name
 return None
for name,path in m['walking_paths'].items():
 N=0;fail=[]
 for p,q in zip(path,path[1:]):
  a=Vector(p);b=Vector(q);d=b-a;steps=max(1,math.ceil(d.length/.16));h=Vector((-d.y,d.x,0));h.normalize()
  for j in range(steps+1):
   c=a.lerp(b,j/steps)
   for side in (-.31,0,.31):
    e=probe(c,h.x*side,h.y*side);N+=1
    if e:fail.append([list(c),side,e])
   if j<steps:
    c2=a.lerp(b,(j+1)/steps);v=(c2-c).normalized()
    for side in (-.31,0,.31):
     for height in (.20,1.0,2.00):
      for origin,direction in ((c,v),(c2,-v)):
       p=origin+h*side+Vector((0,0,height))
       hit,ob,nn=ray(p,direction,(c2-c).length)
       N+=1
       if hit is not None:fail.append([list(p),side,'sweep:'+ob.name])
 receipt['routes'][name]={'probes':N,'fail':fail[:80],'failure_count':len(fail)}
 if fail:receipt['failures'].append(['route',name,len(fail)])
for door in m['doors']:
 x,y,z=door['xyz'];x_axis=door['name'] in ('RepairToParts','RearCrossover')
 nx,ny=(1,0) if x_axis else (0,1);tx,ty=(-ny,nx);F=[];N=0
 for off in (-.31,0,.31):
  for a in (-.42,0,.42):
   p=(x+tx*off+nx*a,y+ty*off+ny*a,z);q=probe(p,0,0);N+=1
   if q:F.append(q)
  for zz in (.15,.7,1.4,2.1):
   for dr in (-1,1):
    hit,ob,nn=ray((x+tx*off-nx*dr*.45,y+ty*off-ny*dr*.45,z+zz),(nx*dr,ny*dr,0),.90);N+=1
    if hit is not None:F.append('door throat:'+ob.name)
 receipt['doors'][door['name']]={'probes':N,'fail':F}
 if F:receipt['failures'].append(['door',door['name'],len(F)])
for light in m['lights']:
 name=light['mesh'];xyz=Vector(light['xyz']);ob=next((o for o in obs if o.name==name),None)
 if ob:
  c=sum((ob.matrix_world@v.co for v in ob.data.vertices),Vector())/len(ob.data.vertices)
  distance=(xyz-c).length
  receipt['lamps'][name]={'distance':distance,'material':any(q and q.name.startswith('glow_a') for q in ob.data.materials)}
  if distance>.08 or not receipt['lamps'][name]['material']:receipt['failures'].append(['lamp',name,distance])
 else:receipt['failures'].append(['missing lamp',name])
# Individual equipment donor chunk groups permit true self-excluding support geometry queries.
from mathutils.bvhtree import BVHTree
trees=[]
for ob in obs:
 me=ob.data;trees.append((ob.name,BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(f.vertices) for f in me.polygons])))
def query_support(p,group,base):
 result=[]
 for name,tree in trees:
  if name.startswith(group+'_'):continue
  loc,n,i,d=tree.ray_cast(Vector(p),Vector((0,0,-1)),.34)
  if loc is not None and abs(loc.z-base)<=.085 and n.z>.55:result.append({'support_z':loc.z,'support_name':name,'gap_m':base-loc.z})
 return sorted(result,key=lambda q:abs(q['gap_m']))
receipt['equipment_support']=[]
for q in m.get('equipment_support',[]):
 if q['role'] not in ('i_car','i_tools','i_parts','i_stock_filled','s_dress','s_roof_plant'):continue
 x,y,z=q['center'];base=q['base_z'];dx,dy,h=q['dimensions'];results=[]
 for u,v in ((0,0),(-.30,0),(.30,0),(0,-.30),(0,.30),(-.27,-.22),(.27,.22)):
  hits=query_support((x+dx*u,y+dy*v,base+.09),q['group'],base)
  if hits:results.append(hits[0])
 receipt['equipment_support'].append({'id':q['id'],'group':q['group'],'role':q['role'],'center':q['center'],'base_z':base,'hits':results,'status':'supported' if results else 'no_support'})
 if not results:receipt['failures'].append(['equipment support',q['id'],q['center'],base])
receipt['summary']={'meshes':len(obs),'total_tris':sum(x['tris'] for x in receipt['meshes']),'max_tris':max(x['tris'] for x in receipt['meshes']),'primary_2k_count':sum(1 for x in receipt['textures'] if x[1]==[2048,2048]),'actual_1k_count':sum(1 for x in receipt['textures'] if x[1]==[1024,1024]),'route_probes':sum(v['probes'] for v in receipt['routes'].values()),'door_probes':sum(v['probes'] for v in receipt['doors'].values()),'failure_count':len(receipt['failures'])}
out.write_text(json.dumps(receipt,indent=2),encoding='utf8');print('SWITCHBACK_QA',json.dumps(receipt['summary']),json.dumps(receipt['failures'][:20]),flush=True)


