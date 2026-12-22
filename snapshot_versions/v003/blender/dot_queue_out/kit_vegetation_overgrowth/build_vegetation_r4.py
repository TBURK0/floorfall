"""Source-only candidate, no render/save/export."""
from pathlib import Path
import bpy, random, math
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
rng=random.Random(6811)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,c,folder=None,stem=None,opacity=False):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;t=m.node_tree;n=t.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.67
 if not folder:return m
 for k,dest in (('albedo','Base Color'),('roughness','Roughness'),('normal_gl','Normal'),('opacity','Alpha')):
  if k=='opacity' and not opacity:continue
  q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(R/folder/f'{stem}_{k}.png'),check_existing=True);q.image.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
  if k=='normal_gl':
   b=n.new('ShaderNodeNormalMap');b.inputs['Strength'].default_value=.6;t.links.new(q.outputs['Color'],b.inputs['Color']);t.links.new(b.outputs[0],p.inputs[dest])
  else:t.links.new(q.outputs['Color'],p.inputs[dest])
 if opacity:m.surface_render_method='DITHERED'
 return m
ivy=mat('Ivy/Moss wet cutout',(.11,.151,.075),'mat_vines_and_moss_leaves_atlas','vines_moss_atlas',True)
soil=mat('Bank dirt and aggregate',(.1,.09,.062),'mat_rubble_gravel_dirt_ground','rubble_gravel_dirt_ground')
cement=mat('Old moss cement',(.14,.15,.12),'mat_mossy_concrete_wall','mossy_concrete')
bark=mat('Fibrous weathered bark',(.09,.071,.047),'prop_overgrown_vines_hanging_and_roots','root')
fern=mat('Dark olive fern frond',(.104,.139,.059)); iron=mat('Oxidized planter',(.115,.08,.052),'mat_corroded_steel_plate','corroded_steel_plate');water=mat('Shallow stagnant water',(.055,.077,.063))
water.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.15
def curve(n,coords,r,material):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(coords)-1)
 for j,(p,co) in enumerate(zip(s.points,coords)):p.co=(*co,1);p.radius=1-.82*j/max(1,len(coords)-1)
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(material)
def mesh(n,verts,faces,matr):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.data.materials.append(matr);return o
def card(n,pt,u,v,k):
 a=Vector(pt);u=Vector(u);v=Vector(v);kink=Vector((0,-.015,0));o=mesh(n,[a-u,a,a+u,a-u+v,a+v+kink,a+u+v],[(0,1,4,3),(1,2,5,4)],ivy)
 uv=o.data.uv_layers.new(); i,j=[(0,.5),(.5,.5),(0,0),(.5,0)][k]
 uvs=((i+.008,j+.008),(i+.25,j+.008),(i+.492,j+.008),(i+.008,j+.492),(i+.25,j+.492),(i+.492,j+.492))
 for l in o.data.loops:uv.data[l.index].uv=uvs[l.vertex_index]
def box(n,pt,dim,m,bevel=.018):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pt);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);q=o.modifiers.new('Spalled lip','BEVEL');q.width=bevel;q.segments=3;return o
# A leaf curtain tied to a drain/wet ledge rather than scattered on wall.
box('A_Cement_WetLedge',(0,.14,2.32),(1.85,.36,.16),cement)
# Individual low-saturation lobed leaves, one blade per connected petiole.
leafm=[mat('Ivy shadow olive',(.041,.061,.025)),mat('Ivy muted mature',(.058,.080,.035)),mat('Ivy damp senescent',(.075,.080,.036))]
vein=mat('Ivy understated midrib',(.090,.106,.049))
def leaf(pt,side,l,w,depth,idx):
 p=Vector(pt); U=Vector((side*.66,depth,-.65)).normalized()
 V=Vector((.68,.15,side*.63)).normalized()
 # Asymmetric ivy lobes and cupped venation, not a rectangular card.
 pivots=((0,0),(.23,-.61),(.40,-1),(.48,-.54),(.68,-.68),(.64,-.28),(1,0),(.63,.26),(.72,.56),(.45,.49),(.37,.86),(.22,.51))
 v=[p+U*l*a+V*w*b+Vector((0,abs(b)*-.008,0)) for a,b in pivots]
 v.append(p+U*l*.43+Vector((0,.016,0)))
 o=mesh('A_AttachedSingleLobedIvyBlade',v,[(i,(i+1)%len(pivots),len(pivots)) for i in range(len(pivots))],leafm[idx]);o.modifiers.new('Thin leaf skin','SOLIDIFY').thickness=.0011
 curve('A_LeafMainVein',[p,p+U*l*.38+Vector((0,.014,0)),p+U*l*.86],.0022,vein)
for i in range(10):
 x=(i-4.5)*.133+rng.uniform(-.032,.032); height=rng.uniform(.48,1.69);phase=rng.uniform(0,math.tau)
 pts=[(x+.075*math.sin(j*.49+phase),-.033-min(1,j/3)*(.042+rng.uniform(.003,.033)),2.31-height*j/17) for j in range(18)]
 curve('A_RootedTaperedIvyStem',pts,.008,bark)
 for j in range(2,len(pts)):
  if rng.random()<.27:continue
  xx,y,z=pts[j];side=(-1)**(i+j);l=rng.uniform(.060,.133)*(1-j*.015);w=l*rng.uniform(.26,.43)
  p=(xx+side*rng.uniform(.020,.056),y-rng.uniform(.012,.038),z+rng.uniform(-.019,.035))
  curve('A_Petiole',[pts[j],p],.0027,bark)
  leaf(p,side,l,w,rng.uniform(-.35,.65),rng.choices([0,1,2],[4,9,2])[0])
