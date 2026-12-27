"""Scoped exact old Far shader graph copy and C/R interposition; no top-level mutation."""
import bpy,json,hashlib,numpy as np
from r4_material_install import Graph,verify_declared_graph
from rna_signatures import graph_snapshot,stable_value
from compare_snapshots import prove_material_graph_interposition

def need(a,m):
 if not a:raise RuntimeError(str(m))
class FarGraph(Graph):
 def node(self,kind,name,**props):
  name='FarMatR1_'+name;need(self.nodes.get(name)is None,'node name collision '+name);n=self.nodes.new(kind);n.name=name;n.label=name;n.select=False
  for k,v in props.items():setattr(n,k,v)
  self.created[name]={'kind':kind,'properties':props};return n
 def setting(self,n,sock,val):
  sock.default_value=val;actual=stable_value(sock.default_value);wanted=stable_value(val)
  if isinstance(wanted,list):want=np.asarray(wanted,dtype='<f4').astype(float).tolist()
  elif type(wanted) is float:want=float(np.float32(wanted))
  else:want=wanted
  need(actual==want,('actual F32 socket default exact',n.name,sock.identifier,actual,want));self.settings.append({'node':n.name,'socket':sock.identifier,'value':actual})
 def smooth(self,name,a,b,v):
  t=self.clamp(name+'_unit',self.math(name+'_normalize','DIVIDE',self.math(name+'_distance','SUBTRACT',v,a),float(b-a)),0.,1.)
  return self.math(name+'_cubic','MULTIPLY',self.math(name+'_square','MULTIPLY',t,t),self.math(name+'_inv','SUBTRACT',3.,self.math(name+'_twice','MULTIPLY',2.,t)))
 def gauss(self,name,x):return self.math(name+'_exp','POWER',float(np.e),self.math(name+'_neg','MULTIPLY',-1.,self.math(name+'_squared','MULTIPLY',x,x)))

