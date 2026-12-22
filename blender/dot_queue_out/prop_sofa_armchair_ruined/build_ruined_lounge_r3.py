from pathlib import Path
import json,math,random
import bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r3'").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def load_mesh(id):
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(D/f'donor_{id}.fbx'),use_manual_orientation=False,global_scale=1)
 r=[o for o in bpy.context.scene.objects if o not in before and o.type=='MESH']
 for o in r:
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 return r
def material(prefix,finish):
 import numpy as np
 m=bpy.data.materials.new('Muted damp '+prefix);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 for name,target in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  files=sorted(D.glob(f'{prefix}_{name}.*')); assert len(files)==1,files
  source=files[0];side=out/source.name
  if not side.exists():shutil.copyfile(source,side)
  im=bpy.data.images.load(str(side),check_existing=True);im.colorspace_settings.name='sRGB' if name=='albedo' else 'Non-Color'
  if tuple(im.size)!=(2048,2048):im.scale(2048,2048)
  if name=='albedo':
   p=np.empty(2048*2048*4,dtype=np.float32);im.pixels.foreach_get(p);p=p.reshape(2048,2048,4)
   rgb=p[:,:,:3].copy(); g=rgb.mean(axis=2)
   u=(np.arange(2048)/2048)[None,:];v=(np.arange(2048)/2048)[:,None]
   r=.48+.24*np.sin(u*29.3+v*46.9)*np.cos(v*23.3-u*12.2)+.24*np.cos(u*21.7-v*31.5)
   mask=np.clip(r*.53+.17,0,.65)
   base=np.array(finish,dtype=np.float32)[None,None,:]
   p[:,:,:3]=np.clip(rgb*.21+(g[:,:,None]*.64+.36)*base*(.85+(.5-mask)*.43)[:,:,None],0,1)
   dst=out/f'aged_{prefix}_albedo.png'
   if not dst.exists():
    g=bpy.data.images.new('Upholstery damp grade '+prefix,width=2048,height=2048,alpha=False,float_buffer=False)
    g.colorspace_settings.name='sRGB';g.pixels.foreach_set(np.ascontiguousarray(p).ravel());g.update()
    g.filepath_raw=str(dst);g.file_format='PNG';g.save()
   im=bpy.data.images.load(str(dst),check_existing=True)
  elif source.suffix.lower()!='.png':
   dst=out/f'{prefix}_{name}_linear.png'
   if not dst.exists():im.filepath_raw=str(dst);im.file_format='PNG';im.save()
   im=bpy.data.images.load(str(dst),check_existing=True)
  im.colorspace_settings.name='sRGB' if name=='albedo' else 'Non-Color'
  n=nt.nodes.new('ShaderNodeTexImage');n.image=im
  if name!='normal_gl':nt.links.new(n.outputs[0],bs.inputs[target])
  else:
   no=nt.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.55
   nt.links.new(n.outputs[0],no.inputs['Color']);nt.links.new(no.outputs[0],bs.inputs['Normal'])
 if prefix!='legs':
  bs.inputs['Sheen Weight'].default_value=.32
  bs.inputs['Specular IOR Level'].default_value=.20
 return m
def tt(obs):
 v=[];fs=[]
 for o in obs:
  m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;n=len(v)
  v.extend(o.matrix_world@p.co for p in m.vertices)
  fs.extend(tuple(n+i for i in f.vertices) for f in m.polygons)
 return BVHTree.FromPolygons(v,fs)
def stroke(name,a,b,r,mt):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)*.5,r,(b-a).length,mt,b-a,8,.00035)
def cutter(x,y,z,rx,ry,phi):
 n=14
 xy=[]
 for i in range(n):
  th=2*math.pi*i/n;g=random.uniform(.72,1.19)
  xx=math.cos(th)*rx*g; yy=math.sin(th)*ry*g
  xy.append((x+xx*math.cos(phi)-yy*math.sin(phi),y+xx*math.sin(phi)+yy*math.cos(phi)))
 vs=[Vector((a,b,h)) for h in (z-.064,z+.149) for a,b in xy]
 f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
 for i in range(n):j=(i+1)%n;f.append((i,j,j+n,i+n))
 tool=part('Temporary closed damage volume',vs,f,None,width=0) if False else None
 me=bpy.data.meshes.new('Finite seat surgery test mesh');me.from_pydata(vs,[],f);me.update()
 tool=bpy.data.objects.new('Temporary closed damage volume',me);bpy.context.collection.objects.link(tool)
 return tool,xy
