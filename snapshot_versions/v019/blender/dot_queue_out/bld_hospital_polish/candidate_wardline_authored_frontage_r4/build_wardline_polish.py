"""Wardline Hospital R3 polish: exact canonical host plus authored licensed overlays; source-only."""
import bpy,math,random
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;Q=P.parents[1];RAW=Q.parent/'interiors'/'raw'
# Fixed seed elects no optional basement for the 48x48m centered plot.
seed=60;rng=random.Random(seed)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
spec={'Concrete':('mat_mossy_concrete_wall','mossy_concrete',3,.0),'Worn':('mat_painted_metal_panel_worn','worn_painted',1,.34),'Steel':('mat_corroded_steel_plate','corroded_steel_plate',2,.46),'Panel':('mat_futuristic_composite_wall_panels','futuristic_composite',2.4,.20),'Ribbed':('mat_ribbed_precast_cement_cladding','ribbed_precast',2,0),'Deck':('mat_perforated_and_plate_metal_panels','corrugated',3,.30),'Plaster':('mat_water_stained_plaster','water_stained_plaster',2,0),'Road':('mat_wet_cracked_asphalt','RAW',3,0)}
M={};roles={};doors=[];lights=[];slots=[]
def plain(key,c,r=.8,metal=0,em=0):
 m=bpy.data.materials.new(key);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
 if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
 M[key]=m;return m
for k,(folder,prefix,repeat,metal) in spec.items():
 m=plain(k,(.13,.16,.12),.77,metal);nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 for ch,socket in (('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness')):
  f=Q/folder/(('input_'+{'albedo':'diff','normal_gl':'nor_gl','roughness':'rough'}[ch]+'.png') if prefix=='RAW' else prefix+'_'+ch+'.png')
  assert f.is_file(),f
  a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(f),check_existing=True);a.extension='REPEAT'
  if ch!='albedo':a.image.colorspace_settings.name='Non-Color'
  if ch=='normal_gl':
   n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.65;nt.links.new(a.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],b.inputs['Normal'])
  else:nt.links.new(a.outputs['Color'],b.inputs[socket])
for args in [('Dark',(.026,.031,.028),.74,0,0),('Oxide',(.24,.142,.080),.83,.18,0),('Chalk',(.46,.405,.275),.90,0,0),('Leaf',(.061,.102,.044),.89,0,0),('Water',(.046,.055,.049),.11,0,0),('Pale',(.75,.67,.43),.46,0,1.7),('Rubber',(.033,.033,.028),.95,0,0)]:
 plain(*args)
M['Pale'].name='glow_a'
def mesh(role,n,verts,faces,k,rep=None):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);ob.data.materials.append(M[k]);roles.setdefault(role,[]).append(ob)
 uv=me.uv_layers.new(name='Metric');scale=rep or (spec[k][2] if k in spec else 1.0)
 for f in me.polygons:
  j=max(range(3),key=lambda i:abs(f.normal[i]));axes=[i for i in range(3) if i!=j]
  for l in f.loop_indices:
   p=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(p[axes[0]]/scale,p[axes[1]]/scale)
 return ob
def B(role,n,p,d,k='Concrete',be=.008,tilt=(0,0,0)):
 x,y,z=(v*.5 for v in d);rot=Matrix.Rotation(tilt[2],3,'Z')@Matrix.Rotation(tilt[1],3,'Y')@Matrix.Rotation(tilt[0],3,'X')
 vs=[Vector(p)+rot@Vector((i*x,j*y,l*z)) for i,j,l in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 ob=mesh(role,n,vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],k)
 if be:
  q=ob.modifiers.new('Worn manufacturing edge','BEVEL');q.width=min(be,min(d)*.19);q.segments=1
 return ob
def rod(role,n,p,q,r,k='Steel',nseg=16):
 p=Vector(p);q=Vector(q);assert (q-p).length>1e-5,(n,p,q);ax=(q-p).normalized();u=ax.cross(Vector((0,0,1)))
 if u.length<.001:u=ax.cross(Vector((1,0,0)))
 u.normalize();v=ax.cross(u).normalized();verts=[]
 for o in (p,q):
  for j in range(nseg):
   a=j*math.tau/nseg;verts.append(o+r*(math.cos(a)*u+math.sin(a)*v))
 fs=[tuple(reversed(range(nseg))),tuple(range(nseg,nseg*2))]
 fs.extend((i,(i+1)%nseg,(i+1)%nseg+nseg,i+nseg) for i in range(nseg))
 ob=mesh(role,n,verts,fs,k);layer=ob.data.uv_layers.active.data;tile=spec[k][2] if k in spec else 1
 for f in ob.data.polygons:
  if len(f.vertices)==4:
   for index,l in enumerate(f.loop_indices):
    i=f.index-2;layer[l].uv=((i+(index in (1,2)))*math.tau*r/nseg/tile,(index>=2)*(q-p).length/tile)
   f.use_smooth=True
 return ob
def floor(role,n,a,b,c,d,z,t=.18,k='Concrete'):return B(role,n,((a+b)/2,(c+d)/2,z-t/2),(b-a,d-c,t),k,.004)
def WX(role,n,y,a,b,z0,z1,k='Concrete',th=.25):return B(role,n,((a+b)/2,y,(z0+z1)/2),(b-a,th,z1-z0),k)
def WY(role,n,x,a,b,z0,z1,k='Concrete',th=.25):return B(role,n,(x,(a+b)/2,(z0+z1)/2),(th,b-a,z1-z0),k)
def portal_x(role,n,y,a,b,z,ht,ports,k='Concrete',th=.25):
 i=a
 for name,l,r,h in ports:
  if i<l:WX(role,n,y,i,l,z,z+ht,k,th)
  WX(role,n+' retained head',y,l,r,z+h,z+ht,k,th)
  doors.append({'name':name,'xyz':[(l+r)/2,y,z],'width':r-l,'height':h})
  for x in (l-.043,r+.043):
   B(role,'Fastened door jamb',(x,y,z+h*.5),(.07,th+.14,h),'Steel',.004)
  i=r
 if i<b:WX(role,n,y,i,b,z,z+ht,k,th)
