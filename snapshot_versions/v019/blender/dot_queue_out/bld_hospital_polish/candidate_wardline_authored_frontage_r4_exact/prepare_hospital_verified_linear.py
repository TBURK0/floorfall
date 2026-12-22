from pathlib import Path
import ast,hashlib,json,numpy as np,colorsys
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
old=p/'export_wardline_normalized.py';s=old.read_text()
s=s.replace('--hospital-exact-normalized','--hospital-exact-verified-linear')
s=s.replace("P/'NORMALIZED_EXPORT_SEATING_PREFLIGHT.json'","P/'LINEAR_EXPORT_SEATING_PREFLIGHT.json'").replace("P/'NORMALIZED_EXPORT_LOD_PREFLIGHT.json'","P/'LINEAR_EXPORT_LOD_PREFLIGHT.json'").replace("P/'NORMALIZED_EXPORT_REPAIR_RECEIPT.json'","P/'LINEAR_EXPORT_REPAIR_RECEIPT.json'").replace("P/'PLAIN_UNTEXTURED_NORMAL_RECEIPT.json'","P/'LINEAR_PLAIN_UNTEXTURED_NORMAL_RECEIPT.json'")
s=s.replace("def eval_link(lk,mat):","def eval_link(lk,mat,linear=False):")
s=s.replace("return n.image,(a[:,3:4].copy() if lk.from_socket.name=='Alpha' else a[:,:3].copy()),[n.image.name,lk.from_socket.name]", """rgb=a[:,:3].copy()
  if linear and lk.from_socket.name!='Alpha':
   assert n.image.colorspace_settings.name=='sRGB',(mat.name,n.image.name,n.image.colorspace_settings.name)
   rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
  return n.image,(a[:,3:4].copy() if lk.from_socket.name=='Alpha' else rgb),[n.image.name,lk.from_socket.name]""")
for x in ("n.inputs[0].links[0]","ins[i].links[0]","n.inputs[1].links[0]","aa.links[0]","n.inputs['Color'].links[0]"):
 s=s.replace("eval_link("+x+",mat)","eval_link("+x+",mat,linear)")
