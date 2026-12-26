"""R4 macro owner/role materials, pure plan + guarded future Blender binder. No bpy import at top, no save/render/geometry changes."""
from pathlib import Path
import hashlib,json,importlib.util,math,collections
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;E=BASE/'floorfall_cloud_r12_facade_E2F';KIT=BASE/'floorfall_cloud_r12_roof_signature_kits_R1'
PINS={HERE/'grouped_macro_mesh_r4.py':'185dfcba9c1cbfccb2de35b51599151eaf86f20e408b481d0a108c719cc0057a',HERE/'megablock_r2.py':'7e330e394a0f82b06916bb89c80a090995446cccfe75abdac42bb44981c7ae15',HERE/'SOURCE_PREFLIGHT_R2.json':'2c3ec28e6f3f7f62ed46c87923c310927c70e5a425db954608c2c66dfcef9767',E/'SCAN_BINDING_RECEIPT.json':'7d523d5bf81c63bc921d81f9e79c8eea86cd58a9f1c1cfe54cd7e54aaf61b322',KIT/'SOURCE_PROOF.json':'928571af287361ff6946b257be00ca2e99d1ef97681c4eb713ca0ec872273618',KIT/'FROZEN_WORLD.json':'911e283608361bed80641a0d08711316b240f9a1a86365661905b49e2d6d158e'}
RAW={'C':'CC0 FormSlab02 actual 2K','C2':'CC0 FineScuffed cast substrate proxy actual 2K','D':'CC0 BareCastRough actual 2K','AS':'CC0 DryAsphalt04 actual 2K','RUST':'CC0 RustPaint04 actual 2K'}
SIGN_RAW={'scuffed_cement':RAW['C2'],'rusty_metal_04':RAW['RUST']}
PROC={'S':'Oxidized rolled steel','SS':'Scuffed dark galvanised steel','P':'Faded teal maintenance enamel','GL':'Dull sealed laminated window','GROUND':'Small stone debris','MOSS':'Grounded small plant leaves','S_CURVE':'Oxidized rolled steel','SS_CURVE':'Scuffed dark galvanised steel','P_CURVE':'Faded teal maintenance enamel','RUST_CURVE':'Sheet repair umber'}
# Linear subdued material factors: coherent owner use/age differences, no arbitrary per-window color. No palette neon.
FAMILY={
 'neutral service':{'C':(.80,.79,.75),'C2':(.79,.81,.80),'D':(.46,.48,.44),'P':(.86,.89,.85),'S':(.92,.93,.91),'SS':(.94,.96,.96),'GL':(1.0,1.0,1.0),'steel_rgb':(.16,.18,.17)},
 'warm weathered housing':{'C':(.83,.76,.68),'C2':(.87,.82,.72),'D':(.49,.48,.40),'P':(.91,.80,.70),'S':(.99,.93,.83),'SS':(.99,.94,.86),'GL':(1.02,.98,.92),'steel_rgb':(.19,.17,.14)},
 'cool industrial ash':{'C':(.72,.76,.79),'C2':(.72,.78,.82),'D':(.40,.45,.47),'P':(.78,.89,.91),'S':(.84,.95,.99),'SS':(.89,.99,1.0),'GL':(.92,1.00,1.04),'steel_rgb':(.14,.17,.19)},
 'older soot-dark workers':{'C':(.67,.65,.60),'C2':(.73,.70,.63),'D':(.39,.40,.35),'P':(.76,.78,.71),'S':(.88,.84,.77),'SS':(.87,.85,.80),'GL':(.96,.96,.92),'steel_rgb':(.14,.145,.13)},
 'mineral moss damp service':{'C':(.73,.78,.68),'C2':(.75,.81,.72),'D':(.40,.47,.36),'P':(.81,.89,.75),'S':(.86,.92,.78),'SS':(.88,.93,.83),'GL':(.94,1.0,.94),'steel_rgb':(.15,.18,.145)},
}
SIG_STEEL={'old_steel':{'base':(.16,.175,.17),'metal':.62,'rough':.49,'raw_base_weight':.24,'tint':(.91,.94,.93),'sat':.45},'rust_edge':{'base':(.18,.155,.13),'metal':.40,'rough':.63,'raw_base_weight':.47,'tint':(.91,.82,.72),'sat':.65},'faded_panel':{'base':(.16,.20,.185),'metal':.42,'rough':.55,'raw_base_weight':.23,'tint':(.82,.90,.86),'sat':.47},'galvanized':{'base':(.21,.225,.22),'metal':.67,'rough':.48,'raw_base_weight':.18,'tint':(.90,.94,.94),'sat':.38}}
SIG_CAST={'repair_cast':(.79,.83,.83),'cast':(.77,.78,.73),'old_cast':(.68,.68,.62)}
SIG_PROC={'old_steel':'Oxidized rolled steel','rust_edge':'Sheet repair umber','tank_coating':'Faded teal maintenance enamel','galvanized':'Scuffed dark galvanised steel','rubber':'Black cable insulation','dark_inside':'Black cable insulation','dead_lamp_lens':None}