def portal_y(role,n,x,a,b,z,ht,ports,k='Concrete',th=.25):
 i=a
 for name,l,r,h in ports:
  if i<l:WY(role,n,x,i,l,z,z+ht,k,th)
  WY(role,n+' retained head',x,l,r,z+h,z+ht,k,th);doors.append({'name':name,'xyz':[x,(l+r)/2,z],'width':r-l,'height':h})
  i=r
 if i<b:WY(role,n,x,i,b,z,z+ht,k,th)
def cable(role,n,pts,r=.02,k='Dark'):
 for a,b in zip(pts,pts[1:]):rod(role,n,a,b,r,k,10)
cache={};equipment=[]
def donor(id,role,p,d,turn=0):
 group=role+'_eq%03d'%len(equipment);equipment.append({'id':id,'role':role,'group':group,'center':list(p),'dimensions':list(d),'base_z':p[2]-d[2]/2})
 if id not in cache:
  path=RAW/id/(id+'_1k.gltf');assert path.is_file(),path
  old=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(path))
  imported=[o for o in s.objects if o not in old];obs=[o for o in imported if o.type=='MESH'];assert obs
  parts=[]
  for ob in obs:
   me=ob.data.copy();me.transform(ob.matrix_world.copy());parts.append(me)
  cache[id]=parts
  for ob in imported:bpy.data.objects.remove(ob,do_unlink=True)
 parts=cache[id];rot=Matrix.Rotation(turn,3,'Z')
 vv=[rot@v.co for me in parts for v in me.vertices];lo=[min(v[j] for v in vv) for j in range(3)];hi=[max(v[j] for v in vv) for j in range(3)]
 for me in parts:
  out=me.copy()
  for v in out.vertices:
   q=rot@v.co;v.co=Vector([p[j]+(q[j]-(hi[j]+lo[j])*.5)*d[j]/max(hi[j]-lo[j],1e-6) for j in range(3)])
  ob=bpy.data.objects.new(group+'_'+id,out);s.collection.objects.link(ob);roles.setdefault(group,[]).append(ob);out.calc_loop_triangles()
  n=len(out.loop_triangles)
  limit={'long_life_food':950,'russian_food_cans_01':650,'plastic_bottle_gallon':700,'plastic_crate_01':1000,'plastic_crate_02':1200,'cardboard_box_01':700,'wooden_crate_01':1600,'wicker_basket_01':1100,'fern_02':2100,'trashbag':1200,'wheelchair_01':4200,'medical_box':1500,'industrial_storage_cart':3000,'drawer_cabinet':2800,'old_bed_frame':3500,'modular_airduct_rectangular_01':4200,'modular_industrial_pipes_01':3500,'covered_car':5000,'nettle_plant':1200,'root_cluster_01':2100,'metal_trash_can':2200,'barrel_03':1500,'utility_box_02':2600}.get(id,5000)
  if n>limit:
   mo=ob.modifiers.new('Limit repeated stock geometry before independent QA','DECIMATE');mo.ratio=limit/n
 return group
def lamp(n,p,d=(.96,.21,.045)):
 x,y,z=p
 B('i_lamps','Fastened '+n+' steel cage housing',(x,y,z+.065),(d[0]+.12,d[1]+.11,.13),'Steel')
 B('i_lamps','Lantern_'+n,p,d,'Pale',.005)
 for t in (-.34,.34):
  rod('i_lamps','Casing hanger to real top slab',(x+t,y,z+.11),(x+t,y,z+.27),.025,'Steel')
 lights.append({'mesh':'Lantern_'+n,'xyz':p,'material':'glow_a','rgb_linear':[.75,.67,.43]})

# Exact original host; no original object spatially modified or removed.
BASE=Q/'bld_hospital';LIC=Q.parent/'licensed_facade_donors/polyhaven_2k'
import json
old_manifest=json.loads((BASE/'manifest.json').read_bytes());assert old_manifest['plot_m']==[72,48] and old_manifest['floor_count']==3
for part in ('shell','interior'):
 before=set(s.objects);bpy.ops.import_scene.fbx(filepath=str(BASE/('wardline_hospital_'+part+'.fbx')),use_manual_orientation=False,global_scale=1)
 for ob in s.objects:
  if ob not in before and ob.type=='MESH':roles.setdefault('base_'+part,[]).append(ob);ob['base_exact_host']=True
assert len(roles['base_shell'])>=8 and len(roles['base_interior'])>=12
for im in bpy.data.images:
 f=BASE/Path(im.filepath.replace(chr(92),'/')).name
 if f.is_file():im.filepath=str(f)