def cut(obj,x,y,rx,ry,angle,soft,foam,thread):
 surface=tt([obj]); pre=surface.ray_cast(Vector((x,y,.98)),Vector((0,0,-1)),.935)[0]
 assert pre is not None and .29<pre.z<.57,(obj.name,pre)
 z=pre.z
 c,outline=cutter(x,y,z,rx,ry,angle)
 mod=obj.modifiers.new('Physical interior-revealing upholstery tear','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=c
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(c,do_unlink=True)
 bpy.context.view_layer.update()
 after=tt([obj]).ray_cast(Vector((x,y,.98)),Vector((0,0,-1)),.94)[0]
 assert after is None or after.z<z-.027,(obj.name,z,after)
 extras=[]
 # A true inset foam layer closes the gouge without reverting to a painted hole.
 ring=[]
 for xa,ya in outline:ring.append(Vector((x+(xa-x)*.91,y+(ya-y)*.88,z-.047+random.uniform(-.004,.009))))
 foamv=[]
 for s in (1.0,.69,.38):
  for p in ring:
   foamv.append(Vector((x+(p.x-x)*s,y+(p.y-y)*s,z-.054+(p.z-(z-.054))*s+random.uniform(-.002,.0035))))
 n=len(ring);faces=[]
 for rr in (0,1):
  for i in range(n):
   j=(i+1)%n;faces.append((rr*n+i,rr*n+j,(rr+1)*n+j,(rr+1)*n+i))
 foamv.append(Vector((x,y,z-.056)))
 for i in range(n):faces.append((2*n+i,2*n+(i+1)%n,3*n))
 residue=part('Visible recessed irregularly porous foam',foamv,faces,foam,width=0)
 for p in residue.data.polygons:p.use_smooth=True
 extras.append(residue)
 matte=foam.copy();matte.name='Soft dark inner fabric torn rim'
 mb=matte.node_tree.nodes.get('Principled BSDF');mb.inputs['Base Color'].default_value=(.105,.109,.075,1)
 obj.data.materials.append(matte); idx=len(obj.data.materials)-1
 for fp in obj.data.polygons:
  q=obj.matrix_world@fp.center
  if abs(q.x-x)<rx*1.24 and abs(q.y-y)<ry*1.48 and (z-.068)<q.z<(z+.003) and abs(fp.normal.z)<.55:
   fp.material_index=idx
 for i,(xa,ya) in enumerate(outline):
  if i%3==2:continue
  xb,yb=outline[(i+1)%len(outline)]
  xm=(xa+xb)*.5;ym=(ya+yb)*.5
  plate=surface.ray_cast(Vector((xm,ym,.98)),Vector((0,0,-1)),.93)[0]
  if plate is None:continue
  sc=1.10+random.uniform(.03,.16)
  edge=Vector((x+(xm-x)*sc,y+(ym-y)*sc,plate.z-.002))
  tip=Vector((x+(xm-x)*.72,y+(ym-y)*.72,plate.z+.006+random.uniform(.004,.020)))
  vv=[Vector((xa,ya,plate.z-.002)),Vector((xb,yb,plate.z-.002)),tip,edge]
  extras.append(part('Ragged folded satin inner flap',vv,[(0,1,2),(0,2,3)],soft,width=0))
  if i%2==0:
   for j in range(2):
    cutbit=edge.lerp(tip,.33+j*.20)
    extras.append(stroke('Broken beige threads pull from actual tear edge',cutbit,cutbit+(tip-edge)*.35,.0019,thread))
 return extras,z,after.z if after else None
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 bad=[f for f in bm.faces if f.calc_area()<=1e-10]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
 me=o.data;uv=me.uv_layers.active
 for f in me.polygons:
  ls=list(f.loop_indices)
  if len(ls)!=3:continue
  a,b,c=[uv.data[i].uv for i in ls]
  if abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12:continue
  p,q,r=[me.vertices[me.loops[i].vertex_index].co for i in ls]
  n=(q-p).normalized();m=(q-p).cross(r-p).normalized().cross(n);start=a.copy()
  for li,v in zip(ls,[p,q,r]):uv.data[li].uv=start+Vector(((v-p).dot(n)*.7,(v-p).dot(m)*.7))
rec=[]
for k in (0,1):
 random.seed(1119+k);scene=bpy_init()
 old=material('couch',(.520,.438,.314))
 armM=material('chair',(.348,.384,.371))
 legs=material('legs',(.291,.252,.181))
 foam=mat('Darkened cotton foam at aged split',base=(.314,.272,.166),rough=.97)
 thread=mat('Dull dirty seam cotton',base=(.212,.181,.114),rough=.90)
 grim=mat('Deep wet wetness below worn seat frame',base=(.085,.098,.064),rough=.96)
 con=mat('Preview concrete moss only','Masonry')
 sofa=load_mesh('sofa_02'); arm=load_mesh('modern_arm_chair_01')
 for o in sofa:
  o.data.materials.clear();o.data.materials.append(old)
 for o in arm:
  for si in range(len(o.data.materials)):o.data.materials[si]=legs if si==0 else armM
 sseat=next(o for o in sofa if o.name.endswith('_Seat'));armseat=arm[0]
 # True gouges must lie on actual upper cushion surfaces and retain the critical seat silhouette.
 sx=.39 if k else -.34; sy=-.145 if k else -.098
 sdetails,sz,sd=cut(sseat,sx,sy,.167 if k else .133,.063 if k else .057,-.34 if k else .29,old,foam,thread)
 ax=-.13 if k else .09;ay=-.105 if k else -.105
 adetails,az,ad=cut(armseat,ax,ay,.120 if k else .075,.046 if k else .037,.6,armM,foam,thread)
 # Subtle stitching and damp fabric near arms shift the original production finish.
 surf=tt([sseat])
 for side in (-1,1):
  for i in range(12):
   x=side*(.12+i*.044);y=-.268
   a=surf.ray_cast(Vector((x,y,.66)),Vector((0,0,-1)),.43)[0]
   if a is not None:
    nx=x+side*.012
    sdetails.append(stroke('Gapped wear stitches physically set into main seat cover',(x,y,a.z-.001),(nx,y-.001,a.z-.0005),.0018,thread))
  for i in range(7):
   xx=side*(.718+random.uniform(-.04,.10));yy=-.282+random.uniform(-.018,.012);zz=.18+i*.028
   sdetails.append(dimbox('Dark accumulated lower upholstery seam transfer',(xx,yy,zz),(.031,.012,.011),grim,.003,2))
 sgroup=merge_role(sofa+sdetails,'SOFA_original_form_damaged_seat')
 agroup=merge_role(arm+adetails,'ARMCHAIR_original_form_damaged_seat')
 # Arrangement mirrors between variants and exports two separately usable physical roles.
 sep=1 if not k else -1
 poses=[Matrix.Translation((-sep*.48,.165,0))@Matrix.Rotation(math.radians(-5*sep),4,'Z'),
        Matrix.Translation((sep*1.17,-.101,0))@Matrix.Rotation(math.radians(-18*sep),4,'Z')]
 obs=sgroup+agroup
 for o,xf in zip(obs,poses):
  # Bake the initial world origin before applying the assembly's real authored offset.
  o.data.transform(xf@o.matrix_world);o.matrix_world=Matrix.Identity(4)
  uv_stable(o);clean(o)
 bpy.context.view_layer.update()
 cnt=triangle_count(obs); counts=[triangle_count([o]) for o in obs]
 assert all(5000<=n<=30000 for n in counts) and cnt<=30000,counts
 # The seat cover itself has actual depth drops at independently recorded local points.
 test=[]
 for o,transform,local in zip(obs,poses,[(sx,sy,sz),(ax,ay,az)]):
  x,y,z=local
  p=transform@Vector((x,y,z+.32));h=tt([o]).ray_cast(p,Vector((0,0,-1)),.80)[0]
  assert h is not None and .021<z-h.z<.076,(o.name,z,h)
  test.append(round(z-h.z,4))
 tag=('A_storage_lounge_ruined_pair' if k==0 else 'B_workshop_lounge_ruined_pair')
 result=dict(variant=tag,triangles=cnt,triangles_by_role=counts,physical_cut_depth_m=test,nominal_pretear_z_m=[sz,az],local_centers=[[sx,sy],[ax,ay]],poses=[list(m[i]) for m in poses for i in range(4)])
 rec.append(result); print('LOUNGE_QA',json.dumps(result),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Backdrop lounge floor only',(0,0,-.125),(6.45,4.85,.25),con,.014,3)
 dimbox('Backdrop lounge wall only',(0,1.36,1.14),(6.10,.29,2.28),con,.016,3)
 view=set_camera(scene)
 view('preview_'+('A_pair_front' if k==0 else 'B_pair_front')+'.png',(2.10 if k==0 else -2.10,-3.97,1.64),(0,-.03,.54),39)
 if k:
  aim=poses[0]@Vector((sx,sy,sz))
  view('preview_B_tear_detail.png',aim+Vector((.31,-.56,.53)),aim,51)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rec,f,indent=2)