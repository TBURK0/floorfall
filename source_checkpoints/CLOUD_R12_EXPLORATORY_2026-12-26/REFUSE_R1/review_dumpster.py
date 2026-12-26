"""Editable static dumpster + exact folded trash material author and guarded two-view sample review."""
from pathlib import Path
import runpy,sys,os,json,math,hashlib,struct,zlib,time
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
SRC=HERE/'dumpster_source.py';GEOM_PROOF=HERE/'SOURCE_GEOMETRY_RECEIPT.json'
PINS={SRC:'09da10d18f8e36f27533ce68b37d30f144dabbc85850bf16524e53fab951643b',GEOM_PROOF:'c0157c082b92c1c5b6d68086218210ce19c453b45fb99ff14897276458bc80fb',ROOT/'floorfall_cloud_r12_curb_refuse_source'/'build_blender.py':'044967f5fe72b5e31a7fa3d248980027937a65a5b1a44b81081978be115dc451'}
UV='ScanMetricPBR'
CAMERAS={'dumpster_hero':{'eye':(3.8,-4.4,2.4),'target':(.35,-.06,.66),'lens_mm':48.},'dumpster_street_close':{'eye':(2.65,-3.65,1.56),'target':(.34,-.1,.55),'lens_mm':40.}}
STEEL={'body':((.105,.145,.112),.70,.25),'rib':((.095,.127,.102),.72,.30),'lid':((.090,.115,.10),.73,.25),'lidrib':((.087,.110,.096),.73,.30),'hardware':((.142,.146,.132),.68,.68),'oxide':((.095,.085,.065),.78,.57),'label':((.35,.33,.24),.84,.15)}
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def source():
 for p,h in PINS.items():assert H(p)==h,p
 m=runpy.run_path(str(SRC));p=m['proof']();assert json.loads(json.dumps(p))==json.loads(GEOM_PROOF.read_text())
 return m,p
def material_plan(n,q):
 r=q['role'];b=q['bounds'];base,rough,metal=STEEL[r]
 if r in('lid','lidrib')and n.startswith('Lid_1_'):base=(.155,.157,.125)
 rules=[]
 def one(i,p,a,b,w,why):assert 0<=a<b and 0<w<=1;rules.append((i,p,a,b,w,why))
 def ends(i,a,b0,w,why):
  for p in(b[0][i],b[1][i]):one(i,p,a,b0,w,why)
 if r=='body':
  one(2,b[0][2],.07,.23,.92,'floor-level splash and lower seam');one(2,b[1][2],.025,.12,.75,'rim runoff')
  ends(0,.015,.09,.66,'corner folds')
  for x in(-.63,-.33,0.,.33,.63):one(0,x,.006,.04,.27,'pressed rib water streak')
 elif r=='rib':
  ends(2,.025,.105,.90,'weld end and water pooling');ends(1,.002,.013,.30,'folded exposed edge')
 elif r in('lid','lidrib'):
  ends(1,.025,.13,.75,'hinge and drip edge');ends(0,.004,.035,.40,'seam edge')
 elif r=='label':
  ends(0,.003,.018,.55,'placard worn corners');ends(2,.003,.018,.55,'placard worn edges')
 elif r=='oxide':
  # Only small exposed hinge/axle/fastener assemblies.
  ends(0,.014,.065,.85,'small exposed pin ends');ends(2,.008,.04,.75,'small exposed metal')
 else:
  ends(2,.008,.055,.65,'seated joint and water runoff')
  if 'Caster'in n:one(2,b[0][2],.015,.06,.9,'ground splash')
  elif 'rim'in n.lower():ends(0,.02,.13,.55,'rim corner seam')
  else:ends(1,.008,.035,.4,'exposed end seat')
 return {'base':base,'rough':rough,'metal':metal,'rules':rules}
def mask_at(plan,v):
 def sm(t):return t*t*(3-2*t)
 return max(w*(1-sm(min(1.,max(0.,(abs(v[i]-p)-a)/(b-a)))))for i,p,a,b,w,_ in plan['rules'])