# Actual official neutral 2K concrete maps directly from provider cache.
def neutral(key,asset,scale):
 m=plain(key,(.22,.22,.20),.78,0);spec[key]=('official',asset,scale,0);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 for ch,sock in (('diff','Base Color'),('rough','Roughness'),('nor_gl','Normal')):
  f=LIC/asset/'textures'/(asset+'_'+ch+'_2k.jpg');assert f.is_file();node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(f),check_existing=True);node.extension='REPEAT'
  if ch!='diff':node.image.colorspace_settings.name='Non-Color'
  if ch=='nor_gl':n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.62;nt.links.new(node.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
  else:nt.links.new(node.outputs['Color'],bs.inputs[sock])
neutral('Cement005','concrete_wall_005',2.6);neutral('Cement007','concrete_wall_007',2.0)
def variant(name,base,tint,rough):
 m=M[base].copy();m.name=name;M[name]=m;spec[name]=spec[base];t=m.node_tree;b=t.nodes.get('Principled BSDF');src=b.inputs['Base Color'].links[0].from_socket;n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1;n.inputs[2].default_value=(*tint,1);t.links.new(src,n.inputs[1]);t.links.new(n.outputs[0],b.inputs['Base Color']);src=b.inputs['Roughness'].links[0].from_socket;n=t.nodes.new('ShaderNodeMath');n.operation='MULTIPLY';n.inputs[1].default_value=rough;t.links.new(src,n.inputs[0]);t.links.new(n.outputs[0],b.inputs['Roughness'])
variant('SootCement','Cement007',(.58,.57,.51),.90);variant('DryPaleCement','Cement005',(.85,.81,.72),.96);variant('DampCement','Cement007',(.47,.55,.46),.67);variant('WetAsphalt','Road',(.24,.27,.245),.48);variant('MutedPanelBrown','Worn',(.68,.48,.36),.90);variant('FadedOlivePanel','Panel',(.67,.78,.62),.82)
plain('DeadHospitalGlass',(.036,.046,.047),.41,.04);plain('MedicalMark',(.53,.51,.37),.82);plain('FadedRedBrown',(.20,.085,.054),.9,.10);plain('Curtain',(.24,.245,.18),.94);plain('Mattress',(.21,.205,.16),.93)
for r in ('base_shell','base_interior'):
 for ob in roles[r]:
  for i,m in enumerate(list(ob.data.materials)):
   if not m:continue
   k=m.name.split('.')[0]
   if k=='Road':ob.data.materials[i]=M['WetAsphalt']
   elif k=='Concrete':ob.data.materials[i]=M['Cement005' if r=='base_shell' else 'Cement007']
   elif k=='Plaster' and r=='base_interior':ob.data.materials[i]=M['DryPaleCement']
for ob in roles['base_shell']:
 if not ob.name.startswith(('shell_wall','shell_front')):continue
 candidates=[]
 for k in ('Cement005','Cement007','SootCement','DryPaleCement'):
  ob.data.materials.append(M[k]);candidates.append(len(ob.data.materials)-1)
 for f in ob.data.polygons:
  m=ob.data.materials[f.material_index];pos=ob.matrix_world@f.center
  if m in (M['Cement005'],M['Cement007']) and pos.y<-7.5 and abs(pos.x)>9:
   j=(0 if pos.x<-23 else 1 if pos.x<-11 else 2 if pos.x>20 else 3);f.material_index=candidates[j]
# Authored original geometry imported once and selected by exact provider glTF node ID, not a screenshot texture.
cache_official={};off_placements=[]
def cache_off(asset):
 if asset in cache_official:return
 path=LIC/asset/(asset+'_2k.gltf');assert path.is_file();before=set(s.objects);bpy.ops.import_scene.gltf(filepath=str(path));objects=[ob for ob in s.objects if ob not in before];d={}
 for ob in objects:
  if ob.type=='MESH':
   me=ob.data.copy();me.transform(ob.matrix_world.copy());d[ob.name]=me
 cache_official[asset]=d
 for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
def authored(asset,node,role,ctr,dims,rot=0,neutral_wall=False):
 cache_off(asset);dd=cache_official[asset];keys=[k for k in dd if k==node or k.startswith(node+'.')];assert len(keys)==1,(asset,node,keys);me=dd[keys[0]].copy();rotm=Matrix.Rotation(rot,3,'Z');vs=[rotm@v.co for v in me.vertices];lo=[min(x[j] for x in vs) for j in range(3)];hi=[max(x[j] for x in vs) for j in range(3)]
 for v in me.vertices:
  x=rotm@v.co;v.co=Vector([ctr[j]+(x[j]-(lo[j]+hi[j])*.5)*dims[j]/max(hi[j]-lo[j],1e-8) for j in range(3)])
 for i,m in enumerate(list(me.materials)):
  if m and 'glass' in m.name.lower():me.materials[i]=M['DeadHospitalGlass']
  elif neutral_wall and m and ('plaster' in m.name or 'trim' in m.name):me.materials[i]=M['Cement005']
 ob=bpy.data.objects.new('CC0_'+node,me);s.collection.objects.link(ob);roles.setdefault(role,[]).append(ob);off_placements.append({'asset':asset,'node':node,'mesh':ob.name,'center':ctr,'dimensions':dims,'actual_source_bounds':[lo,hi]});return ob
fac='modular_urban_apartments_facade';sh='rollershutter_window_01'
zones={0:[(-33,-10,-15),(10,31,-10.8)],1:[(-33,-10,-13.4),(-10,10,-14.1),(10,31,-10.8)],2:[(-31,-10,-10.5),(-10,10,-12.1),(10,23,-8.1)]};broken=[(1,2,-33),(2,0,10),(1,1,-10),(2,4,-31)]
for lev,zz in zones.items():
 z=lev*3.84
 for wing,(a,b,y) in enumerate(zz):
  count=max(3,round((b-a)/3.72));pitch=(b-a)/count
  for j in range(count):
   if (lev,j,round(a)) in broken:continue
   cx=a+(j+.51)*pitch;w=pitch-.65;k=(j+wing*2+lev*3)%5
   if k==0:authored(sh,'rollershutter_window_01','s_authored_window',(cx,y-.21,z+1.89),(w,.40,1.69))
   elif k in (1,3):authored(fac,'window_centered_double_01' if k==1 else 'window_centered_large_02','s_authored_window',(cx,y-.15,z+1.91),(w,.37,1.72))
   elif k==4 and (j+wing)%2==0:authored(fac,'window_centered_small_02','s_authored_window',(cx,y-.12,z+1.91),(w*.67,.37,1.71))
   if j in (1,count-2) and lev>0:authored(fac,'wall_pier_standard_01','s_authored_pier',(a+j*pitch+.31,y-.38,z+1.92),(.44,.21,3.39),neutral_wall=True)
   if k==2:
    B('s_repair','Bolted aged panel over dead ward glazing',(cx,y-.24,z+1.86),(w,.14,1.65),'FadedOlivePanel')
    for q in range(7):B('s_repair','Old ventilation intake individual steel louver',(cx,y-.35,z+1.28+q*.18),(w*.78,.09,.064),'Steel')
    for xx in (cx-w*.40,cx+w*.40):
     for dz in (-.70,.70):rod('s_repair','Panel mounting stud through frame',(xx,y-.39,z+1.86+dz),(xx,y+.030,z+1.86+dz),.035,'Steel',12)
for x,y in ((-6.65,-15.32),(6.5,-15.31)):
 authored(sh,'rollershutter_window_01','s_authored_window',(x,y,1.68),(2.18,.37,1.67));B('s_repair','Neutral cast returned service sill',(x,y+.025,.77),(2.32,.43,.15),'Cement007')
# Actual roof-mounted mechanically functional skyline focal mass, not invented additional floors.
for x,y,w,d,h in ((-5.8,-7.10,4.35,4.64,5.35),(6.25,-3.8,3.12,4.1,4.10)):
 floor('s_plant','Actual broad medical plant distribution plinth',x-w*.58,x+w*.58,y-d*.58,y+d*.58,11.78,.26,'Cement005')
 for dx in (-w*.43,w*.43):
  for dy in (-d*.42,d*.42):B('s_plant','Vent tower load-bearing steel stanchion',(x+dx,y+dy,11.78+h*.5),(.28,.31,h),'Steel')
 B('s_plant','Vent tower rear retained substrate',(x,y+d*.43,11.78+h*.50),(w,.27,h),'SootCement')
 for dx in (-w*.43,w*.43):B('s_plant','Plant tower actual layered side weather panel',(x+dx,y,11.78+h*.47),(.23,d*.84,h*.94),'FadedOlivePanel')
 for j in range(12):B('s_plant','Actual large neutral faded metal hospital exhaust louver',(x,y-d*.44,12.08+j*(h-.48)/12),(w*.82,.18,.13),'MutedPanelBrown')
 for dz in (.28,h*.48,h-.28):B('s_plant','Vent tower facade steel bearing rail',(x,y-d*.43,11.78+dz),(w,.27,.22),'Steel')
 floor('s_plant','Physical asym utility tower cap',x-w*.57,x+w*.57,y-d*.56,y+d*.56,11.78+h+.11,.22,'Panel')
 for xx in (x-w*.44,x+w*.44):rod('s_plant','Diagonal service spine braces',(xx,y-d*.42,12.0),(xx,y+d*.42,11.78+h-.22),.081,'Steel')
 for j in range(2):
  xx=x+(j-.5)*w*.42;rod('s_plant','Roof vent exhaust separate pipe',(xx,y,11.78+h+.10),(xx,y,11.78+h+1.15),.33,'Worn',24);rod('s_plant','Rusted capped vent collar',(xx,y,11.78+h+1.12),(xx,y,11.78+h+1.22),.39,'Steel',24)
for x,y,z in ((-13.6,10.0,11.52),(14.7,10.5,11.52),(26.3,-5.1,7.68),(-27.6,11.3,11.52)):
 floor('s_plant','Attached utility platform seated on canonical roof',x-.85,x+.85,y-.86,y+.86,z+.16,.18,'Cement007');donor('modular_airduct_rectangular_01','s_plant_donor',(x,y,z+.16+.66),(1.32,1.43,1.32),.26)
 for j in range(2):
  xx=x+(-.55 if j==0 else .55);rod('s_plant','Roof duct support strap seats on curb',(xx,y,z+.16),(xx,y,z+1.5),.056,'Steel')
 donor('nettle_plant','s_plant_growth',(x+.71,y+.70,z+.18),(.42,.49,.36),.25)
for x,y,ztop in ((-11.42,-15.31,10.02),(11.42,-11.17,8.48),(-30.55,-15.23,8.56)):
 B('s_duct','Cast foot below exterior duct riser',(x,y-.38,.19),(1.22,1.03,.38),'Cement005')
 for z in (.76,2.74,5.33,7.88):
  if z>ztop-.28:continue
  B('s_duct','Duct upright segmented galvanized rectangular section',(x,y-.47,z),(1.22,.76,1.66),'Worn');B('s_duct','Actual thick duct joint flange',(x,y-.47,z+.68),(1.36,.95,.13),'Steel')
  for dx in (-.5,.5):rod('s_duct','Mounted diagonal duct bracket to original wall',(x+dx,y-.79,z-.55),(x+dx,y+.33,z-.80),.071,'Steel')
 rod('s_duct','Continuous support riser tied to wall',(x-.67,y-.22,.38),(x-.67,y-.22,ztop),.079,'Steel')

# Original canopy and its four bearing piers stay unchanged. Clear x±1.75 entrance is NEVER infilled.
B('s_signs','Sign_Hospital_Triage_Dead_Directory',(0,-18.64,3.88),(9.6,.24,.96),'FadedOlivePanel')
for x in (-4.62,3.31):rod('s_signs','Actual sign frame brace to original canopy lip',(x,-18.67,4.28),(x,-17.39,3.42),.076,'Steel')
for x in (-3.12,3.12):
 B('s_signs','Medical wayfinding cross vertical inset',(x,-18.79,3.88),(.17,.055,.60),'MedicalMark');B('s_signs','Medical wayfinding cross horizontal inset',(x,-18.79,3.88),(.59,.055,.17),'MedicalMark')
for j in range(7):
 x=-2.25+j*.74;z=4.09-.04*(j%2);rod('s_signs','Original chipped ward directory glyph',(x,-18.79,z),(x+.30,-18.79,z-.19),.040,'MedicalMark',10);rod('s_signs','Original branching direction glyph',(x+.11,-18.79,z-.36),(x+.26,-18.79,z+.04),.031,'MedicalMark',10)
for x,y,z in ((-9.20,-15.80,5.22),(8.05,-15.80,6.54),(23.85,-11.43,5.59)):
 B('s_signs','Grounded medical blade mast footing',(x,y,.15),(.34,.36,.30),'Cement007');rod('s_signs','Actual projecting medical signage supporting mast',(x,y,.22),(x,y,z+1.05),.079,'Steel');B('s_signs','Blade_Ward_Faded_%s'%x,(x,y-.78,z),(.18,1.42,1.84),'FadedRedBrown')
 for zz in (z-.72,z+.72):rod('s_signs','Blade structural bracket seated into mast',(x,y,zz),(x,y-1.46,zz),.056,'Steel')
 for sg in (-1,1):
  for j in range(3):
   zz=z+.54-j*.52;rod('s_signs','Weathered raised invented ward glyph',(x+.10*sg,y-1.18,zz),(x+.10*sg,y-.38,zz-.12),.031,'MedicalMark',8);rod('s_signs','Weathered ward symbol branch',(x+.10*sg,y-.80,zz+.14),(x+.10*sg,y-.69,zz-.19),.023,'MedicalMark',8)
for x,y,z in ((-15.3,-17.9,8.20),(13.6,-16.2,7.20),(-7.72,-17.73,6.75),(6.94,-17.73,6.75)):
 B('s_util','Cement utility stanchion foot',(x,y,.17),(.46,.47,.34),'Cement007');rod('s_util','Actual grounded hospital cable utility support',(x,y,.24),(x,y,z),.11,'Steel')
for (ax,ay,bx,by,z0,z1) in ((-15.3,-17.9,-7.72,-17.73,7.94,6.58),(-7.72,-17.73,6.94,-17.73,6.44,6.44),(6.94,-17.73,13.6,-16.2,6.56,7.04)):
 for j in range(3):
  pts=[(ax+(bx-ax)*k/25,ay+(by-ay)*k/25-.09*j,z0+(z1-z0)*k/25-.095*j-.67*math.sin(math.pi*k/25)) for k in range(26)]
  for x,y,z in (pts[0],pts[-1]):rod('s_util','Actual cable bundle fixed to stanchion eye',(x,y,z),(x,y+.09*j+.06,z),.035,'Steel')
  cable('s_util','Attached drooping hospital overhead utility loom',pts,.028,'Dark')
# Actual shallow physical basin in NEW apron edge extension beyond original y=-21.9; old collision and approach unchanged.
px0,px1,py0,py1=2.45,5.25,-23.55,-22.12
for a,b,c,d in ((-34.0,px0,-23.78,-21.90),(px1,32.0,-23.78,-21.90),(px0,px1,-23.78,py0),(px0,px1,py1,-21.9)):
 floor('s_apron','Contiguous extension of real dark road grade',a,b,c,d,0,.24,'WetAsphalt')
floor('s_apron','True depressed drain basin bottom',px0,px1,py0,py1,-.18,.10,'DampCement')
for x in (px0,px1):B('s_apron','Actual runoff bed side',(x,(py0+py1)*.5,-.09),(.08,py1-py0,.18),'DampCement')
for y in (py0,py1):B('s_apron','Actual runoff bed end',((px0+px1)*.5,y,-.09),(px1-px0,.08,.18),'DampCement')
ob=mesh('s_water','Water_Real_Depressed_Apron_Rain',[(px0+.04,py0+.04,-.06),(px1-.04,py0+.04,-.06),(px1-.04,py1-.04,-.06),(px0+.04,py1-.04,-.06)],[(0,1,2,3)],'Water');ob['noncollision_visual']=True
bs=M['Water'].node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.036,.055,.046,1);bs.inputs['Roughness'].default_value=.025;bs.inputs['IOR'].default_value=1.333;bs.inputs['Transmission Weight'].default_value=.12
# Grounded covered vehicle and medical waiting equipment, not generic clean parking lot.
donor('covered_car','s_apron_donor',(-19.4,-19.75,.68),(4.18,2.08,1.36),math.pi*.5)
for x,y in ((-5.98,-19.05),(5.22,-18.98),(13.68,-14.38),(-27.9,-17.9)):
 donor('wheelchair_01','s_apron_donor',(x,y,.46),(.60,.80,.92),.30);donor('medical_box','s_apron_donor',(x+(.8 if x<0 else -.8),y+.30,.17),(.50,.38,.34),-.19);donor('wooden_crate_01','s_apron_donor',(x+(.8 if x<0 else -.8),y-.42,.21),(.51,.47,.42),.17);donor('trashbag','s_apron_donor',(x+(.95 if x<0 else -.95),y-.80,.17),(.40,.37,.34),.20)
