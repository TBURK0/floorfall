from pathlib import Path
import ast
p=Path(r'C:\Users\thoma\outside-the-wall\blender\dot_queue_out\bld_hospital_polish\candidate_wardline_authored_frontage_r4_exact')
f=p/'export_wardline_final.py';s=f.read_text()
s=s.replace("  # Reuse unchanged source if actual complete color chain is identity", """  if sock in ('Roughness','Metallic') and float(np.ptp(a))<1e-6:
   scalar=float(a.flat[0]);nt.links.remove(lk);inp.default_value=scalar;math_receipt.append({'material':mat.name,'channel':sock,'recipe':recipe,'source_sha256':h,'uniform':scalar,'binding':'exact scalar proof, no redundant uniform texture'});continue
  # Reuse unchanged source if actual complete color chain is identity""")
s=s.replace("if im.filepath and Path(bpy.path.abspath(im.filepath)).parent==P:im.filepath=str(P/Path(im.filepath).name)","if im.filepath and Path(bpy.path.abspath(im.filepath)).parent==P:im.filepath='//'+Path(im.filepath).name")
s=s.replace("key=(h,sock,json.dumps(recipe,sort_keys=True));tag=", "key=(sock,tuple(im.size),hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest());tag=")
s=s.replace("if key in made:di=made[key]","if key in made:di=made[key];nm=Path(di.filepath).name")
s=s.replace("math_receipt=[];binding_channels={}","math_receipt=[];binding_channels={};binding_constants={}")
s=s.replace("  d={}\n for ch", "  d={}\n for ch") if False else s
s=s.replace(" d={}\n for ch", " d={};c={}\n for ch")
s=s.replace("  if not inp.is_linked:continue\n  n=inp.links[0].from_node", "  if not inp.is_linked:\n   if ch!='Normal':c[ch]=const(inp)\n   continue\n  n=inp.links[0].from_node")
s=s.replace(" binding_channels[mat.name]=d"," binding_channels[mat.name]=d;binding_constants[mat.name]=c")
s=s.replace("manifest['actual_material_channel_bindings']=binding_channels;", "manifest['actual_material_channel_bindings']=binding_channels;manifest['actual_material_channel_constants']=binding_constants;")
ast.parse(s);f.write_text(s,encoding='utf8')