def proof():
 m,p=source();parts,seats,host=m['generate']();G=m['G'];plans={n:material_plan(n,q)for n,q in parts.items()if q['role']in STEEL}
 # Source deterministic approximate area-weighted mask probes, not rendered pixels.
 aa=ww=0.;mask_rows={}
 for n,plan in plans.items():
  a=w=0.
  for f in parts[n]['f']:
   A,B,C=(parts[n]['v'][j]for j in f);ar=G['norm'](G['cross'](G['sub'](B,A),G['sub'](C,A)))/2
   q=G['mul'](G['add'](G['add'](A,B),C),1/3);a+=ar;w+=ar*mask_at(plan,q)
  aa+=a;ww+=w;mask_rows[n]=w/a
 assert 0<ww/aa<.65
 # Props fit both fixed views, sample ground can crop intentionally.
 views={};vv=[v for q in parts.values()for v in q['v']]
 for n,c in CAMERAS.items():
  f=G['unit'](G['sub'](c['target'],c['eye']));r=G['unit'](G['cross'](f,(0,0,1)));u=G['cross'](r,f);pts=[]
  for v in vv:
   z=G['sub'](v,c['eye']);depth=G['dot'](z,f);assert depth>0
   pts.append((.5+G['dot'](z,r)/depth*c['lens_mm']/36,.5+G['dot'](z,u)/depth*c['lens_mm']/36*1920/1080))
  ext=[[min(x[i]for x in pts)for i in(0,1)],[max(x[i]for x in pts)for i in(0,1)]];assert min(ext[0])>.025 and max(ext[1])<.975
  views[n]={**c,'source_prop_projection_bounds':ext}
 return {'state':'SOURCE_ONLY_EDITABLE_DUMPSTER_REVIEW_PLAN_NOT_RENDERED_NOT_NATIVE_NOT_ART','source_sha256':H(Path(__file__)),'exact_pins':{str(k.relative_to(ROOT)):v for k,v in PINS.items()},'geometry_receipt_sha256':H(GEOM_PROOF),'source_parts':p['parts'],'source_triangles':p['triangles'],'source_seats':p['source_seat_count'],'same_facing_zero':True,'material_plans':plans,'source_mask_centroid_weighted_area_fraction':ww/aa,'source_mask_per_part_centroid_fraction':mask_rows,'scope_mask':'triangle centroid area-weighted estimate, actual visible pixel fraction not claimed','CC0_exact_source_roles':p['source_maps'],'original_refuse_material_role_graph_reused':True,'camera_source_projection':views,'controls':{'engine':'Cycles CPU','threads':4,'samples':32,'seed':179,'denoise':False,'natural_cool_overcast_only':True,'resolution':[1920,1080],'view':'AgX Medium High Contrast exposure .35'},'actual_required':['F32 geometry/face sequence, actual 92 positive seats and zero same-facing coplanar overlap','actual fresh metric UV before/calc/free and signed tangent frame; smooth bag actual corner normal only (no GL map)','actual raw CC0 role links, one shared causal mask for four channels, original donor per-face procedural roles','two genuine 1920 RGB CRC plus editable blend; no actual game site']}
def png(p):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;ct=0;endtype=None
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];t=b[i+4:i+8];end=i+8+n;assert end+4<=len(b)and zlib.crc32(b[i+4:end])&0xffffffff==struct.unpack_from('>I',b,end)[0]
  if t==b'IHDR':assert struct.unpack('>IIBBBBB',b[i+8:end])==(1920,1080,8,2,0,0,0)
  i=end+4;ct+=1;endtype=t
 assert i==len(b)and endtype==b'IEND'
 return {'path':p.name,'sha256':H(p),'bytes':len(b),'dimensions':[1920,1080],'CRC_chunks':ct}
def save(p,x):
 assert not os.path.lexists(p)
 with p.open('x')as f:f.write(json.dumps(x,indent=2)+'\n')