for x,y in ((-30.5,-16.15),(-23.2,-16.02),(-13.6,-16.25),(10.2,-11.60),(15.9,-11.72),(28.0,-11.75),(-6.1,-20.80),(6.6,-22.32)):
 donor('root_cluster_01','s_growth',(x,y,.13),(.74,.48,.26));donor('fern_02','s_growth',(x+.20,y,.25),(.56,.53,.50),.22);donor('nettle_plant','s_growth',(x-.24,y+.08,.20),(.46,.47,.40),.25)
for x,y,h in ((-30.3,-15.18,6.82),(-12.0,-15.12,3.40),(10.42,-11.05,6.46),(28.42,-11.06,6.18)):
 for i in range(21):
  z=.13+i*(h-.13)/21;zz=.13+(i+1)*(h-.13)/21;a=(x+.19*math.sin(i*.55),y,z);b=(x+.19*math.sin((i+1)*.55),y,zz);rod('s_growth','Plausibly winding rooted stem over damp concrete',a,b,.017,'Leaf',10)
  if i%4==0:rod('s_growth','Root grip terminating into real old concrete substrate',a,(a[0],y+.23,z),.016,'Leaf',10)
  if i%2==0:
   for sg in (-1,1):
    v=Vector(a);tip=v+Vector((sg*.22,-.105,.115));mid=(v+tip)*.5;mesh('s_growth','Tapered attached irregular ivy leaf',[v,mid+Vector((-.040,-.014,.045)),tip,mid-Vector((-.025,.016,.039))],[(0,1,2),(0,2,3)],'Leaf')