for i in range(22):
 x=rng.uniform(-.83,.73);z=2.235-rng.uniform(0,.08)
 card('A_Moss_SeepEdge',(x,-.059,z),(.052,0,.004),(rng.uniform(-.026,.026),-.019,-.088),3)
# B uplifted slab edges, tree grows from actual dirt pocket and cracks widen at root.
for s in (-1,1):
 b=box('B_Separated_Cement',(2.6+s*.49,0,.061),(.88,1.19,.105),cement);b.rotation_euler[1]=s*.055
box('B_MuddyRootPocket',(2.56,-.05,.02),(.23,1.18,.074),soil)
curve('B_Tree_Split_DeadTrunk',[(2.60,-.23,.09),(2.58,-.20,.66),(2.68,-.14,1.18),(2.64,-.10,1.69),(2.79,-.07,2.11)],.15,bark)
for i,ele in enumerate((.71,1.14,1.53)):
 s=(-1)**i;curve('B_DeadTreeFork',[(2.62,-.17,ele),(2.68+s*.23,-.19,ele+.15),(2.68+s*.50,-.27,ele+.37),(2.70+s*.58,-.26,ele+.51)],.051-i*.009,bark)
for i in range(7):
 a=i*math.tau/7;r=rng.uniform(.53,.9)
 curve('B_RootFromSlabGap',[(2.6,-.23,.12),(2.6+.28*r*math.cos(a),-.23+.30*r*math.sin(a),.118),(2.6+.66*r*math.cos(a+.12),-.23+.67*r*math.sin(a+.12),.098),(2.6+r*math.cos(a+.26),-.23+r*math.sin(a+.26),.05)],.043,bark)
# C flooded and hanging planters; fern leaflets trace each frond, not cutout hedge balls.
for i,x in enumerate((4.05,5.48)):
 z=.08+i*1.29
 box('C_Planter_Bottom',(x,0,z-.04),(.94,.57,.08),iron)
 for a in (-1,1):
  box('C_LongRim',(x,a*.27,z+.14),(.94,.06,.31),cement if not i else iron)
  box('C_EndRim',(x+a*.45,0,z+.14),(.055,.51,.31),cement if not i else iron)
  if i:curve('C_HangingRod',[(x+a*.38,0,z+.245),(x+a*.43,.045,z+.72),(x+a*.48,.22,z+.8)],.024,iron)
 box('C_MudSeating',(x,0,z+.087),(.85,.45,.15),soil)
 if not i:box('C_WaterlineSurface',(x+.16,-.015,z+.179),(.5,.38,.005),water,.002)
 for k in range(5):
  a=k*math.tau/5+i*.4; ori=Vector((x-.16,-.07,z+.16)); v=Vector((math.cos(a),math.sin(a),0)); t=Vector((-v.y,v.x,0))
  pts=[ori+.33*(j/12)*v+Vector((0,0,.38*math.sin((j/12)*math.pi*.711))) for j in range(13)]
  curve('C_Fern_Rachis',pts,.007,fern)
  for j in range(2,12):
   p=pts[j]; spread=(1-j/12)*.088
   for side in (-1,1):
    q=p+side*spread*t+v*.046+Vector((0,0,.012))
    mesh('C_SerratedFern_Pinna',[p,p+v*.022+side*spread*.53*t,q,p+v*.042+side*spread*.42*t],[(0,1,2,3)],fern)


# Explicit attach-point empties and independent unparented groups replaced with
# world-preserving parent transforms. Groups may be repositioned as a whole.
anchors={
 'A':('Ledge_Ivy_Module_Origin',(0,.14,2.31)),
 'B':('Slab_RootIntrusion_Module_Origin',(2.6,-.23,0)),
 'C_Flooded':('Flooded_Planter_Module_Origin',(4.05,0,0)),
 'C_Hanging':('Hung_Planter_Module_Origin',(5.48,.22,2.17)),
}
items=list(bpy.context.scene.objects)
for o in items:
 if o.type=='CURVE':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.object.convert(target='MESH')
bpy.context.view_layer.update()
groups={}
for k,(name,origin) in anchors.items():
 e=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(e);e.location=origin;e.empty_display_type='ARROWS';e.empty_display_size=.10;e['module_role']=k;groups[k]=e
bpy.context.view_layer.update()
for o in list(bpy.context.scene.objects):
 if o.type!='MESH':continue
 k=o.name.split('_',1)[0]
 if k=='C':
  xx=o.matrix_world.translation.x
  if abs(xx)<1e-6:xx=sum((o.matrix_world@v.co).x for v in o.data.vertices)/len(o.data.vertices)
  k='C_Hanging' if xx>4.77 else 'C_Flooded'
 w=o.matrix_world.copy(); o.parent=groups[k];o.matrix_world=w
