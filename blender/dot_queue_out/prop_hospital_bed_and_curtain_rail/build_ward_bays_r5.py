from pathlib import Path
import json,math,random
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
prior=D.parent/'prop_door_frame_and_broken_door'/'author_door_variants_r5.py'
lib=prior.read_text(encoding='utf-8').split('\nvariants=[',1)[0].replace("out=D/'candidate_r5'","out=D/'stage_r5'").replace(" 'Paint':('mat_peeling_painted_brick','peeling_painted_brick',1.8,.0),\n","").replace(" 'Wood':('mat_rotted_wood_planks','rotted_wood_planks',1.5,.0),\n","")
exec(compile(lib,str(prior),'exec'),globals())
def collected(typ):
 mark=set(bpy.context.scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(D/f'donor_{typ}.glb'))
 added=[o for o in bpy.context.scene.objects if o not in mark]
 def matte_board_grade():
 import numpy as np
 m=mat('Old treated head and foot board muted laminate','Steel')
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.04
 img=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].links[0].from_node
 im=img.image
 p=np.empty(2048*2048*4,dtype=np.float32);im.pixels.foreach_get(p);p=p.reshape(2048,2048,4)
 old=p[:,:,:3].copy(); g=old.mean(axis=2)
 x=np.arange(2048,dtype=np.float32)[None,:]/2048;y=np.arange(2048,dtype=np.float32)[:,None]/2048
 moisture=np.clip(.16+.35*(1-y)**1.55+.14*np.sin(39*x+4*y)*np.cos(9*y),.03,.85)
 mix=np.clip(g*.40+.69-moisture*.185,0,1)
 p[:,:,:3]=np.clip(mix[:,:,None]*np.array([.318,.361,.303],dtype=np.float32)+old*.13*moisture[:,:,None],0,1)
 file=out/'board_worn_albedo.png'
 if not file.exists():
  im2=bpy.data.images.new('Muted worn support board',width=2048,height=2048,float_buffer=False,alpha=False);im2.colorspace_settings.name='sRGB';im2.pixels.foreach_set(np.ascontiguousarray(p).ravel());im2.update()
  im2.filepath_raw=str(file);im2.file_format='PNG';im2.save()
 img.image=bpy.data.images.load(str(file),check_existing=True);img.image.colorspace_settings.name='sRGB'
 for no in m.node_tree.nodes:
  if no.type=='NORMAL_MAP':no.inputs['Strength'].default_value=.25
 return m
def round_curtain(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0002)
 bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
 for v in bm.verts:
  x,y,z=v.co
  e=max(0,min(1,(2.10-z)*2.8,(z-.40)*4))
  v.co.x+=math.copysign(.014,x)*e*math.sin(y*34+z*2.9)
 for f in bm.faces:f.smooth=True
 bm.to_mesh(o.data);bm.free();o.data.update()

rec=[]
 for o in added:
  if o.type=='MESH':rec.append((o.name,[o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],o.data.materials[0].name))
 for o in added:bpy.data.objects.remove(o,do_unlink=True)
 return rec
def colorcloth(name,code,tone):
 import numpy as np
 m=bpy.data.materials.new(name);m.use_nodes=True
 nt=m.node_tree; bs=nt.nodes.get('Principled BSDF')
 for ch,inp in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  p=D/f'cloth_{ch}.png'; side=out/p.name
  if not side.exists():shutil.copyfile(p,side)
  im=bpy.data.images.load(str(side),check_existing=True)
  im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color'
  if tuple(im.size)==(2048,2050):
   pixels=np.empty(2048*2050*4,np.float32);im.pixels.foreach_get(pixels)
   cropped=np.ascontiguousarray(pixels.reshape(2050,2048,4)[1:-1,:,:]).ravel()
   adj=out/f'cloth_sq_{ch}.png'
   if not adj.exists():
    trimmed=bpy.data.images.new('Square cloth '+ch,width=2048,height=2048,alpha=False,float_buffer=False)
    trimmed.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color';trimmed.pixels.foreach_set(cropped);trimmed.update()
    trimmed.filepath_raw=str(adj);trimmed.file_format='PNG';trimmed.save()
   im=bpy.data.images.load(str(adj),check_existing=True)
  assert tuple(im.size)==(2048,2048)
  if ch=='albedo':
   rgb=np.empty(2048*2048*4,np.float32);im.pixels.foreach_get(rgb);rgb=rgb.reshape(2048,2048,4)
   g=rgb[:,:,:3].mean(axis=2)
   x=np.arange(2048,dtype=np.float32)[None,:]/2048;y=np.arange(2048,dtype=np.float32)[:,None]/2048
   stain=np.clip(.25+.23*np.sin(x*18.1+y*12.8)*np.cos(y*13.8)+.21*np.cos(x*36.8-y*15.3)+.13*np.sin(x*34.2+y*46.4),.08,.83)
   rgb[:,:,:3]=np.clip((g[:, :, None]*.52+.48)*np.array(tone,dtype=np.float32)*(1-stain[:,:,None]*.26),0,1)
   own=bpy.data.images.new('Linens '+code,width=2048,height=2048,alpha=False,float_buffer=False)
   own.colorspace_settings.name='sRGB'; own.pixels.foreach_set(np.ascontiguousarray(rgb).ravel()); own.update()
   own.filepath_raw=str(out/f'linen_{code}_albedo.png');own.file_format='PNG';own.save()
   im=bpy.data.images.load(own.filepath_raw,check_existing=False)
  im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color'
  tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
  if ch=='normal_gl':
   a=nt.nodes.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=.55;nt.links.new(tx.outputs[0],a.inputs['Color']);nt.links.new(a.outputs[0],bs.inputs[inp])
  else:nt.links.new(tx.outputs[0],bs.inputs[inp])
 bs.inputs['Sheen Weight'].default_value=.12
 return m