def recipe_key(row):return hashlib.sha256(json.dumps([row['old_role'],row['recipe'],row['parameters']],sort_keys=True,separators=(',',':')).encode()).hexdigest()[:16]
def clone_name(row):return 'FarMatR1_'+row['old_role']+'_'+recipe_key(row)
def build_clone(old,row):
 name=clone_name(row);need(bpy.data.materials.get(name)is None,'clone already exists');orig=graph_snapshot(old);m=old.copy();m.name=name;need(graph_snapshot(m)==orig,'initial copy exact graph');b=FarGraph(m);bs=[n for n in b.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'];need(len(bs)==1,'one exact opaque principled');bs=bs[0];c=bs.inputs['Base Color'];r=bs.inputs['Roughness'];need(len(c.links)==len(r.links)==1 and bs.inputs['Emission Strength'].default_value==0,'old exact linked C/R/no emission');C=c.links[0].from_socket;R=r.links[0].from_socket;b.links.remove(c.links[0]);b.links.remove(r.links[0]);p=row['parameters'];kind=row['recipe'];q=None
 def pos():
  ge=b.node('ShaderNodeNewGeometry','ActualWorldGeometry');se=b.node('ShaderNodeSeparateXYZ','ActualWorldXYZ');b.wire(ge.outputs['Position'],se.inputs[0]);return se.outputs
 def fmul(n,a,s):return b.math(n,'MULTIPLY',a,s)
 def add(n,a,c):return b.math(n,'ADD',a,c)
 def sub(n,a,c):return b.math(n,'SUBTRACT',a,c)
 def inv(n,a):return sub(n,1.,a)
 def col(n,a,v):return b.multiply_color(n,a,(*v,1.))
 def roughdelta(n,rr,d):return b.clamp(n,add(n+'_add',rr,d),.05,.98)
 if kind=='old_structural_concrete_family':
  C=col('OldStructuralTint',C,p['color_multiplier']);R=roughdelta('OldStructuralRoughness',R,p['roughness_delta'])
 elif kind=='old_panel_ground_capillary_and_actual_slab_joint_weather':
  xyz=pos();u=xyz['X' if p['horizontal_axis']==0 else 'Y'];z=xyz['Z'];d=sub('HeightAboveFoundation',z,p['base_z']);g=sub('HeightBelowSlabJoint',p['top_z'],z);e=b.gauss('CornerMoisture',b.math('CornerDistanceScale','DIVIDE',sub('CornerDistance',u,p['corner_u']),.34));height=add('CapillaryHeight',.40,fmul('CornerLift',e,.12));# H varies with horizontal distance; evaluate smoothstep with dynamic endpoints using normalized t directly.
  t=b.clamp('GroundTransition',b.math('GroundTransitionNorm','DIVIDE',sub('GroundDistFromLower',d,sub('GroundLower',height,.12)),.22),0.,1.);sm=fmul('GroundSmoothCubic',fmul('GroundSquared',t,t),sub('GroundCubicFactor',3.,fmul('GroundTwice',t,2.)));wd=fmul('GroundDirtWeight',inv('GroundInverse',sm),.78)
  salt=fmul('SaltWeight',b.gauss('SaltBoundary',b.math('SaltNorm','DIVIDE',sub('SaltHeightDelta',d,height),.055)),.18)
  a=0.
  for i,j in enumerate(p['source_true_internal_cap_joint_u']):
   width=add(f'JointWidth{i}',.085,fmul(f'JointWidthSpread{i}',b.clamp(f'JointWidthClamp{i}',b.math(f'JointDepthNormalize{i}','DIVIDE',g,.72),0.,1.),.05));w=b.gauss(f'JointGaussian{i}',b.math(f'JointDistanceNormalized{i}','DIVIDE',sub(f'JointDistance{i}',u,j),width));a=b.math(f'JointUnion{i}','MAXIMUM',a,w)
  wj=fmul('JointWeight',fmul('JointTaper',a,inv('JointInverse',b.smooth('JointFalloff',.48,.92,g))),.65)
  C=col('OldPanelTint',C,p['base_tint_multiplier']);C=b.mix('ApplyGroundStaining',wd,C,col('GroundStainTarget',C,(.57,.66,.59)));R=b.scalar_mix('ApplyGroundRoughness',fmul('GroundRoughWeight',wd,.55),R,b.clamp('DampRoughTarget',sub('DampRoughDelta',R,.10),.35,.95))
  sc=b.node('ShaderNodeMixRGB','SaltTintBounded',blend_type='MULTIPLY',use_clamp=True);b.assign(sc,sc.inputs[0],1.);b.assign(sc,sc.inputs[1],C);b.assign(sc,sc.inputs[2],(1.18,1.20,1.19,1.));C=b.mix('ApplyDryMineralEdge',salt,C,sc.outputs[0]);R=b.scalar_mix('MineralRoughness',salt,R,b.math('MineralTarget','MINIMUM',add('MineralDelta',R,.05),.98));C=b.mix('ApplyActualSlabJointStain',wj,C,col('JointStainTarget',C,(.59,.65,.62)));R=b.scalar_mix('SlabJointRoughness',wj,R,b.math('JointRoughMax','MINIMUM',add('JointRoughDelta',R,.035),.98))
 elif kind=='sheltered_doorhead_dust_under_actual_hood':
  xyz=pos();y=xyz['Y'];z=xyz['Z'];a,b0=p['u_overlap'];h=p['hood_lower_z'];dz=sub('BelowHood',h,z);w=fmul('HoodWidthFalloff',b.smooth('HoodStart',a,a+.12,y),inv('HoodEndInverse',b.smooth('HoodEnd',b0-.12,b0,y)));w=fmul('HoodVerticalFalloff',w,inv('HoodBottomInverse',b.smooth('HoodBottom',.18,.62,dz)));w=fmul('HoodOnlyBelow',w,b.math('HoodBelowGate','GREATER_THAN',dz,-1e-7));w=fmul('HoodStrength',w,.60);C=col('OldDoorheadTint',C,p['old_frame_color_multiplier']);C=b.mix('ShelteredDust',w,C,col('ShelteredDustTarget',C,(.61,.67,.63)));R=b.scalar_mix('ShelteredRoughness',fmul('HoodRoughWeight',w,.55),R,b.math('HoodRoughMax','MINIMUM',add('HoodRoughDelta',R,.10),.98))
 elif kind=='salvaged_metal_louver_two_courses':
  xyz=pos();z=xyz['Z'];d=sub('AboveLouverLowerLip',z,p['z_bounds'][0]);w=fmul('LouverOxideWeight',inv('LouverEdgeInverse',b.smooth('LouverEdge',.008,.035,d)),.40);C=col('SalvagedLouverTint',C,p['base_tint_multiplier']);R=b.clamp('SalvagedLouverRough',add('SalvagedRoughDelta',R,p['roughness_delta']),.25,.95);C=b.mix('LouverOxide',w,C,col('LouverOxideTarget',C,(.76,.62,.53)))
 else:raise RuntimeError('unknown recipe '+kind)
 b.wire(C,c);b.wire(R,r)
 for n,v in orig['nodes'].items():m.node_tree.nodes[n].select=old.node_tree.nodes[n].select
 con=b.contract();g=graph_snapshot(m);proof=prove_material_graph_interposition(orig,g,bs.name,['Base Color','Roughness'],list(con['created']));check=verify_declared_graph(m,con);need(graph_snapshot(old)==orig,'original material graph mutated');return m,{'old_material':old.name,'old_graph':orig,'new_graph':g,'new_graph_contract':con,'actual_declared_graph':check,'old_graph_interposition':proof,'source_recipe':kind,'source_parameters':p,'recipe_key':recipe_key(row)}