# Clinical story: reception two separate real stations at x+4.9 and x−6.25, clear original front center x0 and diagonal route.
for x,y,sg in ((4.90,-10.25,1),(-6.25,-10.53,-1)):
 B('i_triage','Actual reception counter lower cabinet',(x,y,.53),(2.12,.76,1.06),'MutedPanelBrown');B('i_triage','Corroded solid counter worktop',(x,y,1.10),(2.28,.89,.09),'Steel')
 for j in range(3):
  xx=x+(j-1)*.66;B('i_triage','Shallow drawer facade panel',(xx,y-.39,.64),(.61,.08,.27),'Panel');rod('i_triage','Drawer handle',(xx-.16,y-.45,.66),(xx+.16,y-.45,.66),.022,'Steel')
 donor('medical_box','i_triage_stock',(x-.51,y,1.10+.045+.13),(.49,.35,.26),.16);donor('plastic_bottle_gallon','i_triage_stock',(x+.51,y,1.10+.045+.14),(.18,.19,.28),-.12);donor('drawer_cabinet','i_triage_stock',(x+sg*1.48,y+.61,.58),(.75,.56,1.16),.10);donor('wheelchair_01','i_triage_stock',(x+sg*1.14,y-1.38,.48),(.64,.83,.96),-.12);donor('industrial_storage_cart','i_triage_stock',(x+sg*.23,y+1.32,.50),(.70,1.00,1.0),.16)
 B('i_triage','Local retained triage wayfinding backboard',(x,y+.54,1.71),(2.05,.14,1.12),'SootCement')
 for xx in (x-.85,x+.85):rod('i_triage','Backboard supports seated into actual counter',(xx,y+.54,1.10),(xx,y+.54,2.26),.045,'Steel')
 B('i_triage','Dull medical symbol vertical',(x,y+.45,1.73),(.14,.05,.64),'MedicalMark');B('i_triage','Dull medical symbol lateral',(x,y+.45,1.73),(.62,.05,.14),'MedicalMark')
 for j in range(3):
  xx=x-.64+j*.55;rod('i_triage','Faded nonword triage queue marker',(xx,y+.45,2.05),(xx+.20,y+.45,1.94),.026,'MedicalMark',8)
