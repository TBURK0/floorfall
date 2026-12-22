import bpy, math, random, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
OUT=Path(__file__).resolve().parent
TAU=math.tau
PALS={
 "concrete":((.37,.37,.35),(.24,.24,.21),.82,.02),
 "brick":((.39,.17,.115),(.24,.09,.055),.76,.05),
 "zinc":((.16,.23,.25),(.085,.13,.15),.49,.62),
 "paint":((.19,.095,.12),(.11,.045,.06),.59,.19),
 "ivory":((.49,.38,.25),(.25,.21,.13),.82,.03),
}
SWATCH={"dark":(.014,.020,.027),"iron":(.045,.057,.06),"fence":(.085,.092,.092),"rubber":(.024,.027,.030),
 "teal":(.09,.37,.37),"red":(.62,.11,.082),"gold":(.74,.38,.075),"door":(.20,.12,.15),
 "darkglass":(.022,.055,.07),"warm":(.88,.48,.26),"cool":(.20,.63,.79),"pink":(.84,.16,.32),"white":(.85,.76,.56),"green":(.31,.51,.27)}
LUM={"warm":.55,"cool":.38,"pink":1.4,"white":.9}
M={}
def png(name,a,noncolor):
 p=OUT/"textures"/(name+".png")
 im=bpy.data.images.new(name,width=a.shape[1],height=a.shape[0],alpha=True)
 im.colorspace_settings.name="Non-Color" if noncolor else "sRGB"
 im.pixels.foreach_set(np.ascontiguousarray(a,dtype=np.float32).ravel())
 im.filepath_raw=str(p); im.file_format="PNG"; im.save()
 bpy.data.images.remove(im)
 return p
def textures():
 (OUT/"textures").mkdir(exist_ok=True)
 yy,xx=np.mgrid[0:256,0:256]; x=xx/256; y=yy/256
 for i,(name,(base,grime,rough,metal)) in enumerate(PALS.items()):
  rng=np.random.default_rng(981+i*211)
  noise=rng.normal(0,.09,x.shape)
  broad=np.sin(18*TAU*x+np.sin(2*TAU*y))*np.sin(3*TAU*y)/8
  drips=np.maximum(0,np.cos(19*TAU*x+1.2*np.sin(TAU*y)))**8*(.25+.75*(np.sin(2*TAU*y+6*x)**2))
  damp=np.clip(drips*.67+np.maximum(0,np.sin(5*TAU*x+TAU*y)*np.cos(4*TAU*y))*.28 + noise*.62,0,1)
  panel=(np.abs(np.sin(y*TAU*3))<.055).astype(float)*.34
  weight=np.clip(damp+panel,0,1)[...,None]
  rgb=np.asarray(base)*(1-weight)+np.asarray(grime)*weight+(noise*.17+broad*.18)[...,None]
  ht=noise*.027+broad*.10-panel*.17
  dx=(np.roll(ht,-1,1)-np.roll(ht,1,1))*3
  dy=(np.roll(ht,-1,0)-np.roll(ht,1,0))*3
  n=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1); n/=np.linalg.norm(n,axis=-1)[...,None]
  alpha=np.ones_like(x)[...,None]
  for suffix,data,nc in (("color",rgb,False),("roughness",np.repeat((rough*.89+damp*.20)[...,None],3,axis=-1),True),("normal",n*.5+.5,True)):
   png(name+"_"+suffix,np.concatenate((np.clip(data,0,1),alpha),axis=-1),nc)
def materials():
 for k,c in SWATCH.items():
  m=bpy.data.materials.new(k); m.diffuse_color=(*c,1); m.use_nodes=True
  p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1)
  p.inputs["Roughness"].default_value=.62
  p.inputs["Metallic"].default_value=.56 if k in {"iron","fence"} else .05
  if k in LUM:
   p.inputs["Emission Color"].default_value=(*c,1); p.inputs["Emission Strength"].default_value=LUM[k]
  M[k]=m
 for name,(base,_,rough,metal) in PALS.items():
  m=bpy.data.materials.new(name); m.diffuse_color=(*base,1); m.use_nodes=True
  ns=m.node_tree.nodes; links=m.node_tree.links
  p=ns.get("Principled BSDF"); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
  for k,inp,nc in (("color","Base Color",False),("roughness","Roughness",True),("normal","Normal",True)):
   tex=ns.new("ShaderNodeTexImage"); tex.label=name+" "+k
   tex.image=bpy.data.images.load(str(OUT/"textures"/(name+"_"+k+".png")),check_existing=True)
   if nc: tex.image.colorspace_settings.name="Non-Color"
   if k=="normal":
    n=ns.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value=.35
    links.new(tex.outputs["Color"],n.inputs["Color"]); links.new(n.outputs["Normal"],p.inputs[inp])
   else: links.new(tex.outputs["Color"],p.inputs[inp])
  M[name]=m