def shaft(name,a,b,r,m,n=12):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)*.5,r,(b-a).length,m,b-a,n,.0015)
def cloth_layer(name,kind,m):
 nx,ny=28,29
 vs=[];fs=[]
 for j in range(ny):
  v=j/(ny-1)
  for i in range(nx):
   u=i/(nx-1)
   x=((u-.50)*(.992 if kind==0 else .691))+(.04 if kind else 0)
   y=-.89+v*(1.26 if kind==0 else 1.14)+.046*math.sin(u*13.5+1)*(1-v)**7
   edge=(abs(x)/.50)**8
   z=.752+max(0,y-.17)*.168-.139*edge-.087*(1-v)**23
   z+=.024*math.exp(-((x+.225-.12*math.sin(4.1*y))*16)**2)*(.43+.57*math.exp(-((y+.31)*2.7)**2))
   z+=.020*math.exp(-((x-.145+.15*y)*23)**2-((y+.11)*2.5)**2)
   z+=.005*math.sin(34*x+8*y)*math.exp(-((y+.53)*5.8)**2)+.006*math.cos(14*x-9*y)
   z+=.008*math.exp(-((x-.23)*9)**2-((y+.28)*4)**2)
   vs.append(Vector((x,y,z)))
 for i in range(ny-1):
  for j in range(nx-1):
   a=i*nx+j;fs.append((a,a+1,a+nx+1,a+nx))
 o=part(name,vs,fs,m,width=0)
 uv=o.data.uv_layers.active
 for li,l in enumerate(o.data.loops):
  ix=l.vertex_index;uv.data[li].uv=(ix%nx/(nx-1)*2.0,ix//nx/(ny-1)*2.7)
 for f in o.data.polygons:f.use_smooth=True
 s=o.modifiers.new('Real thin cloth edge thickness','SOLIDIFY');s.thickness=.004;s.offset=0.0
 return o
def clean(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 bad=[f for f in bm.faces if f.calc_area()<1e-12]
 if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(o.data);bm.free();o.data.update()
def tree(obs):
 vs=[];fs=[]
 for o in obs:
  n=len(vs);m=o.data
  vs.extend(o.matrix_world@v.co for v in m.vertices)
  fs.extend(tuple(n+i for i in f.vertices) for f in m.polygons)
 return BVHTree.FromPolygons(vs,fs)
def matte_board_grade():
 import numpy as np
 m=mat('Old treated head and foot board muted laminate','Steel')
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.04
 img=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].links[0].from_node
 im=img.image
 p=np.empty(2048*2048*4,dtype=np.float32);im.pixels.foreach_get(p);p=p.reshape(2048,2048,4)
 old=p[:,:,:3].copy(); g=old.mean(axis=2)
 x=np.arange(2048,dtype=np.float32)[None,:]/2048;y=np.arange(2048,dtype=np.float32)[:,None]/2048
 moisture=np.clip(.16+.35*(1-y)**1.55+.14*np.sin(39*x+4*y)*np.cos(9*y),.03,.85)
 mix=np.clip(g*.40+.69-moisture*.185,0,1)
 p[:,:,:3]=np.clip(mix[:,:,None]*np.array([.318,.361,.303],dtype=np.float32)+old*.13*moisture[:,:,None],0,1)
 file=out/'board_worn_albedo.png'
 if not file.exists():
  im2=bpy.data.images.new('Muted worn support board',width=2048,height=2048,float_buffer=False,alpha=False);im2.colorspace_settings.name='sRGB';im2.pixels.foreach_set(np.ascontiguousarray(p).ravel());im2.update()
  im2.filepath_raw=str(file);im2.file_format='PNG';im2.save()
 img.image=bpy.data.images.load(str(file),check_existing=True);img.image.colorspace_settings.name='sRGB'
 for no in m.node_tree.nodes:
  if no.type=='NORMAL_MAP':no.inputs['Strength'].default_value=.25
 return m
def round_curtain(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0002)
 bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
 for v in bm.verts:
  x,y,z=v.co
  e=max(0,min(1,(2.10-z)*2.8,(z-.40)*4))
  v.co.x+=math.copysign(.014,x)*e*math.sin(y*34+z*2.9)
 for f in bm.faces:f.smooth=True
 bm.to_mesh(o.data);bm.free();o.data.update()

rec=[]
for k in (0,1):
 random.seed(411+k);scene=bpy_init()
 components=collected('bed');rail_src=collected('curtain')
 steel=mat('Oxidized steel and casting weather','Steel')
 dark=mat('Damp grey rubber castors',base=(.057,.063,.056),rough=.87)
 pale=mat('Faded oxide pale coated shell',base=(.306,.307,.235),rough=.74,metal=.13)
 olive=mat('Quiet muted steel sheet enamel',base=(.142,.178,.141),rough=.79,metal=.18)
 con=mat('Concrete preview ward','Masonry')
 cover=colorcloth('Muted earth-grey mattress ticking','mattress',(.44,.467,.398))
 sheet=colorcloth('Dark wash ward linen sheet','sheet',(.349,.394,.344))
 drape=colorcloth('Water stained institutional partition','curtain',(.367,.412,.325))
 board=matte_board_grade()
 mapping={'metal':steel,'dark':dark,'cream':cover,'fabric':cover,'accent':pale,'wood':board}
 bed=[];cl=[];rail=[]
 for name,v,f,mt in components:
  bed.append(part('Original profiling ward bed '+name,v,f,mapping[mt],width=0))
 # Retain the donor wheels and brakes, improve axle cues and nearby contact plates.
 for x in (-.320,.32):
  for y in (-.70,.70):
   for side in (-1,1):
    bed.append(cyl('Oxide cap pressed on actual caster axle',(x+side*.017,y,.05),.016,.013,steel,(1,0,0),14,.0018))
   bed.append(dimbox('Set stopped caster foot roundover',(x,y-.063,.13),(.059,.082,.019),dark,.008,3))
 for s in (-1,1):
  for y in (-.686,.681):
   bed.append(dimbox('Lower bedside tube set housing',(s*.356,y,.328),(.072,.083,.124),steel,.008,3))
   bed.append(cyl('Locally aged pin pressed into tube housing',(s*.395,y,.328),.016,.020,steel,(s,0,0),14,.002))
  for y in (-.631,-.049,.52):
   bed.append(dimbox('Slightly bowed safety guard bumper',(s*.473,y,.748),(.021,.075,.046),pale,.006,3))
 for y in (.94,-.94):
  bed.append(dimbox('Aged phenolic kick board insert',(0,y,.278),(.601,.030,.091),olive,.009,3))
 bed.append(cloth_layer('Physical irregular blanket with turned hem',k,sheet))
 # ±1.20m rails outside ~1m-wide bed. In each version, park curtains on the opposite side from camera and route.
 keep=-1 if k==0 else 1
 zlift=.411
 for name,v,f,mt in rail_src:
  ps=[Vector((q.x*1.037,q.y*1.115,q.z+zlift+(.039*math.sin(q.x*13+q.y*7)*max(0,1-q.z) if k and mt!='steel' else 0))) for q in v]
  if mt=='steel':
   rail.append(part('Original continuous ceiling rail',ps,f,steel,width=0));continue
  selected=[p for p in f if sum(v[i].x for i in p)/len(p)*keep>.23 and (k==0 or sum(v[i].y for i in p)/len(p)>-.71)]
  used=sorted(set(i for p in selected for i in p)); ix={j:i for i,j in enumerate(used)}
  if used:
   curtain=part('Original cloth rigid hem and gathered folds',[ps[i] for i in used],[tuple(ix[j] for j in p) for p in selected],drape,width=0)
   round_curtain(curtain)
   paint_uv(curtain,.94)
   for facet in curtain.data.polygons:facet.use_smooth=True
   cl.append(curtain)
 # Connect each ceiling stem to the actual rail mesh rather than assuming its nominal perimeter.
 track=tree(rail)
 for x,y in ((-1.131,-.94),(-1.131,.803),(1.131,-.94),(1.131,.803)):
  q,nn,idx,dist=track.find_nearest(Vector((x,y,2.252)))
  assert q is not None and dist<.21,(x,y,q,dist)
  rail.append(shaft('Continuous ceiling drop fixed to the rail',q-Vector((0,0,.008)),(q.x,q.y,2.623),.011,steel,14))
  rail.append(dimbox('Flush-ceiling drop mounting pad',(q.x,q.y,2.631),(.085,.059,.025),pale,.005,2))
  rail.append(dimbox('Folded anchor strap on channel',(q.x,q.y,q.z+.015),(.035,.053,.032),steel,.005,3))
 candidates=[v.co.copy() for o in cl for v in o.data.vertices if v.co.z>2.084]
 used=set()
 for y in (-.84,-.57,-.31,.03,.39,.74):
  if k and y<-.63:continue
  q=min(candidates,key=lambda p:abs(p.y-y)+.22*abs(p.x-keep*1.14)+.33*abs(p.z-2.35))
  key=tuple(round(z,4) for z in q)
  if key in used or abs(q.y-y)>.27:continue
  used.add(key)
  a,nn,idx,dist=track.find_nearest(q)
  if dist>.17:continue
  rail.append(shaft('Physical cloth hanger from hem to rail',q,a,.0071,steel,10))
  rail.append(cyl('Worn snap eye seating into curtain hem',q,.014,.021,steel,(0,1,0),12,.0014))
 print('WARD_DRAPE_MOUNTS',k,len(used),flush=True)
 groups=[merge_role(bed,'BED_castors_frame_mattress_and_sheet'),merge_role(rail,'RAIL_ceiling_brackets_and_track'),merge_role(cl,'CURTAIN_parked_hem_and_cloth')]
 obs=sum(groups,[])
 for o in obs:uv_stable(o);clean(o)
 bpy.context.view_layer.update()
 base=tree(groups[0]); alltree=tree(obs)
 wheel_hits=[base.ray_cast(Vector((x,y,-.014)),Vector((0,0,1)),.11)[0] for x in (-.320,.320) for y in (-.70,.70)]
 assert all(q is not None and q.z<.020 for q in wheel_hits),wheel_hits
 free=-keep*.773
 blocked=0
 for x in (free-.081,free,free+.081):
  for zz in (.15,.62,1.1,1.54):
   blocked+=alltree.ray_cast(Vector((x,-1.41,zz)),Vector((0,1,0)),2.60)[0] is not None
 assert not blocked,blocked
 nums=triangle_count(obs);assert 5000<=nums<=30000,nums
 tag=['A_worn_ward_bay','B_damp_parked_privacy_bay'][k]
 info=dict(variant=tag,triangles=nums,free_bedside_x_m=free,bedside_rays_clear=12,castor_contact_points=4,bounds_m=[[round(f((o.matrix_world@v.co)[j] for o in obs for v in o.data.vertices),4) for j in range(3)] for f in (min,max)])
 rec.append(info); print('WARD_QA',json.dumps(info),flush=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(tag+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,path_mode='RELATIVE',embed_textures=False,bake_anim=False)
 dimbox('Backdrop ward floor not included',(0,.31,-.13),(5.61,5.07,.26),con,.016,3)
 dimbox('Backdrop ward wall not included',(0,1.50,1.39),(5.76,.26,2.78),con,.014,3)
 dimbox('Short header suggesting ceiling contact not included',(0,.32,2.70),(2.55,2.56,.111),con,.018,3)
 view=set_camera(scene)
 view('preview_'+('A_ward_wide' if k==0 else 'B_privacy_wide')+'.png',(2.10 if k==0 else -2.04,-3.32,1.83),(0,.054,1.19),32)
 if k:view('preview_B_bed_blanket_detail.png',(-1.28,-1.57,1.23),(0,-.14,.55),42)
with (out/'manifest.json').open('w',encoding='utf-8') as f:json.dump(rec,f,indent=2)