# Ward: real bedside stock and seating outside retained x−19 corridor, preserve old upper bed and ceiling opening.
for z in (0,3.84,7.68):
 for x,y in ((-30.48,8.60),(-22.26,10.70)):
  donor('drawer_cabinet','i_ward_stock',(x,y,z+.55),(.74,.61,1.10),.17);donor('medical_box','i_ward_stock',(x,y,z+1.10+.15),(.50,.43,.30),.16);donor('plastic_crate_02','i_ward_stock',(x+.73,y+.34,z+.14),(.44,.42,.28),.12)
 donor('wheelchair_01','i_ward_stock',(-22.7,8.31,z+.45),(.63,.91,.90),.40);donor('industrial_storage_cart','i_ward_stock',(-30.47,10.6,z+.5),(.72,.94,1.0),.18)
 if z<7.68:
  donor('old_bed_frame','i_ward_stock',(-29.10,7.17,z+.47),(1.12,2.01,.94));B('i_ward','Recovered worn mattress on authentic original bed frame',(-29.10,7.17,z+.60),(1.04,1.90,.12),'Mattress',.025)
 x=-28.02;y=9.06;rod('i_ward','Suspended curtain track actual steel rail',(x,y-1.14,z+2.86),(x,y+1.09,z+2.86),.037,'Steel')
 for yy in (y-1.01,y+.94):rod('i_ward','Fixed curtain track hanger to existing floor soffit',(x,yy,z+2.86),(x,yy,z+3.64),.032,'Steel')
 vv=[];ff=[];n=25
 for j in range(n):
  yy=y-1.10+2.14*j/(n-1);xx=x+.075*math.sin(j*.95);h=1.86+.07*math.sin(j*.77);vv.extend([(xx,yy,z+2.81),(xx-.05*math.cos(j*.7),yy,z+2.81-h)])
 for j in range(n-1):ff.append((j*2,(j+1)*2,(j+1)*2+1,j*2+1))
 mesh('i_ward','Hanging ruined hospital privacy cloth with real folds',vv,ff,'Curtain')
donor('industrial_storage_cart','i_pump_stock',(12.8,8.33,-3.34),(.76,1.09,1.0),.10);donor('medical_box','i_pump_stock',(12.17,8.22,-3.66),(.46,.38,.36),.16);donor('modular_industrial_pipes_01','i_pump_stock',(18.55,8.7,-2.64),(.66,.84,2.4),.26)
for z in (-3.1,-2.0):rod('i_pump','Actual retaining pipe support strap',(18.55,8.7,z),(18.95,8.7,z),.10,'Steel')
# New sparse visible pale physical lights, six exact base markers still preserved.
def fixed_lamp(n,xyz,host,role='i_lamps'):
 x,y,z=xyz;B(role,'Physical retrofitted caged lamp housing',(x,y,z+.080),(.53,.28,.16),'Steel');B(role,'Lantern_'+n,xyz,(.43,.17,.050),'Pale',.004)
 for dx in (-.16,.16):rod(role,'Attached actual fixture support rod',(x+dx,y,z+.12),(host[0]+dx,host[1],host[2]),.028,'Steel')
 lights.append({'mesh':'Lantern_'+n,'xyz':xyz,'material':'glow_a','rgb_linear':[.75,.67,.43]})
fixed_lamp('TriageReceptionNew',(4.90,-10.2,3.45),(4.90,-10.2,3.64));fixed_lamp('WardSupportNew',(-28.8,8.6,10.96),(-28.8,8.6,11.33))
x,y=5.7,-22.03;B('s_lamps','Apron practical grounded post shoe',(x,y,.16),(.34,.36,.32),'Cement005');rod('s_lamps','Actual post up to apron practical arm',(x,y,.29),(x,y,3.78),.078,'Steel');rod('s_lamps','Cantilever arm joined to real pole',(x,y,3.73),(4.04,-22.83,3.73),.093,'Steel');fixed_lamp('ApronRain',(4.04,-22.83,3.56),(4.04,-22.83,3.73),'s_lamps')
manifest_draft={'name':'Wardline Hospital authored facade/medical service polish','base_source':'bld_hospital canonical shell+interior','base_manifest':old_manifest,'plot_m':[72,48],'unit_scale':1,'origin':[0,0,0],'floor_count':3,'basement':True,'preserved_walking_paths':old_manifest['walking_paths'],'preserved_doors':old_manifest['doors'],'preserved_treads':old_manifest['tread_samples'],'preserved_chest_slots':old_manifest['chest_slots'],'base_lights':old_manifest['lights'],'additional_lights':lights,'official_facade_placements':off_placements,'donor_support':equipment,'water_bounds':[px0,px1,py0,py1,-.06,-.18],'status':'Source-only; old canonical geometry preserved, actual independent exact combined shell/interior QA required before promotion'}