QUADS=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Plot:
 def __init__(self,name,seed):
  self.name=name; self.r=random.Random(seed); self.buckets={}; self.texts=[]; self.objects=[]
 def geom(self,name,m,v,f):
  key=(name,m)
  vs,fs=self.buckets.setdefault(key,([],[]))
  n=len(vs); vs.extend(v); fs.extend(tuple(n+i for i in face) for face in f)
 def box(self,name,m,x,y,z,w,d,h,rot=0):
  # z is bottom, consistent across the kit.
  a,b=w/2,d/2; c,s=math.cos(rot),math.sin(rot)
  q=[(-a,-b),(a,-b),(a,b),(-a,b)]
  v=[(x+i*c-j*s,y+i*s+j*c,z+k*h) for k in (0,1) for i,j in q]
  self.geom(name,m,v,QUADS)
 def cyl(self,name,m,x,y,z,rad,h,n=12):
  v=[(x+rad*math.cos(i*TAU/n),y+rad*math.sin(i*TAU/n),z+k*h) for k in (0,1) for i in range(n)]
  f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
  f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  self.geom(name,m,v,f)
 def rod(self,name,m,a,b,r=.12,n=6):
  a,b=Vector(a),Vector(b); axis=(b-a).normalized()
  h=axis.cross(Vector((0,0,1)))
  if h.length<.01: h=axis.cross(Vector((0,1,0)))
  h.normalize(); v=axis.cross(h)
  pts=[tuple(p+r*(h*math.cos(i*TAU/n)+v*math.sin(i*TAU/n))) for p in (a,b) for i in range(n)]
  self.geom(name,m,pts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
 def cable(self,a,b,sag,m="rubber"):
  p,q=Vector(a),Vector(b)
  pts=[p.lerp(q,i/8)-Vector((0,0,sag*math.sin(math.pi*i/8))) for i in range(9)]
  for u,v in zip(pts,pts[1:]): self.rod("ServiceCables",m,u,v,.065)
 def face(self,name,m,front,u,v,z,w,depth,h):
  if front==0: self.box(name,m,u,v,z,w,depth,h)
  if front==1: self.box(name,m,v,u,z,depth,w,h)
  if front==2: self.box(name,m,u,v,z,w,depth,h)
  if front==3: self.box(name,m,v,u,z,depth,w,h)
 def sign(self,front,u,v,z,line,w,m="cool",vert=False):
  self.face("Signs","dark",front,u,v,z,w,.24,2.0 if not vert else 4.7)
  self.face("SignEdge",m,front,u,v+(-.14 if front in (0,3) else .14),z,w,.09,.10)
  self.texts.append((front,u,v,z,line,w,m,vert))
 def roof(self,x,y,z,style):
  self.box("RoofPlant","zinc",x-2,y,z,3.8,2.5,2.9)
  self.box("RoofPlant","iron",x-2,y,z+2.88,4.1,2.8,.24)
  for dx in (-1.15,-.65,-.15): self.box("Louvres","dark",x+dx,y-1.27,z+1.3,.23,.09,1.03)
  self.cyl("RoofPlant",style,x+2.5,y+.8,z,1.26,3.4,14)
  for dy in (-.78,.78): self.box("RoofPlant","iron",x+2.5,y+.8+dy,z,2.65,.2,.4)
  self.cyl("RoofPlant","iron",x+2.5,y+.8,z+3.3,1.36,.28,14)
  self.rod("RoofAerial","iron",(x+4.2,y-.6,z),(x+4.2,y-.6,z+5.4),.09)
  self.rod("RoofAerial","iron",(x+3.2,y-.6,z+4.6),(x+5.2,y-.6,z+4.6),.07)
  self.cable((x+4.2,y-.6,z+4.6),(x-2.8,y,z+2.8),.7)
 def block(self,x,y,w,d,z,h,skin,roof=True):
  self.box("PrimaryMassing",skin,x,y,z,w,d,h)
  if roof: self.box("SlabEdges","iron",x,y,z+h-.1,w+.45,d+.45,.34)
 def window(self,f,u,v,z,w,h,glass,split=True,accent="iron"):
  t=-1 if f in (0,3) else 1
  self.face("WindowPockets","dark",f,u,v+t*.06,z-.12,w+.34,.22,h+.24)
  self.face("Glass",glass,f,u,v+t*.18,z,w,.08,h)
  for side in (-1,1):
   self.face("WindowFrames",accent,f,u+side*w*.49,v+t*.26,z,.078,.08,h)
  self.face("WindowFrames",accent,f,u,v+t*.28,z,w,.13,.075)
  self.face("Sills",accent,f,u,v+t*.23,z+h,w+.19,.36,.10)
  if split:
   self.face("WindowFrames",accent,f,u,v+t*.25,z,.075,.095,h)
   self.face("WindowFrames",accent,f,u,v+t*.26,z+h*.64,w,.095,.062)
 def banks(self,x,y,w,d,z,h,story,glass="warm",style="res"):
  for floor in range(int(h//story)):
   for f in range(4):
    lateral=w if f in (0,2) else d
    center=x if f in (0,2) else y
    v=(y-d/2,x+w/2,y+d/2,x-w/2)[f]
    n=max(2,int(lateral/4))
    for j in range(n):
     u=center+((j+.5)/n-.5)*(lateral-.6)
     roll=self.r.random(); ww=lateral/n*(.68 if style=="res" else .82)
     if style=="res" and (j+2*floor+f)%9==0: continue
     self.window(f,u,v,z+floor*story+.72,ww,story*.49,glass if roll<.34 else "darkglass",style=="res")
     if style=="res" and self.r.random()<.17:
      t=-1 if f in (0,3) else 1
      self.face("AC","ivory",f,u+.42,v+t*.4,z+floor*story+.11,.9,.60,.50)
      for k in range(3):
       self.face("ACVents","iron",f,u+.42,v+t*.72,z+floor*story+.22+k*.10,.63,.045,.042)
 def storefront(self,x,y,z,w,brand,accent):
  self.box("ShopFrames","iron",x,y+.08,z,w,.3,3.1)
  for k in (-1,1): self.window(0,x+k*w*.23,y-.08,z+.22,w*.37,2.45,"warm",True,"dark")
  self.box("Awning",accent,x,y-.62,z+3.05,w+.42,1.45,.23)
  self.box("AwningShadow","dark",x,y-1.32,z+2.94,w+.35,.12,.13)
  self.sign(0,x,y-.19,z+3.31,brand,min(w+.1,6.4),"white")
  for k in (-1,1): self.box("StreetBollards","fence",x+k*w*.46,y-1.53,z,.17,.17,.67)
 def side_service(self,f,u,v,z,w,label,warm=False):
  t=-1 if f in (0,3) else 1
  self.face("ServiceFrames","iron",f,u,v+t*.13,z,w,.38,3.12)
  self.face("ServiceDoor","zinc",f,u,v+t*.35,z+.1,w-.28,.23,2.88)
  for k in range(5):
   self.face("LouvreSlots","dark",f,u,v+t*.51,z+1.78+k*.16,w*.72,.09,.077)
  self.face("Latch","gold" if warm else "fence",f,u+w*.30,v+t*.51,z+.95,.12,.14,.31)
  self.sign(f,u,v+t*.37,z+3.13,label,min(w+1.2,5.3),"warm" if warm else "cool")
 def rail(self,x,y,z,w,depth):
  for yy in (-depth/2,depth/2):
   self.box("TerraceRail","fence",x,y+yy,z+.91,w,.12,.13)
   for i in range(5): self.box("TerraceRail","fence",x+(i/4-.5)*w,y+yy,z,.075,.075,.92)
 def ladder(self,x,y,z,h):
  for shift in (-.55,.55):
   self.rod("EscapeLadder","fence",(x+shift,y,z),(x+shift,y,z+h),.068)
  for i in range(int(h/.46)):
   zz=z+i*.46; self.rod("EscapeLadder","fence",(x-.55,y,zz),(x+.55,y,zz),.053)
 def build(self):
  for (label,m),(verts,faces) in self.buckets.items():
   # Split by triangulated face budget, retaining only referenced vertices per chunk.
   chunks=[[]]; budget=0
   for face in faces:
    t=len(face)-2
    if budget+t>=15000: chunks.append([]); budget=0
    chunks[-1].append(face); budget+=t
   for chunk,faceset in enumerate(chunks,1):
    used=sorted({i for f in faceset for i in f}); remap={j:i for i,j in enumerate(used)}
    me=bpy.data.meshes.new(f"{self.name}_{label}_{m}_{chunk}")
    me.from_pydata([verts[j] for j in used],[],[tuple(remap[j] for j in f) for f in faceset]); me.update()
    uv=me.uv_layers.new(name="UV0")
    for f in me.polygons:
     n=f.normal; dominant=max(range(3),key=lambda i:abs(n[i]))
     for li in f.loop_indices:
      xyz=me.vertices[me.loops[li].vertex_index].co
      a,b=((1,2),(0,2),(0,1))[dominant]
      uv.data[li].uv=(xyz[a]/6.5,xyz[b]/7.5)
    me.materials.append(M[m])
    obj=bpy.data.objects.new(me.name,me); bpy.context.scene.collection.objects.link(obj); self.objects.append(obj)
  for j,(f,u,v,z,line,w,m,vert) in enumerate(self.texts):
   font=bpy.data.curves.new("Original signage","FONT")
   font.body=line; font.align_x="CENTER"; font.align_y="CENTER"
   font.size=min(1.28,w/(max(len(line),2)*.64))
   font.extrude=.009; font.resolution_u=4; font.materials.append(M[m])
   o=bpy.data.objects.new(f"{self.name}_Glyph_{j:02}",font); bpy.context.scene.collection.objects.link(o)
   s=-1 if f in (0,3) else 1
   o.location=(u,v+s*.134,z+1.08) if f in (0,2) else (v+s*.134,u,z+1.08)
   o.rotation_euler=(math.pi/2,0,(0,math.pi/2,math.pi,-math.pi/2)[f])
   if vert: o.rotation_euler.rotate_axis("Z",math.pi/2)
   bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
   bpy.ops.object.convert(target="MESH")
   self.objects.append(bpy.context.object)
  return self.objects

def tenement():
 p=Plot("Tenement_CinderCourt",41)
 p.box("Foundation","concrete",0,0,0,28.7,29,.24)
 p.block(-2,-.4,23,23,.24,7.5,"concrete")
 for x,brand,accent in [(-8,"LAST KETTLE","teal"),(-.5,"ZIP REPAIR","red"),(7,"ROOMS / 8","gold")]: p.storefront(x,-12,0,6.4,brand,accent)
 p.block(-4.4,1.0,16.9,20,7.55,12,"brick")
 p.block(5.8,4,11.2,15,7.55,6,"concrete")
 p.block(-1.8,1.95,11.3,13.7,19.55,7.4,"paint")
 p.block(-5.25,1.7,4.4,5.4,26.95,3.3,"zinc")
 p.banks(-4.4,1,16.9,20,7.6,12,3,"warm")
 p.banks(5.8,4,11.2,15,7.6,6,3,"cool")
 p.banks(-1.8,1.95,11.3,13.7,19.55,7.4,3.5,"warm")
 for z in (9.4,12.4,15.4,18.4):
  p.box("EscapeLandings","iron",-2,-10.4,z,4.65,2.25,.24)
  p.rail(-2,-10.4,z+.24,4.6,2.1)
 p.ladder(-3.7,-10.85,7.7,12.6)
 p.roof(3.6,6.3,13.56,"paint"); p.roof(-2.0,3.2,26.96,"zinc")
 p.sign(1,-2.5,11.5,8.5,"CINDER 08",6.1,"pink")
 p.cable((-11,-10.5,15),(8.5,-12.4,7.5),1.3)
 p.cable((-11.3,-10.45,14.6),(8.7,-12.4,7.1),1.0)
 p.side_service(3,-2.5,-13.49,.24,3.35,"UTILITY / B",True)
 p.side_service(2,-6.3,11.11,.24,3.26,"REAR / 08",True)
 p.window(2,3.9,11.13,1.77,4.4,1.96,"warm",True)
 p.window(3,4.7,-13.55,1.38,3.52,1.91,"darkglass",True)
 p.rod("Riser","zinc",(-13.65,7.9,.28),(-13.65,7.9,7.7),.17)
 p.rod("Riser","zinc",(-13.65,7.9,6.7),(-13.65,-5.45,6.7),.17)
 for j in range(6):
  p.box("ServiceStair","concrete",11.1,-9.5+j*.8,.24,2.9,.85,.30*(j+1))
 for x in (-12.4,10.7):
  p.rod("Drainpipes","zinc",(x,-12.1,.36),(x,-12.1,7.8),.19,8)
  for z in (1,3.4,6.5): p.box("PipeStraps","iron",x,-12.1,z,.53,.34,.1)
 return p
def corp():
 p=Plot("CorpTower_Heliostat",93)
 p.box("Foundation","concrete",0,0,0,28.4,28.4,.24)
 p.block(0,.8,24,23,.24,5.8,"concrete")
 p.block(-3,1.1,16.5,20,6.04,22.0,"zinc")
 p.block(1.1,2.9,16.2,15.7,28.04,13.5,"paint")
 p.block(3.5,3.6,8.7,10.1,41.54,4.8,"zinc")
 p.banks(-3,1.1,16.5,20,6.1,22,3.65,"cool","office")
 p.banks(1.1,2.9,16.2,15.7,28.05,13.5,3.35,"cool","office")
 for x in (-10.4,-6.75,-2.5,2,6.3,9.75):
  p.box("DeepStonePiers","ivory",x,-11.35,.24,.62,1.6,3.75)
 p.window(0,0,-10.75,.43,7.0,4.1,"warm",True,"fence")
 p.sign(0,0,-11.8,4,"HELIOSTAT / CIVIC",10.1,"cool")
 p.box("Canopy","iron",0,-11.75,3.72,13.2,3.6,.26)
 for i in range(3):
  p.box("CanopyLights","cool",0,-11.6-i*.65,3.62,10.9,.12,.10)
 for y in (-7.55,6.2):
  p.box("VerticalFins","ivory",-11.58,y,6.4,.64,1.1,21)
  p.box("VerticalFins","ivory",9.4,y+3.0,28.6,.4,1.07,11)
 for j in range(7):
  p.box("CrownBriseSoleil","zinc",-3+j*1.50,-5.52,41.5,.20,.37,4.55)
 p.side_service(3,-3.4,-12.0,.24,3.1,"SEC / B")
 p.side_service(2,6.3,12.3,.24,3.3,"DATA / LOAD")
 for j in range(7):
  p.face("PodiumShadow","iron",3,-9+j*2.65,-12.1,.99,.28,.38,3.91)
  p.face("PodiumLightwash","ivory",2,-9+j*2.85,12.42,3.36,1.0,.14,.75)
 for yy in (-2.0,1.6,5.2):
  p.rod("TransferTruss","iron",(4.9,yy,24.3),(8.7,yy,28),.26,8)
 p.roof(2.4,3.7,46.35,"zinc")
 p.sign(2,2.8,8.76,42.1,"SOL / DATA",6.8,"cool")
 for j in range(8):
  p.box("EntryPlanters","concrete",-11.8+j*.47,-13.37,.24,.35,.65,.59)
 return p
def fab():
 p=Plot("FabPlant_Condensate",61)
 p.box("Foundation","concrete",0,0,0,29.6,28.5,.24)
 p.block(-4,2,18,19,.24,11.2,"zinc")
 p.block(7.8,5.25,9,10,.24,14.2,"concrete")
 p.block(8.35,-5.0,8.5,6,.24,4.4,"brick")
 p.block(-7,4,9.8,8.2,11.44,2.3,"paint")
 for j in range(8):
  p.box("ProfileCladding","iron",-11.9+j*2.2,-7.58,4.15,.23,.31,6.8)
 for x in (-10,-4,1.55):
  p.box("LoadingFrame","gold",x,-7.6,.26,4.6,.37,4.52)
  p.box("RollerDoor","dark",x,-7.9,.25,3.85,.20,4.21)
  for s in range(10): p.box("RollerDoor","iron",x,-8.02,.56+s*.35,3.62,.12,.10)
 p.sign(0,-4,-7.9,8.55,"CONDENSATE / 6",11.1,"cool")
 for x,y,h,r in ((-10,6.8,13,.81),(-1.8,7,8.2,1.05),(8.3,7.2,12.6,.95)):
  z=13.74 if x==-10 else (11.44 if x<0 else 14.44)
  p.cyl("Stacks","paint",x,y,z,r,h,16)
  for dz in (.4,h*.55,h-.31): p.cyl("StackBands","iron",x,y,z+dz,r+.13,.4,16)
  p.cyl("OpenStoveCap","dark",x,y,z+h,r+.03,.19,16)
  for t in (-.59,.59): p.rod("Ladder","iron",(x+t,y-r-.1,z),(x+t,y-r-.1,z+h*.72),.065)
 for xx in (-11.2,-7.6,-4.0,-.4,3.2):
  p.box("SawRoof","ivory",xx,0.1,11.46,2.6,7.5,.37)
  p.box("HighClerestory","darkglass",xx,.3,11.83,1.64,6.9,.52)
  p.box("SawRoof","zinc",xx,.18,12.35,1.93,7.0,.29)
 for y in (-5,-2.5,0):
  p.cyl("PressureVessels","ivory",10.3,y,4.65,1.03,2.2,14)
  p.cyl("PressureVessels","iron",10.3,y,5.41,1.06,.25,14)
 p.rod("TransferHeader","teal",(10.3,-6,6),(10.3,7,6),.25,12)
 p.rod("TransferHeader","teal",(10.3,7,6),(10.3,7,14.95),.25,12)
 p.window(2,-4,11.5,2.1,8.8,2.0,"cool",True,"iron")
 p.sign(1,-4.5,12.15,1.8,"PUMP BAY",4.6,"white")
 p.side_service(3,3.1,-13,.24,3.4,"INTAKE 02",True)
 p.side_service(2,6.0,10.3,.24,3.5,"RETURN 02")
 for j in range(5):
  p.rod("ExternalReturn","teal",(-13.28,-5,j*.42+6.1),(-13.28,8.5,j*.42+6.1),.115,8)
  p.face("ExternalTrays","iron",3,-4+j*2.65,-13.13,5.84,.21,.53,2.34)
 p.roof(7.2,5.3,14.45,"zinc")
 p.ladder(3.7,-.04,.24,14.2)
 p.cable((-12.4,-7.7,8.6),(11.3,-8.3,5.3),1.0)
 return p
def market():
 p=Plot("MarketArcade_MothAlley",77)
 p.box("Foundation","concrete",0,0,0,29.5,29.5,.24)
 for x,w,h,m in [(-8.2,10,10,"brick"),(8.2,10,6.7,"ivory")]:
  p.block(x,.8,w,22.6,.24,h,m)
  p.banks(x,.8,w,22.6,3.5,h-3.1,3,"warm","res")
 for x,y,h,w,skin in [(-7.8,5,10.24,7,"paint"),(8.6,4.8,6.94,6.5,"zinc"),(-8.8,7.7,14.04,5,"zinc")]:
  p.block(x,y,w,8.3,h,3.8,skin)
  p.banks(x,y,w,8.3,h,3.8,3.8,"pink")
 p.box("Bridge","iron",0,5.9,6.35,8,4.6,.48)
 p.rail(0,5.9,6.83,7.7,4.35)
 p.sign(0,0,3.48,6.84,"MOTH WALK",6.1,"white")
 for f,x in [(1,-3.2),(3,3.2)]:
  for j,y in enumerate((-8,-3,2,8)):
   p.window(f,y,x,.55,3.2,2.14,"warm",True,"dark")
   t=1 if f==1 else -1
   p.face("Awning",["red","teal","gold"][j%3],f,y,x+t*.55,2.88,3.8,1.15,.14)
   p.sign(f,y,x+t*.09,3.1,["TEA","RICE","KEYS","RADIO"][j],3.15,"warm")
   p.face("VendorCounter","iron",f,y,x+t*.42,.24,2.35,.65,.86)
 for y in (-7,-.5,8):
  p.cable((-3.18,y,5.91),(3.18,y+.25,5.36),.87)
  for i in range(5):
   x=-2.65+i*1.32; z=5.26- .5*math.sin(math.pi*i/4)
   p.box("HangingBeacon",["warm","pink","cool"][i%3],x,y+.16,z,.22,.22,.39)
 for x in (-9.35,8.3): p.storefront(x,-10.53,0,6.3,"NOODLE / 23" if x<0 else "COMET CAFE","teal" if x<0 else "red")
 p.sign(0,0,-9.21,5.6,"MOTH ALLEY",6.0,"pink")
 p.rod("ArcadePortal","iron",(-3.4,-9,.24),(-3.4,-9,7.4),.17)
 p.rod("ArcadePortal","iron",(3.4,-9,.24),(3.4,-9,7.4),.17)
 p.rod("ArcadePortal","iron",(-3.4,-9,7.35),(3.4,-9,7.35),.175)
 for i in range(7):
  p.box("LanePavers","concrete",-.6 if i%2 else .6,-8+i*2.4,.24,1.1,1.45,.035)
 p.side_service(3,-3.1,-13.18,.24,3.0,"SUPPLY",True)
 p.side_service(1,1.6,13.19,.24,3.5,"NOODLE STORE",True)
 p.sign(2,0,10.35,5.2,"MOTH ALLEY",5.9,"warm")
 for y in (-6.9,-.1,6.6):
  p.face("StreetScreen","iron",1,y,13.2,1.2,3.45,.23,1.55)
  for k in range(5):
   p.face("VentSlot","zinc",1,y,13.35,1.35+k*.28,3.15,.16,.075)
 p.roof(-8,4.5,17.86,"paint")
 p.roof(8.1,4.35,10.76,"zinc")
 return p

def light(name,loc,e,c,size,target):
 d=bpy.data.lights.new(name,"AREA"); d.energy=e; d.color=c; d.shape="DISK"; d.size=size
 o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); o.location=loc
 o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
def preview(prefix,height):
 scene=bpy.context.scene
 scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=12
 scene.cycles.use_denoising=True
 scene.render.resolution_x=840; scene.render.resolution_y=690; scene.render.resolution_percentage=100
 scene.render.image_settings.file_format="PNG"
 scene.world=bpy.data.worlds.new('Preview World')
 scene.world.use_nodes=True
 bg=scene.world.node_tree.nodes.get('Background')
 bg.inputs['Color'].default_value=(.38,.50,.65,1)
 bg.inputs['Strength'].default_value=.55
 scene.view_settings.view_transform="AgX"
 bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,-.018))
 plane=bpy.context.object; plane.name="Preview-only ground"
 mat=bpy.data.materials.new("Preview tarmac"); mat.use_nodes=True
 bs=mat.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(.052,.063,.079,1); bs.inputs["Roughness"].default_value=.32
 plane.data.materials.append(mat)
 light("Soft sun",(-29,-37,height+42),32000,(.91,.88,.76),53,(0,0,height*.45))
 light("Sky mint",(27,15,height+28),14000,(.46,.78,1),35,(0,0,height*.56))
 light("Bounce warm",(2,-28,8),1700,(1,.63,.48),15,(0,0,10))
 light("West fill",(-22,33,19),3400,(.76,.54,.86),20,(0,0,11))
 data=bpy.data.cameras.new("PreviewLens"); cam=bpy.data.objects.new("PreviewLens",data)
 scene.collection.objects.link(cam); scene.camera=cam
 for suffix,at,target,lens,ortho in [
  ("overview",(49,-67,height*.91+20),(0,0,height*.47),45, max(47,height*1.51)),
  ("street",(-28,-39,7.7),(-.5,-2.5,min(11,height*.34)),35,0),
 ]:
  cam.location=at; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
  data.type="ORTHO" if ortho else "PERSP"
  if ortho: data.ortho_scale=ortho
  else: data.lens=lens
  scene.render.filepath=str(OUT/(prefix+"_"+suffix+".png"))
  bpy.ops.render.render(write_still=True)
def one(builder):
 bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); materials()
 scene=bpy.context.scene; scene.unit_settings.system="METRIC"; scene.unit_settings.scale_length=1
 p=builder(); objs=p.build()
 bpy.context.view_layer.update()
 bpy.ops.object.select_all(action="DESELECT")
 lo=[math.inf]*3; hi=[-math.inf]*3
 for o in objs:
  o.select_set(True)
  for v in o.data.vertices:
   vv=o.matrix_world@v.co
   lo=[min(vv[i],lo[i]) for i in range(3)]; hi=[max(vv[i],hi[i]) for i in range(3)]
 assert max(abs(lo[0]),abs(lo[1]),abs(hi[0]),abs(hi[1]))<=15.001,(p.name,lo,hi)
 bpy.ops.export_scene.fbx(filepath=str(OUT/(p.name+".fbx")),use_selection=True,
     axis_up="Y",axis_forward="-Z",apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",
     bake_anim=False,path_mode="RELATIVE", object_types={"MESH"})
 print("EXPORTED",p.name,lo,hi,flush=True)
 preview(p.name,hi[2])
def main():
 textures()
 for b in (tenement,corp,fab,market): one(b)
if __name__=="__main__": main()