def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load_group():
 for p,h in PINS.items():assert H(p)==h,p
 spec=importlib.util.spec_from_file_location('macro_exact_R4',HERE/'grouped_macro_mesh_r4.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);return g

def family(owner):
 n=owner.lower()
 if 'cross street and walk surfaces'in n:return 'neutral service'
 if any(q in n for q in ('waterworks','laundry','refuse housing','service shoulder')):return 'mineral moss damp service'
 if any(q in n for q in ('older','derelict','workers hall','workers block','freight store','old repair')):return 'older soot-dark workers'
 if any(q in n for q in ('works','repair tower','repair hall','repair wing','fabricat','workshop','fleet service','machinery','utility block','plant','industrial')):return 'cool industrial ash'
 if any(q in n for q in ('residence','residential','tenement','dormitory','lodging','apartment','communal','habitation','terrace')):return 'warm weathered housing'
 return 'neutral service'

def weather_fields(g):
 data=g.M.full_generation();rows=data['weather'];allq=data['boxes']+data['cylinders']+data['leaves'];by=collections.defaultdict(list)
 for q in allq:by[(q.get('owner'),q['n'])].append(q)
 out=[]
 for r in rows:
  owner=r['owner'];root=r['actual_source_root'];assert len(by[owner,root])==1,(owner,root,len(by[owner,root]));p=data['roof_plates'][owner];deck=float(p['hi'][2]);x,y,z=r['anchor_world_m'];ex,ey,ez=r['roof_mask_extent_m'];assert p['lo'][0]<x<p['hi'][0]and p['lo'][1]<y<p['hi'][1]and z>=deck-.08,(r,p)
  co=r['cause'];
  if 'soot'in co:tint=(.66,.67,.64);rough=.075;gain=.60
  elif 'organic'in co:tint=(.69,.76,.66);rough=-.09;gain=.55
  elif 'rust'in co:tint=(.73,.70,.64);rough=-.075;gain=.55
  else:tint=(.75,.77,.73);rough=-.08;gain=.53
  # XY smooth ellipse; gravity extends down from exact raised support to selected real deck. Never outside compact support.
  out.append({**r,'exact_source_root_kind':by[owner,root][0].get('kind','cylinder'),'exact_deck_name':p['n'],'deck_z_m':deck,'xy_center_m':[x,y],'xy_radius_m':[ex,ey],'z_support_m':[deck-.06,max(deck+.10,z+ez)],'tint_linear_multiplier':tint,'roughness_delta':rough,'gain':gain,'scope':'compact smooth elliptical XY, gravity from actual raised equipment to actual deck; existing original host material not edited'})
 return out

def source_plan(g=None):
 g=g or load_group();assert H(Path(g.__file__))==PINS[HERE/'grouped_macro_mesh_r4.py']
 source=g.source_parts(True);owners=collections.defaultdict(set)
 for k,q in source:owner=q['owner']or'Cross street and walk surfaces';role=q['role']+('_CURVE'if k=='cylinder'else'');owners[owner].add(role);assert role in set(RAW)|set(PROC)
 fields=weather_fields(g);bymask=collections.defaultdict(list)
 for r in fields:
  for role in r['mask_material_roles']:
   if role in owners[r['owner']]:bymask[(r['owner'],role)].append(r)
 oplan=[]
 for owner,rs in sorted(owners.items()):
  f=family(owner)
  for role in sorted(rs):
   # Only sharing compatible owner-role source family; unique owner material when actual measured local weather applies.
   base_role=role.removesuffix('_CURVE');recipe=FAMILY[f];t=recipe.get(base_role,(1.,1.,1.));
   oplan.append({'owner':owner,'role':role,'family':f,'source_material':RAW.get(role,PROC.get(role)),'tint_linear':t,'steel_rgb':recipe['steel_rgb'],'weather_fields':bymask.get((owner,role),[]),'no_raw_curve_claim':role.endswith('_CURVE')})
 q=json.loads((KIT/'SOURCE_PROOF.json').read_text());sig=[]
 for r in g.signature_parts_and_graph()[0]:
  kit=r['kit'];k=q['geometry'][kit];origin=k['spec']['origin'];local=r['n'].split(' :: ',1)[1];contract=k['material_contract'][local]['contract'];zones=[]
  for ax,c,dead,width,gain,cause in contract['zones']:
   z=float(c)+origin[ax];axes=r['world_bounds_m'];assert z+dead+width>=axes[0][ax]-1e-6 and z-dead-width<=axes[1][ax]+1e-6,(r['n'],z,axes)
   zones.append({'axis':ax,'world_center_m':z,'dead_band_m':dead,'falloff_m':width,'gain':gain,'physical_cause':cause})
  sr=r['role'];scan=r['source_scan_role'];label=SIGN_RAW[scan]if scan else None
  if scan=='scuffed_cement':assert sr in SIG_CAST
  if scan=='rusty_metal_04':assert sr in SIG_STEEL
  if scan is None:assert sr in SIG_PROC
  sig.append({'part_id':r['part_id'],'part_name':r['n'],'owner':r['owner'],'source_role':sr,'exact_raw_material':label,'source_uv_mode':r['source_uv_mode'],'source_scan_period_m':r['source_scan_period_m'],'material_scope':r['material_scope'],'contract_recipe':contract['recipe'],'localized_world_axis_zones':zones,'no_raw_claim':scan is None})
 assert len(sig)==91 and sum(q['exact_raw_material']is not None for q in sig)==73 and sum(q['exact_raw_material']is None for q in sig)==18
 return {'state':'SOURCE_ONLY_R4_MACRO_OWNER_ROLE_PBR_MATERIAL_PLAN_HOLD_ACTUAL','source_sha256':H(Path(__file__)),'exact_pins':{str(p.relative_to(BASE)):h for p,h in PINS.items()},'family_palettes_linear':FAMILY,'owner_role_assignments':oplan,'owner_family_counts':dict(collections.Counter(family(x)for x in owners)),'source_weather_exact_fields':fields,'signature_material_part_ids':sig,'raw_role_bindings':RAW,'procedural_role_bindings':PROC,'source_roles_preserved':True,'no_original_material_or_light_mutation':True}

def build_materials(gmod,scene):
 """Actual future explicit caller only. Returns (materials mapping, evidence). No geometry/save/render. Caller input guard exact E2H, no original edits."""
 import bpy
 from mathutils import Vector
 plan=source_plan(gmod);sr=json.loads((E/'SCAN_BINDING_RECEIPT.json').read_text())['actual_roles'];assert bpy.app.version==(4,3,2) and scene==bpy.context.scene
 old_names=set(m.name for m in bpy.data.materials);objs=set(scene.objects.keys());lights={o.name:(tuple(tuple(r)for r in o.matrix_world),o.data.energy,tuple(o.data.color))for o in scene.objects if o.type=='LIGHT'};world=scene.world;camera=scene.camera
 anchor=scene.objects['Shared world metric material origin'];assert anchor.location.length<1e-8 and anchor.scale==Vector((1,1,1)) and anchor.rotation_euler.to_matrix()==__import__('mathutils').Matrix.Identity(3)
 rawimages={};rawrec={}
 for role,label in RAW.items():
  mat=bpy.data.materials[label];rr=gmod.verify_material({'name':label,'role':role},mat);rawrec[label]=rr;row=sr[label]['actual_file_roles'];got={}
  for x in mat.node_tree.nodes:
   if x.type!='TEX_IMAGE':continue
   im=x.image;p=Path(bpy.path.abspath(im.filepath)).resolve(strict=True);h=H(p);match=[(k,v)for k,v in row.items()if v['sha256']==h];assert len(match)==1;k,v=match[0];assert im.source=='FILE' and im.packed_file is None and list(im.size)==[2048,2048] and im.colorspace_settings.name==v['actual_colorspace'] and p.stat().st_size==v['bytes'];got[k]=im
  assert set(got)==set(row);rawimages[label]=got
 def safe_name(label):return ('MacroR4 '+label)[:42]+' '+hashlib.sha256(label.encode()).hexdigest()[:12]
 def scalar(n,l,op,a,b=None,c=None):
  q=n.new('ShaderNodeMath');q.operation=op
  for i,v in enumerate((a,b,c)):
   if v is None:continue
   if isinstance(v,(float,int)):q.inputs[i].default_value=v
   else:l.new(v,q.inputs[i])
  return q.outputs[0]
 def smooth(n,l,a):return scalar(n,l,'MULTIPLY',scalar(n,l,'MULTIPLY',a,a),scalar(n,l,'SUBTRACT',3.,scalar(n,l,'MULTIPLY',2.,a)))
 def clamp01(n,l,a):return scalar(n,l,'MINIMUM',1.,scalar(n,l,'MAXIMUM',0.,a))
 def coords(n,l):
  tc=n.new('ShaderNodeTexCoord');tc.object=anchor;ss=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],ss.inputs[0]);return ss
 def zone_mask(n,l,ss,z):
  v=scalar(n,l,'ABSOLUTE',scalar(n,l,'SUBTRACT',ss.outputs[z['axis']],z['world_center_m']));d=scalar(n,l,'MAXIMUM',0.,scalar(n,l,'SUBTRACT',v,z['dead_band_m']));p=scalar(n,l,'MAXIMUM',0.,scalar(n,l,'SUBTRACT',1.,scalar(n,l,'DIVIDE',d,z['falloff_m'])));return scalar(n,l,'MULTIPLY',smooth(n,l,p),z['gain'])
 def geo_mask(n,l,ss,w):
  xx=scalar(n,l,'DIVIDE',scalar(n,l,'SUBTRACT',ss.outputs['X'],w['xy_center_m'][0]),w['xy_radius_m'][0]);yy=scalar(n,l,'DIVIDE',scalar(n,l,'SUBTRACT',ss.outputs['Y'],w['xy_center_m'][1]),w['xy_radius_m'][1]);r2=scalar(n,l,'ADD',scalar(n,l,'MULTIPLY',xx,xx),scalar(n,l,'MULTIPLY',yy,yy));rad=smooth(n,l,scalar(n,l,'MAXIMUM',0.,scalar(n,l,'SUBTRACT',1.,r2)))
  z=ss.outputs['Z'];lo,hi=w['z_support_m'];deck=w['deck_z_m'];up=clamp01(n,l,scalar(n,l,'DIVIDE',scalar(n,l,'SUBTRACT',z,lo),deck-lo));dn=clamp01(n,l,scalar(n,l,'DIVIDE',scalar(n,l,'SUBTRACT',hi,z),hi-deck));vert=scalar(n,l,'MULTIPLY',smooth(n,l,up),smooth(n,l,dn));return scalar(n,l,'MULTIPLY',scalar(n,l,'MULTIPLY',rad,vert),w['gain'])
 def gain_union(n,l,ss,zones):
  a=None
  for z in zones:
   v=zone_mask(n,l,ss,z);a=v if a is None else scalar(n,l,'MAXIMUM',a,v)
  return a
 def hue(n,l,inp,sat,val):
  h=n.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;l.new(inp,h.inputs['Color']);return h.outputs[0]
 def tint(n,l,inp,rgb,mask=1.):
  t=n.new('ShaderNodeMixRGB');t.blend_type='MULTIPLY';t.inputs[2].default_value=(*rgb,1.);l.new(inp,t.inputs[1]);
  if isinstance(mask,(float,int)):t.inputs[0].default_value=mask
  else:l.new(mask,t.inputs[0])
  return t.outputs[0]
 def mix(n,l,a,b,mask):
  t=n.new('ShaderNodeMixRGB');t.blend_type='MIX';
  for i,x in enumerate((mask,a,b)):
   if isinstance(x,(float,int)) or isinstance(x,(tuple,list)):t.inputs[i].default_value=x
   else:l.new(x,t.inputs[i])
  return t.outputs[0]
 def apply_fields(n,l,bs,col,rough,ss,weather,zones=None,is_cast=False):
  for w in weather:
   a=geo_mask(n,l,ss,w);col=tint(n,l,col,w['tint_linear_multiplier'],a);rough=clamp01(n,l,scalar(n,l,'ADD',rough,scalar(n,l,'MULTIPLY',a,w['roughness_delta'])))
  if zones:
   a=gain_union(n,l,ss,zones);col=tint(n,l,col,(.67,.70,.64)if is_cast else(.78,.76,.72),a);rough=clamp01(n,l,scalar(n,l,'ADD',rough,scalar(n,l,'MULTIPLY',a,-.10 if is_cast else.09)))
  return col,rough
 def rawmat(label,key,recipe,weather,zones,signature_role=None):
  mat=bpy.data.materials.new(safe_name(key));assert mat.name==safe_name(key);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n['Principled BSDF'];uv=n.new('ShaderNodeUVMap');uv.uv_map='ScanMetricPBR';tx={};ss=coords(n,l)
  for k,im in rawimages[label].items():
   t=n.new('ShaderNodeTexImage');t.name='Exact raw '+k;t.image=im;t.extension='REPEAT';t.interpolation='Linear';l.new(uv.outputs['UV'],t.inputs['Vector']);tx[k]=t
  normal=n.new('ShaderNodeNormalMap');normal.space='TANGENT';normal.uv_map='ScanMetricPBR';normal.inputs['Strength'].default_value=sr[label]['normal_strength'];l.new(tx['nor_gl'].outputs['Color'],normal.inputs['Color']);l.new(normal.outputs[0],bs.inputs['Normal']);rawrough=tx['rough'].outputs['Color'];rawcol=tx['diff'].outputs['Color'];metal=0.
  if label==RAW['RUST']:
   info=SIG_STEEL.get(signature_role,{'base':recipe['steel_rgb'],'metal':.43,'rough':.58,'raw_base_weight':.46,'tint':(.85,.83,.77),'sat':.55})
   donor=hue(n,l,rawcol,info['sat'],.87);donor=tint(n,l,donor,info['tint']);a0=info['raw_base_weight'];a=a0
   if zones:a=scalar(n,l,'MINIMUM',.82,scalar(n,l,'ADD',a0,scalar(n,l,'MULTIPLY',.62,gain_union(n,l,ss,zones))))
   # Same material coating blend controls raw color/rough/metal. No rusty blanket across generalized steel family.
   col=mix(n,l,(*info['base'],1.),donor,a);rough=scalar(n,l,'ADD',info['rough'],scalar(n,l,'MULTIPLY',a,scalar(n,l,'SUBTRACT',rawrough,info['rough'])));metal=scalar(n,l,'ADD',info['metal'],scalar(n,l,'MULTIPLY',a,scalar(n,l,'SUBTRACT',tx['metal'].outputs['Color'],info['metal'])))
   l.new(metal,bs.inputs['Metallic']);col,rough=apply_fields(n,l,bs,col,rough,ss,weather,zones)
  elif label==RAW['AS']:
   col=rawcol;rough=rawrough;assert not weather and not zones;bs.inputs['Metallic'].default_value=0.
  else:
   role=recipe['role'];colour=SIG_CAST[signature_role]if signature_role else recipe['tint_linear'];sat=.47 if role=='C2' else .62 if role=='D'else .52;value=.87 if role=='C2'else .94 if role=='D'else .88
   col=tint(n,l,hue(n,l,rawcol,sat,value),colour);rough=rawrough;bs.inputs['Metallic'].default_value=0.;col,rough=apply_fields(n,l,bs,col,rough,ss,weather,zones,True)
  l.new(col,bs.inputs['Base Color']);l.new(rough,bs.inputs['Roughness']);bs.inputs['Emission Strength'].default_value=0.
  return mat
 def procmat(label,key,rgb,weather,zones,sig=None):
  if label is None:
   assert sig=='dead_lamp_lens';mat=bpy.data.materials.new(safe_name(key));mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Base Color'].default_value=(.37,.32,.20,1.);bs.inputs['Metallic'].default_value=0.;bs.inputs['Roughness'].default_value=.49;bs.inputs['Emission Strength'].default_value=0.;bs.inputs['Transmission Weight'].default_value=.08;assert not weather and not zones;return mat
  old=bpy.data.materials[label];assert not any(q.type=='TEX_IMAGE'for q in old.node_tree.nodes),label
  mat=old.copy();mat.name=safe_name(key);assert mat.name==safe_name(key) and mat.node_tree!=old.node_tree
  n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n['Principled BSDF'];assert bs.inputs['Base Color'].is_linked;col=bs.inputs['Base Color'].links[0].from_socket;rough=bs.inputs['Roughness'].links[0].from_socket if bs.inputs['Roughness'].is_linked else float(bs.inputs['Roughness'].default_value)
  l.remove(bs.inputs['Base Color'].links[0]);col=tint(n,l,col,rgb);ss=coords(n,l)
  if zones and sig=='tank_coating':
   # Curved tank uses authored shape-aware procedural exposed oxide at collars/drain only, no tangent image chart.
   a=gain_union(n,l,ss,zones);col=mix(n,l,col,(.19,.14,.095,1.),a);rough=clamp01(n,l,scalar(n,l,'ADD',rough,scalar(n,l,'MULTIPLY',a,.14)));zones=[]
  if weather or zones:col,rough=apply_fields(n,l,bs,col,rough,ss,weather,zones)
  l.new(col,bs.inputs['Base Color'])
  if hasattr(rough,'node'):
   if bs.inputs['Roughness'].is_linked:l.remove(bs.inputs['Roughness'].links[0]);l.new(rough,bs.inputs['Roughness'])
   else:l.new(rough,bs.inputs['Roughness'])
  else:bs.inputs['Roughness'].default_value=rough
  assert not bs.inputs['Emission Strength'].is_linked;bs.inputs['Emission Strength'].default_value=0.;assert not any(x.type=='TEX_IMAGE'for x in n);return mat
 materials={};pool={};evidence=[]
 def record(k,mat,role,signature=None):
  row={'name':str(k),'role':role}
  if signature:row.update(signature_material_key=k,signature_source_scan_role=signature['source_scan_role'] if 'source_scan_role'in signature else ('scuffed_cement'if signature['exact_raw_material']==RAW['C2']else'rusty_metal_04'if signature['exact_raw_material']==RAW['RUST']else None))
  return gmod.verify_material(row,mat)
 # Mandatory default keys for all generic roles; owner-specific palette mapping may override on source chunks only.
 for role,label in {**RAW,**PROC}.items():
  if role in RAW:recipe={'role':role,'tint_linear':FAMILY['neutral service'].get(role,(1.,1.,1.)),'steel_rgb':FAMILY['neutral service']['steel_rgb']};mat=rawmat(label,'default '+role,recipe,[],[],None)
  else:mat=procmat(label,'default '+role,FAMILY['neutral service'].get(role.removesuffix('_CURVE'),(1.,1.,1.)),[],[])
  materials[role]=mat;evidence.append({'key':role,'binding':record(role,mat,role)})
 for r in plan['owner_role_assignments']:
  role=r['role'];owner=r['owner'];fam=r['family'];weather=r['weather_fields'];label=r['source_material'];key=(owner,role);pk=(owner if weather else fam,role);base_role=role.removesuffix('_CURVE')
  if role=='AS'and not weather:materials[key]=materials[role];continue
  if pk not in pool:
   k='owner '+pk[0]+' '+role
   pool[pk]=rawmat(label,k,r,weather,[],None)if role in RAW else procmat(label,k,r['tint_linear'],weather,[])
  mat=pool[pk];materials[key]=mat;evidence.append({'key':list(key),'family':fam,'measured_weather_fields':len(weather),'binding':record(key,mat,role)})
 for r in plan['signature_material_part_ids']:
  key=r['part_id'];sr0=r['source_role'];label=r['exact_raw_material'];zones=r['localized_world_axis_zones'];recipe={'role':'C2'if label==RAW['C2']else'RUST','tint_linear':SIG_CAST.get(sr0,(1.,1.,1.)),'steel_rgb':(.16,.18,.17)}
  if label:mat=rawmat(label,key,recipe,[],zones,sr0)
  else:
   ti={'tank_coating':(.86,.88,.82),'old_steel':(.88,.89,.86),'rust_edge':(.86,.80,.74),'galvanized':(1.12,1.12,1.08),'rubber':(.85,.85,.84),'dark_inside':(.76,.76,.76),'dead_lamp_lens':(1.,1.,1.)}[sr0];mat=procmat(SIG_PROC[sr0],key,ti,[],zones,sr0)
  materials[key]=mat;evidence.append({'key':key,'signature_source_role':sr0,'world_zones':len(zones),'binding':record(key,mat,sr0,r)})
 assert set(scene.objects.keys())==objs and scene.camera==camera and scene.world==world and lights=={o.name:(tuple(tuple(r)for r in o.matrix_world),o.data.energy,tuple(o.data.color))for o in scene.objects if o.type=='LIGHT'}
 assert set(old_names)<=set(m.name for m in bpy.data.materials);assert all(v.name not in old_names for v in materials.values());assert set(RAW)|set(PROC)<=set(materials)
 return materials,{'state':'ACTUAL_R4_MATERIAL_BINDER_ONLY_NOT_NATIVE_NOT_ART','source_plan_sha256':hashlib.sha256(json.dumps(plan,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'exact_raw_source_role_evidence':rawrec,'actual_material_mapping_count':len(materials),'unique_new_materials':len(set(x.name for x in materials.values())),'actual_bindings':evidence,'source_roles_preserved':True,'no_original_material_or_light_mutation':True,'scope':'Actual shader nodes/source image roles only; actual emitted geometry UV and complete retained scene/visual proof must be separate caller gates.'}
if __name__=='__main__':print(json.dumps(source_plan(),indent=2,sort_keys=True))