# R4: preserve geometry and original image bytes; lower excessive official shutter whites.
for m in bpy.data.materials:
 if not m.use_nodes:continue
 t=m.node_tree;bs=t.nodes.get('Principled BSDF')
 if bs is None:continue
 if bs.inputs['Base Color'].is_linked and ('rollershutter_window' in m.name or 'modular_urban_apartments_facade_objects' in m.name):
  old=bs.inputs['Base Color'].links[0].from_socket;n=t.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1;n.inputs[2].default_value=(.43,.49,.46,1) if 'rollershutter' in m.name else (.80,.83,.78,1);t.links.new(old,n.inputs[1]);t.links.new(n.outputs[0],bs.inputs['Base Color'])
 if bs.inputs['Base Color'].is_linked and any(k in m.name.lower() for k in ('wheelchair','crate','plastic_gallon','medical_box')):
  old=bs.inputs['Base Color'].links[0].from_socket;n=t.nodes.new('ShaderNodeHueSaturation');n.inputs['Saturation'].default_value=.55;n.inputs['Value'].default_value=.88;t.links.new(old,n.inputs['Color']);t.links.new(n.outputs['Color'],bs.inputs['Base Color'])
 if 'contaminated still water' in m.name.lower():
  bs.inputs['Roughness'].default_value=.055;bs.inputs['IOR'].default_value=1.333;bs.inputs['Transmission Weight'].default_value=.09;bs.inputs['Base Color'].default_value=(.035,.061,.047,1)
# Actual ambulance transfer/supply remnant on right apron, no entry route intrusion.
a,b,c,d=10.48,14.98,-19.70,-15.82;floor('s_r4_transfer','Actual raised triage receiving stock pad',a,b,c,d,.105,.17,'DampCement')
for x in (a+.16,b-.16):
 for y in (c+.18,d-.18):
  B('s_r4_transfer','Actual transfer shade post bearing shoe',(x,y,.14),(.34,.34,.28),'Cement005');rod('s_r4_transfer','Rigid transfer canopy anchored upright',(x,y,.27),(x,y,3.10),.079,'Steel')
for y in (c+.18,d-.18):rod('s_r4_transfer','Canopy cross-bearing beam',(a+.16,y,3.10),(b-.16,y,3.10),.075,'Steel')
for x in (a+.16,b-.16):rod('s_r4_transfer','Canopy long-bearing beam',(x,c+.18,3.10),(x,d-.18,3.10),.075,'Steel')
B('s_r4_transfer','Patched medical receiving canopy roof',((a+b)/2,(c+d)/2,3.23),(b-a+.19,d-c+.14,.14),'MutedPanelBrown',.007,(.018,0,0));B('s_r4_transfer','Transfer rear battered concrete wall',((a+b)/2,d-.15,1.28),(b-a-.18,.25,2.54),'SootCement');B('s_r4_transfer','Faded transfer identification frame',((a+b)/2,c-.12,3.38),(2.90,.12,.43),'FadedRedBrown')
for xx in (a+1.18,b-1.13):rod('s_r4_transfer','Transfer sign backing post into real canopy',(xx,c-.12,3.10),(xx,c-.12,3.59),.035,'Steel')
B('s_r4_transfer','Old triage cross over receiving panel',(a+1.13,c-.19,3.38),(.11,.025,.28),'MedicalMark');B('s_r4_transfer','Old triage cross lateral',(a+1.13,c-.19,3.38),(.28,.025,.11),'MedicalMark')
for j in range(4):
 x=a+1.65+j*.44;rod('s_r4_transfer','Painted faded intake glyph',(x,c-.195,3.47),(x+.22,c-.195,3.30),.017,'MedicalMark',8)
donor('old_military_crate','s_r4_apron_donor',(13.95,-17.51,.105+.205),(.86,.66,.41),.17);donor('medical_box','s_r4_apron_donor',(13.95,-17.51,.105+.41+.125),(.53,.39,.25),-.16);donor('industrial_storage_cart','s_r4_apron_donor',(13.05,-16.65,.105+.50),(.72,1.13,1.0),.16);donor('metal_trash_can','s_r4_apron_donor',(14.42,-16.50,.105+.40),(.40,.42,.80),.15)
donor('wheelchair_01','s_r4_apron_donor',(11.27,-18.58,.105+.46),(.64,.85,.92),.22);donor('old_bed_frame','s_r4_apron_donor',(12.18,-17.18,.105+.46),(1.11,1.97,.92),-.11);B('s_r4_transfer','Recovered stretcher mattress on actual metal frame',(12.18,-17.18,.105+.65),(1.03,1.89,.13),'Mattress',.026);donor('steel_frame_shelves_01','s_r4_apron_donor',(11.24,-16.60,.105+.94),(.90,.43,1.88),-.04);donor('wooden_crate_02','s_r4_apron_donor',(14.26,-19.00,.105+.24),(.55,.48,.48),.31)
for x,y in ((-11.8,-18.35),(-10.8,-19.34),(-17.12,-17.96)):
 donor('old_military_crate','s_r4_apron_donor',(x,y,.17),(.71,.49,.34),.22);donor('medical_box','s_r4_apron_donor',(x,y,.34+.12),(.42,.23,.24),.09);donor('metal_trash_can','s_r4_apron_donor',(x+.38,y+.57,.37),(.40,.40,.74),.16);donor('trashbag','s_r4_apron_donor',(x-.45,y+.37,.19),(.45,.40,.38),.21);donor('nettle_plant','s_r4_apron_donor',(x-.32,y-.47,.20),(.48,.52,.40),.12);donor('fern_02','s_r4_apron_donor',(x+.33,y-.36,.28),(.60,.58,.56),.25)