s=s.replace("im,a,recipe=eval_link(lk,mat);pp,raw,h=payload(im);a=np.clip(a,0,1)","im,a,recipe=eval_link(lk,mat,sock=='Base Color');pp,raw,h=payload(im);a=np.clip(a,0,1)")
s=s.replace("math_receipt=[];binding_channels={};binding_constants={}","""def srgb_encode(a):return np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
def srgb_decode(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
math_receipt=[];binding_channels={};binding_constants={}""")
a=s.index("  # Reuse unchanged source if actual complete color chain is identity");b=s.index("  q=nt.nodes.new('ShaderNodeTexImage')",a)
s=s[:a]+'''  # Blender byte-image pixel samples are encoded sRGB. Perform actual shader operations in scene linear.
  buf=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(buf);orig=buf.reshape(-1,4)
  if sock=='Base Color':
   expected=srgb_encode(a);original_linear=srgb_decode(orig[:,:3]);identity=np.max(np.abs(a-original_linear))<1e-6
   if mat.name=='WetAsphalt':
    w,h0=im.size;ix=(h0-1-100)*w+100;assert np.max(np.abs(orig[ix,:3]-np.array([79,77,69])/255))<=2/255
    assert np.max(np.abs(np.rint(expected[ix,:3]*255)-np.array([37,39,32])))<=2,('known actual linear tint',expected[ix,:3])
   if identity:di=im;nm=pp.name
   else:
    key=('linear_srgb_color',tuple(im.size),hashlib.sha256(np.ascontiguousarray(expected).tobytes()).hexdigest());tag=hashlib.sha256(str(key).encode()).hexdigest()[:14];nm='ward_linear_base_color_'+tag+'.png'
    if key in made:di=made[key];nm=Path(di.filepath).name
    else:
     w,hh=im.size;rgba=np.ones((w*hh,4),np.float32);rgba[:,:3]=expected;rgba[:,3]=orig[:,3];di=bpy.data.images.new(nm,width=w,height=hh,alpha=True);di.colorspace_settings.name='sRGB';di.pixels.foreach_set(rgba.ravel());di.update();f=P/nm;assert not f.exists();di.filepath_raw=str(f);di.file_format='PNG';di.save()
     chk=bpy.data.images.load(str(f),check_existing=False);chk.colorspace_settings.name='sRGB';nb=np.empty(len(chk.pixels),np.float32);chk.pixels.foreach_get(nb);pix=nb.reshape(-1,4);de=np.abs(pix[:,:3]-expected);dl=np.abs(srgb_decode(pix[:,:3])-a)
     assert np.all(np.isfinite(de)) and np.all(np.isfinite(dl)) and float(np.max(de))<.006 and float(np.max(dl))<.013 and np.max(np.abs(pix[:,3]-orig[:,3]))<.006,(mat.name,'scene-linear full-image decoder error',float(np.max(de)),float(np.max(dl)))
     maps[nm]={'sha256':H(f),'bytes':f.stat().st_size,'dimensions':[w,hh],'kind':'scene_linear_color_math','source':str(pp),'source_sha256':h,'recipe':recipe,'decoded_encoded_p99':float(np.quantile(de,.99)),'decoded_scene_linear_p99':float(np.quantile(dl,.99)),'decoded_encoded_max':float(np.max(de)),'decoded_scene_linear_max':float(np.max(dl)),'decoded_scene_linear_rmse':float(np.sqrt(np.mean(dl*dl)))};hashnames[maps[nm]['sha256']]=nm;made[key]=di
  else:
   assert im.colorspace_settings.name=='Non-Color',(mat.name,sock,im.colorspace_settings.name)
   key=(sock,tuple(im.size),hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest());tag=hashlib.sha256(str(key).encode()).hexdigest()[:14];nm='ward_'+sock.lower().replace(' ','_')+'_'+tag+'.png'
   if key in made:di=made[key];nm=Path(di.filepath).name
   else:
    w,hh=im.size;rgba=np.ones((w*hh,4),np.float32);rgba[:,:3]=a if a.shape[1]==3 else np.repeat(a,3,axis=1)
    f=P/nm;assert f.is_file() and nm in prior_files and H(f)==prior_files[nm]['sha256'] and f.stat().st_size==prior_files[nm]['bytes'],('exact prior non-color derivative bytes changed',nm)
    di=bpy.data.images.load(str(f),check_existing=True);di.colorspace_settings.name='Non-Color';assert tuple(di.size)==(w,hh)
    nb=np.empty(len(di.pixels),np.float32);di.pixels.foreach_get(nb);de=np.abs(nb.reshape(-1,4)[:,:3]-rgba[:,:3]);assert float(np.max(de))<.006,(mat.name,sock,float(np.max(de)))
    maps[nm]={'sha256':H(f),'bytes':f.stat().st_size,'dimensions':[w,hh],'kind':'exact_noncolor_graph_math','source':str(pp),'source_sha256':h,'recipe':recipe,'decode_p99':float(np.quantile(de,.99)),'decode_max':float(np.max(de))};hashnames[maps[nm]['sha256']]=nm;made[key]=di
''' +s[b:]
a=s.index('# Normalize JSON representation only.');b=s.index('# Only images genuinely',a)
s=s[:a]+'''# Strict canonical shader recipe values are unchanged, except intentionally new scene-linear output file names.
def canonical_recipe_bytes(rows):return json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
oldfile=P/'SHADER_MATH.json';oldrecipe=json.loads(oldfile.read_text());newrecipe=json.loads(canonical_recipe_bytes(math_receipt));assert len(oldrecipe)==len(newrecipe)
old_sem=[];new_sem=[];name_changes=[]
for old,new in zip(oldrecipe,newrecipe):
 o=dict(old);n=dict(new);assert (o['material'],o['channel'])==(n['material'],n['channel'])
 if o['channel']=='Base Color':
  oldnm=o.pop('local_name',None);newnm=n.pop('local_name',None)
  if oldnm!=newnm:
   assert oldnm in prior_files and H(P/oldnm)==prior_files[oldnm]['sha256'] and newnm.startswith('ward_linear_base_color_')
   name_changes.append({'material':o['material'],'old_historical_encoded':oldnm,'old_sha256':H(P/oldnm),'new_linear':newnm,'new_sha256':H(P/newnm)})
 old_sem.append(o);new_sem.append(n)
oldbytes=canonical_recipe_bytes(old_sem);newbytes=canonical_recipe_bytes(new_sem)
proof={'original_raw_sha256':H(oldfile),'original_semantic_canonical_sha256':hashlib.sha256(oldbytes).hexdigest(),'new_semantic_canonical_sha256':hashlib.sha256(newbytes).hexdigest(),'rows':len(oldrecipe),'strict_graph_value_equality':oldbytes==newbytes,'intentional_new_linear_color_output_names':name_changes}
if oldbytes!=newbytes:proof['differences']=[{'i':i,'old':o,'new':n} for i,(o,n) in enumerate(zip(old_sem,new_sem)) if o!=n]
(P/'LINEAR_SHADER_COMPARISON.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
assert oldbytes==newbytes,('actual graph values changed',proof)
(P/'SHADER_MATH_VERIFIED_LINEAR.json').write_text(json.dumps(math_receipt,indent=2),encoding='utf8')
''' +s[b:]
s=s.replace("manifest['source_graph_normalized_receipt_sha256']=H(P/'NORMALIZED_SHADER_COMPARISON.json')","manifest['source_graph_normalized_receipt_sha256']=H(P/'LINEAR_SHADER_COMPARISON.json')")
s=s.replace("manifest['source_math_receipt_sha256']=H(P/'SHADER_MATH.json')","manifest['source_math_receipt_sha256']=H(P/'SHADER_MATH_VERIFIED_LINEAR.json');manifest['historical_wrong_encoded_albedo_receipt_sha256']=H(P/'SHADER_MATH.json')")
s=s.replace("manifest['source_only_nonbound_maps']='Pinned raw donor inputs and detached glTF AO helper nodes remain provenance, not claimed actual PBR bindings.'","manifest['source_only_nonbound_maps']='Pinned raw donor inputs, detached glTF AO helpers and historical incorrect encoded-space tint PNGs are retained as provenance, not claimed production PBR bindings.'")
assert 'scene_linear_color_math' in s and 'strict_graph_value_equality' in s
ast.parse(s);f=p/'export_wardline_verified_linear.py';assert not f.exists();f.write_text(s,encoding='utf8')
def dec(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def enc(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
src=np.array([79,77,69])/255;tint=np.array([.24,.27,.245]);rgb=np.rint(enc(dec(src)*tint)*255).astype(int);wrong=np.rint(src*tint*255).astype(int);assert wrong.tolist()==[19,21,17]
rng=np.random.default_rng(199);a=rng.random((1000,3));sat=.55;val=.88;ours=(a*sat+np.max(a,axis=1,keepdims=True)*(1-sat))*val;actual=np.array([colorsys.hsv_to_rgb(h,s*sat,v*val) for h,s,v in map(lambda x:colorsys.rgb_to_hsv(*x),a)]);assert np.max(np.abs(ours-actual))<1e-12
previous=json.loads((p/'SHADER_MATH.json').read_text())
project=lambda rows:[{k:v for k,v in row.items() if not (row['channel']=='Base Color' and k=='local_name')} for row in rows]
canonical=lambda rows:json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
sem=canonical(project(previous));test=json.loads(canonical(previous));next(r for r in test if r['channel']=='Base Color')['local_name']='ward_linear_base_color_test.png';assert canonical(project(test))==sem;next(r for r in test if r['channel']=='Base Color')['source_sha256']='mutated';assert canonical(project(test))!=sem
proof={'status':'Source-only, no Blender or asset writes.','source_sha256':H(f),'historical_plan_sha256':H(p/'NORMALIZATION_SOURCE_PLAN.json'),'old_recipe_sha256':H(p/'SHADER_MATH.json'),'semantic_canonical_sha256':hashlib.sha256(sem).hexdigest(),'row_count':len(previous),'new_color_filename_only_may_change':True,'modified_source_hash_rejected':True,'sample_source_rgb':[79,77,69],'old_encoded_rgb':[19,21,17],'correct_linear_srgb_rgb':rgb.tolist(),'old_actual_png_sha256':H(p/'ward_base_color_fb3c7a17734663.png'),'hsv_1000_independent_colorsys_max_error':float(np.max(np.abs(ours-actual))),'noncolor_existing_exact_bytes_required':True}
q=p/'HOSPITAL_SCENE_LINEAR_SOURCE_PLAN.json';q.write_text(json.dumps(proof,indent=2),encoding='utf8');print('SOURCE_SHA',H(f),'PLAN_SHA',H(q),'sample',rgb.tolist())