def build_bpy(scene):
 import bpy
 m,p=source();parts,seats,host=m['generate']();G=m['G'];maps=p['source_maps'];coll=bpy.data.collections.new('Standalone refuse dumpster module');scene.collection.children.link(coll)
 cc={}
 for asset,row in maps.items():
  for r,v in row['roles'].items():
   image=bpy.data.images.load(str(ROOT/v['relative_path']),check_existing=False);image.colorspace_settings.name='sRGB'if r=='diff'else'Non-Color';cc[asset,r]=image
 def raw(n,l,asset):
  uv=n.new('ShaderNodeUVMap');uv.uv_map=UV;tx={}
  for r,row in maps[asset]['roles'].items():
   t=n.new('ShaderNodeTexImage');t.image=cc[asset,r];t.extension='REPEAT';l.new(uv.outputs['UV'],t.inputs['Vector']);tx[r]=t
  return tx
 def steel(nm,q):
  plan=material_plan(nm,q);ma=bpy.data.materials.new('Dumpster steel '+nm);ma.use_nodes=True;nt=ma.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
  tex=raw(n,l,'rusty_metal_04');ge=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(ge.outputs['Position'],sp.inputs['Vector']);masks=[]
  for axis,center,lo,hi,w,why in plan['rules']:
   sub=n.new('ShaderNodeMath');sub.operation='SUBTRACT';l.new(sp.outputs[axis],sub.inputs[0]);sub.inputs[1].default_value=center
   dist=n.new('ShaderNodeMath');dist.operation='ABSOLUTE';l.new(sub.outputs[0],dist.inputs[0])
   ramp=n.new('ShaderNodeMapRange');ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True;l.new(dist.outputs[0],ramp.inputs['Value']);ramp.inputs['From Min'].default_value=lo;ramp.inputs['From Max'].default_value=hi;ramp.inputs['To Min'].default_value=w;ramp.inputs['To Max'].default_value=0.;ramp.label=why;masks.append(ramp.outputs['Result'])
  mask=masks[0]
  for v in masks[1:]:
   mx=n.new('ShaderNodeMath');mx.operation='MAXIMUM';l.new(mask,mx.inputs[0]);l.new(v,mx.inputs[1]);mask=mx.outputs[0]
  mask.node.name='Shared physical dumpster coating loss'
  # Very subtle original procedural coating texture between actual source exposure zones.
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=37.;noise.inputs['Detail'].default_value=2.4;noise.inputs['Roughness'].default_value=.65;l.new(ge.outputs['Position'],noise.inputs['Vector'])
  tint=n.new('ShaderNodeValToRGB');tint.name='Coating subtle procedural tint';l.new(noise.outputs['Fac'],tint.inputs[0]);tint.color_ramp.elements[0].color=(*(a*.82 for a in plan['base']),1.);tint.color_ramp.elements[1].color=(*(a*1.12 for a in plan['base']),1.)
  rmap=n.new('ShaderNodeMapRange');rmap.name='Coating subtle roughness';l.new(noise.outputs['Fac'],rmap.inputs['Value']);rmap.inputs['To Min'].default_value=max(.45,plan['rough']-.075);rmap.inputs['To Max'].default_value=min(.96,plan['rough']+.075)
  nmnode=n.new('ShaderNodeNormalMap');nmnode.space='TANGENT';nmnode.uv_map=UV;nmnode.inputs['Strength'].default_value=.65
  for label,dst,under in [('diff',bs.inputs['Base Color'],tint.outputs['Color']),('rough',bs.inputs['Roughness'],rmap.outputs['Result']),('metal',bs.inputs['Metallic'],None),('nor_gl',nmnode.inputs['Color'],None)]:
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.name='Localized source '+label;l.new(mask,mix.inputs[0]);l.new(tex[label].outputs['Color'],mix.inputs[2])
   if under:l.new(under,mix.inputs[1])
   else:mix.inputs[1].default_value=(plan['metal'],)*3+(1.,)if label=='metal'else(.5,.5,1.,1.)
   l.new(mix.outputs['Color'],dst)
  fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=175.;fine.inputs['Detail'].default_value=2.;l.new(ge.outputs['Position'],fine.inputs['Vector'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.00055;l.new(fine.outputs['Fac'],bump.inputs['Height']);l.new(nmnode.outputs['Normal'],bump.inputs['Normal']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
  return ma
 def rubber():
  ma=bpy.data.materials.new('Old matte stationary rubber');ma.use_nodes=True;n=ma.node_tree.nodes;l=ma.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.025,.026,.022,1.);bs.inputs['Roughness'].default_value=.86;bs.inputs['Metallic'].default_value=0.
  ge=n.new('ShaderNodeNewGeometry');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=154.;l.new(ge.outputs['Position'],noise.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00045;b.inputs['Strength'].default_value=.24;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal']);return ma
 donor=runpy.run_path(str(ROOT/'floorfall_cloud_r12_curb_refuse_source'/'build_blender.py'));donor_roles=sorted({r for q in parts.values()for r in q['meta'].get('source_role_assignments',[])})
 dm={r:donor['mat'](r)for r in donor_roles};rub=rubber()
 hostmat=bpy.data.materials.new('Standalone actual scuffed cement sample floor');hostmat.use_nodes=True;n=hostmat.node_tree.nodes;l=hostmat.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Metallic'].default_value=0.
 tx=raw(n,l,'scuffed_cement');nm=n.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map=UV;nm.inputs['Strength'].default_value=.65;l.new(tx['nor_gl'].outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal']);l.new(tx['diff'].outputs['Color'],bs.inputs['Base Color']);l.new(tx['rough'].outputs['Color'],bs.inputs['Roughness'])
 full={**parts,'GROUND':{'v':host['v'],'f':m['explicit'](host['v'],host['f']),'role':'host','uv_mode':'planar','meta':{}}};objects={};charts={}
 for name,q in full.items():
  me=bpy.data.meshes.new(name);me.from_pydata(q['v'],[],q['f']);me.update();assert not me.validate(verbose=False)
  ob=bpy.data.objects.new(name,me);coll.objects.link(ob);objects[name]=ob
  role=q['role'];source_roles=q['meta'].get('source_role_assignments')
  if source_roles:
   roles=sorted(set(source_roles));assert len(source_roles)==len(me.polygons)
   for r in roles:me.materials.append(dm[r])
   for i,poly in enumerate(me.polygons):poly.material_index=roles.index(source_roles[i]);poly.use_smooth=role in('bag_black','bag_green')
  else:
   ma=steel(name,q)if role in STEEL else rub if role=='rubber'else hostmat;assert ma
   me.materials.append(ma)
  period=2. if role in STEEL else maps['scuffed_cement']['physical_width_m']if role=='host'else 1.
  layer=me.uv_layers.new(name=UV);layer.active_render=True;ch=[]
  for poly in me.polygons:
   coords,U,V,N=m['metric'](q,poly.index,period);assert tuple(poly.vertices)==tuple(q['f'][poly.index])
   for k,xy in zip(poly.loop_indices,coords):layer.data[k].uv=xy;ch.append((k,xy,U,V,N))
  charts[name]=ch
 return objects,full,charts,seats,m,dm
def actual(out):
 import bpy
 from mathutils import Vector
 from bpy_extras.object_utils import world_to_camera_view
 assert bpy.app.version[:3]==(4,3,2);pr=proof();assert json.loads(json.dumps(pr))==json.loads((HERE/'REVIEW_SOURCE_PLAN.json').read_text())
 out.mkdir(exist_ok=False);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
 objects,full,charts,seats,m,dm=build_bpy(s);G=m['G'];maps=pr['CC0_exact_source_roles'];actual={};rows={};minimum=1.;uvmax=0.
 for name,q in full.items():
  ob=objects[name];me=ob.data;role=q['role'];expected=charts[name];assert len(expected)==len(me.loops)
  assert [tuple(p.vertices)for p in me.polygons]==[tuple(p)for p in q['f']]
  err=max(abs(a-b)for v,x in zip(me.vertices,q['v'])for a,b in zip(v.co,x));assert err<2e-6
  if q['meta'].get('source_role_assignments'):assert [me.materials[p.material_index].name for p in me.polygons]==['R12_REFUSE__'+x for x in q['meta']['source_role_assignments']]
  def observe():
   ly=me.uv_layers.get(UV);assert ly and ly.active_render and len(ly.data)==len(ly.uv)==len(expected)
   legacy=[tuple(ly.data[k].uv)for k,xy,U,V,N in expected];modern=[tuple(ly.uv[k].vector)for k,xy,U,V,N in expected]
   assert legacy==modern
   err=max(abs(a-b)for row,x in zip(expected,legacy)for a,b in zip(row[1],x));assert err<2e-6
   return legacy,err
  be,b0=observe();me.calc_tangents(uvmap=UV);af,b1=observe();assert be==af;mn=1.
  for k,xy,U,V,N in expected:
   lp=me.loops[k];t=tuple(lp.tangent);b=tuple(lp.bitangent);cn=tuple(me.corner_normals[k].vector)
   if role in('bag_black','bag_green'):
    # Exact old procedural bag roles use smooth shading, no GL texture tangent basis claim.
    mn=min(mn,G['dot'](G['cross'](t,b),cn),lp.bitangent_sign)
   else:mn=min(mn,G['dot'](t,U),G['dot'](b,V),G['dot'](G['cross'](t,b),N),lp.bitangent_sign)
  assert mn>.999,(name,mn)
  me.free_tangents();ff,b2=observe();assert ff==be
  me.calc_loop_triangles();assert len(me.loop_triangles)==len(q['f'])<=17000
  actual[name]={'v':[tuple(v.co)for v in me.vertices],'f':[tuple(p.vertices)for p in me.polygons]}
  rows[name]={'F32_source_max_abs':err,'actual_triangle_count':len(me.loop_triangles),'actual_UV_max_abs':max(b0,b1,b2),'fresh_named_UV_values_exact_same':True,'signed_tangent_min':mn,'smooth_bag_no_GL_claim':role in('bag_black','bag_green')};minimum=min(minimum,mn);uvmax=max(uvmax,b0,b1,b2)
 assert len(actual)==73 and sum(len(q['f'])for n,q in actual.items()if n!='GROUND')==4964
 contacts=[]
 for a,b,w in seats:
  ia,da=G['interior'](w,actual[a]);ib,db=G['interior'](w,actual[b]);assert ia and ib and min(da,db)>.0001,(a,b,da,db);contacts.append((a,b,min(da,db)))
 assert len(contacts)==92
 cp=m['coplanar'](actual);assert not cp['hits']
 def linked(dst,kind):
  assert len(dst.links)==1;n=dst.links[0].from_node;assert n.type==kind,(n.name,n.type,kind);return n
 shaders={}
 for name,q in full.items():
  role=q['role']
  if role not in STEEL and role!='host':continue
  bs=objects[name].data.materials[0].node_tree.nodes.get('Principled BSDF');asset='rusty_metal_04'if role in STEEL else'scuffed_cement'
  if role in STEEL:
   bump=linked(bs.inputs['Normal'],'BUMP');normal=linked(bump.inputs['Normal'],'NORMAL_MAP')
   sockets=(bs.inputs['Base Color'],bs.inputs['Roughness'],bs.inputs['Metallic'],normal.inputs['Color']);mix=[linked(k,'MIX_RGB')for k in sockets];labels=('diff','rough','metal','nor_gl')
   assert [n.name for n in mix]==['Localized source '+r for r in labels]
   mask=[n.inputs[0].links[0].from_socket for n in mix];assert all(x==mask[0]for x in mask)and mask[0].node.name=='Shared physical dumpster coating loss'
   tx={r:linked(n.inputs[2],'TEX_IMAGE')for r,n in zip(labels,mix)};plan=material_plan(name,q);expected=plan['rules'];observed=[]
   def visit(sock):
    n=sock.node
    if n.type=='MAP_RANGE':
     assert n.clamp and n.interpolation_type=='SMOOTHSTEP'
     dist=linked(n.inputs['Value'],'MATH');assert dist.operation=='ABSOLUTE';sub=linked(dist.inputs[0],'MATH');assert sub.operation=='SUBTRACT';sep=linked(sub.inputs[0],'SEPXYZ');assert linked(sep.inputs['Vector'],'NEW_GEOMETRY')
     axis={'X':0,'Y':1,'Z':2}[sub.inputs[0].links[0].from_socket.name]
     assert n.inputs['To Max'].default_value==0.
     observed.append((axis,sub.inputs[1].default_value,n.inputs['From Min'].default_value,n.inputs['From Max'].default_value,n.inputs['To Min'].default_value,n.label));return
    assert n.type=='MATH'and n.operation=='MAXIMUM'
    visit(n.inputs[0].links[0].from_socket);visit(n.inputs[1].links[0].from_socket)
   visit(mask[0]);assert len(observed)==len(expected)
   for o,e in zip(observed,expected):assert o[0]==e[0]and o[-1]==e[-1]and max(abs(a-b)for a,b in zip(o[1:-1],e[1:-1]))<2e-6
   shaders[name+'/mask']={'four_actual_shared_links':True,'actual_physical_rules':observed}
  else:
   normal=linked(bs.inputs['Normal'],'NORMAL_MAP');tx={'diff':linked(bs.inputs['Base Color'],'TEX_IMAGE'),'rough':linked(bs.inputs['Roughness'],'TEX_IMAGE'),'nor_gl':linked(normal.inputs['Color'],'TEX_IMAGE')};assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0
  assert normal.space=='TANGENT'and normal.uv_map==UV
  for r,t in tx.items():
   row=maps[asset]['roles'][r];im=t.image;path=Path(bpy.path.abspath(im.filepath)).resolve();assert path==(ROOT/row['relative_path']).resolve()and H(path)==row['sha256']
   assert list(im.size)==[2048,2048]and im.colorspace_settings.name==('sRGB'if r=='diff'else'Non-Color')and t.extension=='REPEAT'and linked(t.inputs['Vector'],'UVMAP').uv_map==UV
   shaders[name+'/'+r]={'sha256':row['sha256'],'actual_size':list(im.size),'actual_colorspace':im.colorspace_settings.name}
 # Exact source donor graphs emitted by pinned original functions, actual shader node and role readback.
 for r,ma in dm.items():
  bs=ma.node_tree.nodes.get('Principled BSDF');assert linked(bs.inputs['Base Color'],'VALTORGB')and linked(bs.inputs['Roughness'],'MAP_RANGE')and linked(bs.inputs['Normal'],'BUMP')
  assert bs.inputs['Emission Strength'].default_value==0.
  shaders['donor/'+r]={'actual_role':ma.name,'original_procedural_graph_links_verified':True,'no_scan_claim':True}
 assert all(o.type!='LIGHT'for o in s.objects)
 world=bpy.data.worlds.new('Natural cool overcast only');world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.54,.64,.67,1);bg.inputs[1].default_value=1.15;s.world=world
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False;s.cycles.seed=179
 s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.film_transparent=False
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35;s.render.use_compositing=False;s.render.use_sequencer=False
 cams={}
 for n,c in CAMERAS.items():
  d=bpy.data.cameras.new(n);d.lens=c['lens_mm'];d.sensor_width=36.;d.sensor_fit='HORIZONTAL';o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=c['eye'];o.rotation_euler=(Vector(c['target'])-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o;s.view_layers[0].update()
  pts=[tuple(world_to_camera_view(s,o,v.co))for name,ob in objects.items()if name!='GROUND'for v in ob.data.vertices];assert all(.025<x<.975 and .025<y<.975 and z>0 for x,y,z in pts)
  cams[n]={**c,'actual_prop_projection_bounds':[[min(q[i]for q in pts)for i in(0,1)],[max(q[i]for q in pts)for i in(0,1)]]}
 s.camera=bpy.data.objects['dumpster_hero'];blend=out/'dumpster_editable.blend';assert not os.path.lexists(blend);bpy.ops.wm.save_as_mainfile(filepath=str(blend),relative_remap=False)
 save(out/'ACTUAL_SOURCE_AND_STAGE.json',{'state':'ACTUAL_EXPLORATORY_DUMPSTER_SAMPLE_NOT_NATIVE_NOT_AAA','source_plan_sha256':H(HERE/'REVIEW_SOURCE_PLAN.json'),'actual_module_meshes':72,'actual_module_triangles':4964,'actual_positive_seats':contacts,'actual_same_facing_zero':cp,'actual_meshes':rows,'actual_signed_tangent_min':minimum,'actual_UV_max_abs':uvmax,'actual_shader_readbacks':shaders,'camera_settings':cams,'render_controls':pr['controls'],'editable_blend_sha256':H(blend),'editable_blend_bytes':blend.stat().st_size})
 frames={}
 for n in CAMERAS:
  s.camera=bpy.data.objects[n];file=out/(n+'.png');assert not os.path.lexists(file);s.render.filepath=str(file);start=time.perf_counter();bpy.ops.render.render(write_still=True);frames[n]=dict(png(file),render_wall_sec=time.perf_counter()-start);save(out/(n+'_FRAME_RECEIPT.json'),frames[n])
 save(out/'ACTUAL_RENDER_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_TWO_VIEWS_NOT_NATIVE_NOT_AAA','source_stage_sha256':H(out/'ACTUAL_SOURCE_AND_STAGE.json'),'actual_frames':frames})
 print('DUMPSTER_R1_ACTUAL_RENDER_COMPLETE',flush=True)
if __name__=='__main__':
 if sys.argv[1:]==['--proof']:print(json.dumps(proof(),indent=2,sort_keys=True))
 else:
  args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2 and args[0]=='--actual-dumpster-review'
  raw=args[1];out=Path(raw);assert raw==str(out)and out.is_absolute()and '..'not in out.parts and out.parent==HERE and out.name.startswith('actual_')and not os.path.lexists(out)
  assert not any(p.is_symlink()for p in[out,*out.parents]);actual(out)