def rubble(x,y,z,r,h):
 n=6;verts=[]
 for j in range(n):
  a=j*math.tau/n;rr=r*(.62+.30*rng.random());verts.append((x+rr*math.cos(a),y+.7*rr*math.sin(a),z))
 for v in list(verts):verts.append((x+(v[0]-x)*(.64+.2*rng.random()),y+(v[1]-y)*(.64+.2*rng.random()),z+h*(.65+.3*rng.random())))
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)];mesh('s_r4_rubble','Actual chipped cast rubble grounded curbside',verts,fs,'SootCement')
for x,y in ((-13.2,-16.28),(-8.95,-16.60),(7.65,-16.11),(15.12,-19.39),(5.17,-22.24),(2.5,-23.2)):
 for j in range(16):
  a=j*2.39996;rr=.52*(j/16)**.5;rubble(x+rr*math.cos(a),y+.8*rr*math.sin(a),-.007,.048+.12*rng.random(),.04+.075*rng.random())
 for j in range(3):donor('nettle_plant','s_r4_growth',(x-.22+j*.20,y-.25,.19),(.27,.32,.38),.17*j)
for i,(x,y,rx,ry) in enumerate(((-10.7,-18.0,.85,.55),(14.9,-18.2,.84,.82),(5.25,-23.15,.55,.63),(-14.3,-15.84,.75,.30))):
 vv=[]
 for j in range(9):
  t=j*math.tau/9;r=.72+.20*math.cos(j*1.73+i);vv.append((x+r*rx*math.cos(t),y+r*ry*math.sin(t),.002))
 mesh('s_r4_runoff','Thin localized damp concrete-asphalt seep',vv,[tuple(range(9))],'DampCement')

# Genuine CC0 shelves with actual mesh raycast seating rather than guessed shelf height.
from mathutils.bvhtree import BVHTree
def place_boxes(group,x,y,z):
 oo=roles[group];verts=[];faces=[];bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 for ob in oo:
  me=ob.evaluated_get(deps).data;me.calc_loop_triangles();off=len(verts);verts.extend(ob.matrix_world@v.co for v in me.vertices);faces.extend(tuple(off+i for i in t.vertices) for t in me.loop_triangles)
 T=BVHTree.FromPolygons(verts,faces,all_triangles=True)
 for i,desired in enumerate((z+.43,z+.91,z+1.38)):
  for dy in (-.22,.19):
   ray,n,ix,d=T.ray_cast(Vector((x,y+dy,desired+.16)),Vector((0,0,-1)),.35)
   if ray is not None and n.z>.45:donor('medical_box','i_r4_stock',(x,y+dy,ray.z+.105),(.31,.31,.21),.20*i)
for x,y,z in ((6.5,-7.16,0),(-7.1,-7.31,0),(-30.1,9.35,7.68),(-24.10,8.86,3.84)):
 group=donor('steel_frame_shelves_01','i_r4_stock',(x,y,z+.95),(.50,1.35,1.90),math.pi*.5);place_boxes(group,x,y,z);donor('medical_box','i_r4_stock',(x+.40,y-.60,z+.16),(.45,.38,.32),.12);donor('plastic_crate_02','i_r4_stock',(x+.42,y+.58,z+.11),(.42,.40,.22),.18)
for x,y in ((-6.9,-8.30),(-7.05,-7.50),(5.72,-5.8),(6.45,-5.85)):donor('painted_wooden_chair_01','i_r4_stock',(x,y,.47),(.50,.58,.94),.22 if x>0 else -.20)
x=6.22;y=-7.44
for yy in (y-1.18,y+1.18):
 B('i_r4_triage','Privacy partition stand foot',(x,yy,.085),(.22,.28,.17),'Cement007');rod('i_r4_triage','Actual waiting screen steel uprights',(x,yy,.16),(x,yy,2.44),.047,'Steel')
rod('i_r4_triage','Actual supported screening curtain rail',(x,y-1.18,2.44),(x,y+1.18,2.44),.039,'Steel');vv=[];ff=[]
for j in range(21):
 yy=y-1.1+2.2*j/20;xx=x+.064*math.sin(j*.94);vv.extend([(xx,yy,2.39),(xx-.03,yy,.52+.08*math.sin(j*.72))])
for j in range(20):ff.append((j*2,(j+1)*2,(j+1)*2+1,j*2+1))
mesh('i_r4_triage','Physically hung folded privacy screen',vv,ff,'Curtain')
# Inert pump mechanical room, real pad/supported manifold tied to original concrete and old housings, preserve dry route y<=6.4.
for x,y in ((13.50,10.48),(17.65,10.48)):floor('i_r4_pump','Real raised pump bearing foundation',x-.84,x+.84,y-.58,y+.58,-3.64,.22,'DampCement')
donor('old_military_compressor','i_r4_pump_stock',(13.50,10.48,-3.64+.55),(1.45,.79,1.10),.08);donor('portable_generator','i_r4_pump_stock',(17.65,10.48,-3.64+.40),(1.03,.66,.80),.14);donor('medical_box','i_r4_pump_stock',(17.00,10.79,-3.64+.12),(.44,.23,.24),.14)
for x in (12.22,14.83,17.76):
 B('i_r4_pump','Grounded pipe manifold base stand',(x,13.15,-3.70),(.33,.34,.28),'Cement007');rod('i_r4_pump','Actual manifold support upright',(x,13.15,-3.62),(x,13.15,-1.72),.068,'Steel')
for y in (12.95,13.23):rod('i_r4_pump','Real long horizontal rusted manifold',(11.94,y,-1.77),(18.60,y,-1.77),.11,'Worn',24)
for x in (12.31,13.78,15.33,17.05,18.01):
 rod('i_r4_pump','Actual pump feed leg and elbow',(x,13.1,-1.77),(x,12.25,-1.77),.085,'Worn',20);rod('i_r4_pump','Feed descender connects original old housing',(x,12.25,-1.77),(x,12.25,-2.29),.085,'Worn',20);rod('i_r4_pump','Pipe joint flange',(x,13.23,-1.77),(x+.065,13.23,-1.77),.14,'Steel',24)
for x in (12.22,17.76):rod('i_r4_pump','Physical pipe wall bracket',(x,13.23,-1.77),(x,14.77,-1.95),.070,'Steel')
fixed_lamp('PumpServiceNew',(15.25,10.64,-.42),(15.25,10.64,-.20))
manifest_draft['status']='R4 source-only physically layered hospital service, retained base geometry and exact QA pending'
