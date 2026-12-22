from pathlib import Path
import ast
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
z=(p/'zero_face_review.py').read_text()
z=z[:z.index("o=P/'zero_face_eevee'")]
z=z.replace('--zero-face-review','--exact-hospital-export')
z=z.replace("P/'ZERO_FACE_SEATING_PREFLIGHT.json'","P/'EXPORT_SEATING_PREFLIGHT.json'").replace("P/'ZERO_FACE_LOD_PREFLIGHT.json'","P/'EXPORT_LOD_PREFLIGHT.json'").replace("P/'ZERO_FACE_REPAIR_RECEIPT.json'","P/'EXPORT_REPAIR_RECEIPT.json'")
z+="\nassert counts==json.loads((P/'ZERO_FACE_LOD_PREFLIGHT.json').read_text())['counts'], 'geometry changed after independent visual gate'\n"
exp=(p/'export_wardline_exact.py').read_text(encoding='utf-8-sig')
part=exp[exp.index('prod_mats='):exp.index('# Evaluate all exact meshes')]
part=part.replace("source_pins=json.loads((P/'SOURCE_PINS.json').read_bytes());","")
# Exact chain derivatives replace old branch-by-branch loop to avoid unsupported nested graph.
a=part.index('# Bake actual linked calibration');b=part.index('# Only images genuinely',a)
part=part[:a]+'''# Exact source constants and affine/color operation chains, with actual alpha proof.
def const(i):
 v=i.default_value
 return tuple(v) if hasattr(v,'__len__') else float(v)
def eval_link(lk,mat):
 n=lk.from_node;t=n.type
 if t=='TEX_IMAGE':
  assert n.image
  buf=np.empty(len(n.image.pixels),np.float32);n.image.pixels.foreach_get(buf);a=buf.reshape(-1,4)
  return n.image,(a[:,3:4].copy() if lk.from_socket.name=='Alpha' else a[:,:3].copy()),[n.image.name,lk.from_socket.name]
 if t in ('SEPARATE_COLOR','SEPRGB'):
  im,a,r=eval_link(n.inputs[0].links[0],mat);ch={'R':0,'Red':0,'G':1,'Green':1,'B':2,'Blue':2}[lk.from_socket.name];return im,a[:,ch:ch+1],r+[('channel',ch)]
 if t=='MATH':
  ins=n.inputs[:2];a0=[i for i in range(2) if ins[i].is_linked];assert len(a0)==1,(mat.name,t,n.operation,a0);i=a0[0];im,a,r=eval_link(ins[i].links[0],mat);v=const(ins[1-i])
  if n.operation=='MULTIPLY':a=a*v
  elif n.operation=='GREATER_THAN':a=(a>v if i==0 else v>a).astype(np.float32)
  elif n.operation=='LESS_THAN':a=(a<v if i==0 else v<a).astype(np.float32)
  elif n.operation=='ADD':a=a+v
  elif n.operation=='SUBTRACT':a=a-v if i==0 else v-a
  elif n.operation=='COMPARE':a=(np.abs(a-v)<=float(n.inputs[2].default_value)).astype(np.float32)
  elif n.operation=='MINIMUM':a=np.minimum(a,v)
  elif n.operation=='MAXIMUM':a=np.maximum(a,v)
  else:raise RuntimeError((mat.name,n.operation,'unhandled actual math'))
  return im,a,r+[(n.operation,i,v)]
 if t=='MIX_RGB':
  assert n.blend_type=='MULTIPLY' and not n.inputs[0].is_linked and not n.inputs[2].is_linked
  im,a,r=eval_link(n.inputs[1].links[0],mat);f=const(n.inputs[0]);v=np.array(const(n.inputs[2])[:3],np.float32);return im,a*((1-f)+f*v),r+[('mixrgb_multiply',f,v.tolist())]
 if t=='MIX':
  assert n.blend_type=='MULTIPLY' and n.data_type=='RGBA'
  aa=next(i for i in n.inputs if i.enabled and i.name=='A');bb=next(i for i in n.inputs if i.enabled and i.name=='B');ff=next(i for i in n.inputs if i.enabled and i.name=='Factor');assert aa.is_linked and not ff.is_linked
  im,a,r=eval_link(aa.links[0],mat);f=const(ff)
  if bb.is_linked:
   vc=bb.links[0].from_node;assert vc.type=='VERTEX_COLOR',(mat.name,vc.type)
   vals=[]
   for rr,o in prod:
    if mat not in list(o.data.materials):continue
    attr=o.data.color_attributes.get(vc.layer_name) or o.data.color_attributes.active_color;assert attr is not None,(o.name,vc.layer_name)
    vals.extend(tuple(d.color)[:3] for d in attr.data)
   arr=np.array(vals);assert len(arr) and np.max(np.ptp(arr,axis=0))<1e-5,('nonuniform actual vertex color',mat.name,np.min(arr,axis=0),np.max(arr,axis=0))
   v=arr[0];r+=[('uniform_vertex_color',vc.layer_name,v.tolist(),len(arr))]
  else:v=np.array(const(bb)[:3],np.float32)
  return im,a*((1-f)+f*v),r+[('mix_multiply',f,v.tolist())]
 if t=='HUE_SAT':
  assert all(not n.inputs[x].is_linked for x in ('Hue','Saturation','Value','Fac'));h,sa,v,f=[const(n.inputs[x]) for x in ('Hue','Saturation','Value','Fac')];assert abs(h-.5)<1e-6
  im,a,r=eval_link(n.inputs['Color'].links[0],mat);mx=np.max(a,axis=1,keepdims=True);out=(a*sa+mx*(1-sa))*v;return im,(1-f)*a+f*out,r+[('hsv_saturation_value',sa,v,f)]
 raise RuntimeError((mat.name,t,'unsupported actual source graph'))
math_receipt=[];binding_channels={}
for mat in sorted(prod_mats,key=lambda m:m.name):
 if not mat.use_nodes:continue
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 if bs is None:continue
 for sock in ('Base Color','Roughness','Metallic','Alpha'):
  inp=bs.inputs[sock]
  if not inp.is_linked:continue
  lk=inp.links[0]
  if lk.from_node.type=='TEX_IMAGE' and sock!='Alpha':continue
  im,a,recipe=eval_link(lk,mat);pp,raw,h=payload(im);a=np.clip(a,0,1)
  if sock=='Alpha':
   # JPEG sources are opaque; actual decoded alpha and mask graph must evaluate a proven uniform scalar.
   assert float(np.ptp(a))<1e-6,(mat.name,'nonuniform alpha needs actual separate mask',float(np.ptp(a)))
   scalar=float(a.flat[0]);nt.links.remove(lk);inp.default_value=scalar;math_receipt.append({'material':mat.name,'channel':sock,'recipe':recipe,'source_sha256':h,'uniform':scalar,'binding':'constant proof, no albedo steal'});continue
  # Reuse unchanged source if actual complete color chain is identity (white vertex color).
  buf=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(buf);orig=buf.reshape(-1,4)
  if sock=='Base Color' and a.shape[1]==3 and np.max(np.abs(a-orig[:,:3]))<1e-6:
   di=im;nm=pp.name
  else:
   key=(h,sock,json.dumps(recipe,sort_keys=True));tag=hashlib.sha256(str(key).encode()).hexdigest()[:14];nm='ward_'+sock.lower().replace(' ','_')+'_'+tag+'.png'
   if key in made:di=made[key]
   else:
    w,hh=im.size;rgba=np.ones((w*hh,4),np.float32);rgba[:,:3]=a if a.shape[1]==3 else np.repeat(a,3,axis=1)
    if sock=='Base Color':rgba[:,3]=orig[:,3]
    di=bpy.data.images.new(nm,width=w,height=hh,alpha=sock=='Base Color');di.colorspace_settings.name=im.colorspace_settings.name if sock=='Base Color' else 'Non-Color';di.pixels.foreach_set(rgba.ravel());di.update();f=P/nm;assert not f.exists();di.filepath_raw=str(f);di.file_format='PNG';di.save()
    # Actual saved decoder proof; non-color quantization under 1/255, color-managed allowance limited.
    chk=bpy.data.images.load(str(f),check_existing=False);chk.colorspace_settings.name=di.colorspace_settings.name;nb=np.empty(len(chk.pixels),np.float32);chk.pixels.foreach_get(nb);err=float(np.quantile(np.abs(nb.reshape(-1,4)[:,:3]-rgba[:,:3]),.99));assert err<.032,(mat.name,sock,err)
    maps[nm]={'sha256':H(f),'bytes':f.stat().st_size,'dimensions':[w,hh],'kind':'exact_graph_math','source':str(pp),'source_sha256':h,'recipe':recipe,'decode_p99':err};hashnames[maps[nm]['sha256']]=nm;made[key]=di
  q=nt.nodes.new('ShaderNodeTexImage');q.image=di;nt.links.new(q.outputs['Color'],inp);math_receipt.append({'material':mat.name,'channel':sock,'recipe':recipe,'source_sha256':h,'local_name':nm})
(P/'SHADER_MATH.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')
''' +part[b:]
# Ensure only attached actual production nodes count. Image names point candidate as absolute during export.
# Add explicit channel receipts after local copies.
part+='''\nfor mat in sorted(prod_mats,key=lambda m:m.name):
 if not mat.use_nodes:continue
 bs=mat.node_tree.nodes.get('Principled BSDF')
 if bs is None:continue
 d={}
 for ch in ('Base Color','Roughness','Metallic','Normal','Alpha'):
  inp=bs.inputs[ch]
  if not inp.is_linked:continue
  n=inp.links[0].from_node
  if ch=='Normal':assert n.type=='NORMAL_MAP';n=n.inputs['Color'].links[0].from_node
  assert n.type=='TEX_IMAGE' and n.image,(mat.name,ch,n.type)
  f=Path(n.image.filepath);assert f.parent==P and f.name in maps
  d[ch]=f.name
 binding_channels[mat.name]=d
'''
# Keep previous measured triangles unchanged, no further repair/decimation.
z+="\n@lru_cache(None)\ndef H(p):return hashlib.sha256(p.read_bytes()).hexdigest()\n"+part
z+='''\nrows={}
for i,(r,o) in enumerate(prod):
 old=o.name;ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 for mo in list(o.modifiers):o.modifiers.remove(mo)
 o.data=me;me.calc_loop_triangles();n=len(me.loop_triangles);assert n==counts[old] and 0<n<17000
 o['ff_role']=r;o['ff_name']=old;o['ff_index']=i
 o.name=old if old.startswith(('Lantern_','Blade_','Sign_')) else 'E%05d_%s'%(i,old[:47]);rows[o.name]={'role':r,'original_name':old,'triangles':n}
for im in bpy.data.images:
 if im.filepath and Path(bpy.path.abspath(im.filepath)).parent==P:im.filepath=str(P/Path(im.filepath).name)
manifest=g['manifest_draft'];manifest['status']='Exact production candidate, independent fresh reimport pending';manifest['mesh_audit']=rows;manifest['production_bound_files']=sorted(prod_files);manifest['source_texture_records']=maps;manifest['actual_material_channel_bindings']=binding_channels;manifest['actual_material_bindings']={k:sorted(v) for k,v in binding.items()};manifest['donor_seating_preflight']=settle;manifest['source_uv_triangle_repairs']=repaired;manifest['total_triangles']=sum(counts.values());manifest['source_pin_count']=len(source_pins);manifest['source_math_receipt_sha256']=H(P/'SHADER_MATH.json');manifest['geometry_preflight_sha256']=H(P/'ZERO_FACE_LOD_PREFLIGHT.json');manifest['source_only_nonbound_maps']='Pinned raw donor inputs and detached glTF AO helper nodes remain provenance, not claimed actual PBR bindings.'
# Native standalone and two separately selected exact FBX meshes.
bpy.ops.wm.save_as_mainfile(filepath=str(P/'wardline_polish_native.blend'),compress=True,relative_remap=False)
for role in ('shell','interior'):
 for o in s.objects:o.select_set(False)
 oo=[o for r,o in prod if (r.startswith('s_') or r=='base_shell')==(role=='shell')];assert oo
 for o in oo:o.select_set(True)
 bpy.context.view_layer.objects.active=oo[0]
 bpy.ops.export_scene.fbx(filepath=str(P/('wardline_polish_'+role+'.fbx')),use_selection=True,object_types={'MESH'},use_custom_props=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False,use_mesh_modifiers=False)
manifest['native_sha256']=H(P/'wardline_polish_native.blend')
manifest['shell_fbx_sha256']=H(P/'wardline_polish_shell.fbx');manifest['interior_fbx_sha256']=H(P/'wardline_polish_interior.fbx')
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print('WARDLINE_EXACT',len(rows),manifest['total_triangles'],max(counts.values()),len(prod_files),len(binding_channels),flush=True)
'''
ast.parse(z);f=p/'export_wardline_final.py';assert not f.exists();f.write_text(z,encoding='utf8')

