import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent)); sys.dont_write_bytecode=True
import generate as base
base.OUT=ROOT
M=base.M
class Ruin(base.Plot):
 def o(self,n,m,x,y,z,w,d,h,r=0):
  self.box(n,m,x,y,z,w,d,h,r)
 def slab(self,n,m,x,y,z,w,d,h,rx,ry=0):
  from mathutils import Euler
  rot=Euler((rx,ry,0)).to_matrix()
  vs=[tuple(rot@Vector((a*w/2,b*d/2,c*h/2))+Vector((x,y,z))) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
  dz=max(0,.225-min(v[2] for v in vs))
  self.geom(n,m,[(x,y,z+dz) for x,y,z in vs],base.QUADS)
 def face(self,n,m,f,u,v,z,w,d,h): super().face(n,m,f,u,v,z,w,d,h)
 def windows(self,x,y,w,d,z,rows,story,absence,kind):
  for j in range(rows):
   for side in range(4):
    l=w if side%2==0 else d
    center=x if side%2==0 else y
    face=(y-d/2,x+w/2,y+d/2,x-w/2)[side]
    for k in range(max(2,int(l//4))):
     n=max(2,int(l//4))
     if (j,side,k) in absence or self.r.random()<.12: continue
     u=center+(k/(n-1)-.5)*l*.74
     glass=self.r.choice(["darkglass","darkglass","darkglass","soot","board"])
     self.window(side,u,face,z+j*story+.60,l/n*.63,story*.48,glass,kind!="office","fence")
     if glass=="soot":
      t=-1 if side in (0,3) else 1
      self.face("BoardedWindows","board",side,u,face+t*.28,z+j*story+1.1,l/n*.52,.09,.22)
 def core(self,x,y,w,d,z,h,skin,rows=0,s=3.4,kind="res"):
  self.o("PrimaryMassing",skin,x,y,z,w,d,h)
  if rows: self.windows(x,y,w,d,z,rows,s,set(),kind)
 def fracture(self,x,y,w,d,z,h,skin,flip=False):
  # Offset polygons, not a painted crack. The stair-step hollow leaves through-air.
  n=7
  for k in range(n):
   u=(k-(n-1)/2)*w/n
   cutoff=([.20,.83,.42,.07,.70,.45,.94] if not flip else [.78,.36,.13,.82,.48,.95,.18])[k]
   tall=h*cutoff
   a=w/n*.5; b=d*.5; slope=([-1,1,-1,1,1,-1,1][k])*min(tall*.55,.51)
   vx=x+u
   vv=[(vx-a,y-b,z),(vx+a,y-b,z),(vx+a,y+b,z),(vx-a,y+b,z),
       (vx-a,y-b,z+tall),(vx+a,y-b,z+tall+slope),(vx+a,y+b,z+tall+slope*.74),(vx-a,y+b,z+tall+.11)]
   self.geom("FracturedMasonry",skin,vv,base.QUADS)
   if k in (0,2,3,5,6):
    for i in range(2):
     dx=x+u+(i-.5)*w/n*.62
     tip=(dx+self.r.uniform(-.26,.26),y+self.r.uniform(-d*.6,d*.6),z+tall+self.r.uniform(.55,1.35))
     self.rod("ExposedRebar","rust",(dx,y,z+tall-.25),tip,.046,5)
   if k%2:
    self.slab("BrokenCoping","concrete",x+u,y,z+tall,w/n*.85,d*1.3,.21,.15*(k%3-1))
 def ruinedfloor(self,x,y,z,w,d,reverse=False):
  self.o("SlabRemnant","concrete",x-w*.21,y,z,w*.56,d,.37)
  self.o("SlabRemnant","concrete",x+w*.14,y+(-1 if reverse else 1)*d*.32,z,w*.17,d*.36,.37)
  self.slab("SlabRemnant","concrete",x+w*.23,y-d*.19,z-.6,w*.28,d*.55,.34,-.37,.12)
  for i in range(7):
   t=(i/6-.5)*d*.84
   self.rod("ExposedRebar","rust",(x+w*.015,y+t,z+.16),(x+w*.15,y+t+self.r.uniform(-.22,.17),z+.17+self.r.uniform(-.18,.28)),.045,5)
 def rubble(self,x,y,z,r=2,n=9):
  for _ in range(n):
   xx=x+self.r.uniform(-r,r); yy=y+self.r.uniform(-r,r); w=self.r.uniform(.3,.86)
   self.o("Rubble",self.r.choice(["concrete","brick","soot"]),xx,yy,z,w,w*.73,self.r.uniform(.19,.65),self.r.uniform(-2,2))
 def vines(self,x,y,z,length,side=0,density=11):
  t=Vector((x,y,z)); off=Vector((1,0,0) if side in (0,2) else (0,1,0)); normal=Vector((0,-1,0) if side==0 else (0,1,0) if side==2 else (1,0,0) if side==1 else (-1,0,0))
  prev=t
  for j in range(1,density+1):
   p=t-Vector((0,0,length*j/density))+off*(math.sin(j*.94)*.32+self.r.uniform(-.11,.11))+normal*.12
   p.z=max(p.z,.28); self.rod("Foliage_VineStem","stem",prev,p,.037,5); prev=p
   for k in (-1,1):
    tip=p+off*k*self.r.uniform(.22,.48)+normal*self.r.uniform(.16,.37)+Vector((0,0,-self.r.uniform(.12,.34)))
    mid=p.lerp(tip,.53)+Vector((0,0,.08)); width=off*.095+Vector((0,0,k*.15))
    self.geom("Foliage_Leaves",self.r.choice(["leaf_a","leaf_b","leaf_c"]),[(q.x,q.y,max(.23,q.z)) for q in (p,mid+width,tip,mid-width)],[(0,1,2),(0,2,3),(2,1,0),(3,2,0)])
 def clump(self,x,y,z,r=1,n=18):
  for _ in range(n):
   a=self.r.uniform(0,math.tau); u=self.r.uniform(.08,r)
   vx=x+math.cos(a)*u; vy=y+math.sin(a)*u; h=self.r.uniform(.11,.75)
   self.geom("Foliage_GroundMoss",self.r.choice(["leaf_a","leaf_b","leaf_c"]),
    [(vx-.14,vy,z),(vx+.17,vy+.08,z),(vx+.13*math.cos(a),vy+.13*math.sin(a),z+h)],[(0,1,2),(2,1,0)])
 def lamp(self,x,y,z,w=.84):
  self.o("UnpoweredFixture","iron",x,y,z,w+.25,.33,.27)
  self.o("SurvivingLamp","glow_a",x,y-.15,z+.061,w,.09,.115)
 def derelict_sign(self,f,u,v,z,text,w):
  # Faded glyphs in non-emissive lichen paint. Detached backing edges.
  self.sign(f,u,v,z,text,w,"oldpaint")
  t=-1 if f in (0,3) else 1
  self.face("PeeledSignRim","rust",f,u+w*.19,v+t*.17,z+.073,w*.31,.065,.14)
 def water(self,x,y,z,w,d):
  self.o("StandingWater","water",x,y,z,w,d,.018,self.r.uniform(-.18,.18))
 def pad(self):
  self.o("Foundation","concrete",0,0,0,29.45,29.45,.22)
  for x,y in ((-10.8,-11.5),(9.1,-10.3),(12.2,10.6),(-11.1,11.5)):
   self.clump(x,y,.23,1.2,19); self.water(x*.84,y*.94,.226,2.2,1.5)
 def exposed(self,x,y,z,w,h,skin="concrete"):
  # Freestanding columns and actual holes.
  for s in (-1,1):
   self.o("PartialFrame",skin,x+w*.46*s,y,z,.58,.70,h)
  self.o("PartialFrame",skin,x,y,z+h-.47,w,.66,.47)
  for s in (-1,1):
   self.rod("ExposedRebar","rust",(x+w*.44*s,y,z+h-.24),(x+w*.42*s,y-.20,z+h+.86),.054)
 def collapsed(self,x,y,z,w,d):
  self.slab("LeaningSlab","concrete",x,y,z+1.45,w,d,.48,-.63,.16)
  for i in range(5):
   xx=x+(i/4-.5)*w*.71
   self.rod("ExposedRebar","rust",(xx,y-d*.32,z+1.71),(xx+.28,y-d*.52,z+2.65),.054)
  self.rubble(x,y-.5,z,1.55,14)
 def load_disused(self,x,y,z):
  self.o("StreetDebris","rust",x,y,z,2.1,1.35,.83,.16)
  self.o("StreetDebris","iron",x+.46,y+.04,z+.83,.31,.91,.12,.16)
 def tank(self,x,y,z,r,h):
  self.cyl("RustUtilities","rust",x,y,z,r,h,12)
  self.cyl("TankBand","fence",x,y,z+h*.25,r+.09,.19,12)
  self.cyl("TankBand","fence",x,y,z+h*.78,r+.09,.19,12)
  self.cyl("TankCap","iron",x,y,z+h,r+.035,.2,12)

VARIANTS={
 "Tenement":("SiltCourt","ShearedWing","HollowCourt"),
 "CorpTower":("GreyLedger","RivenCrown","FallenConcourse"),
 "FabPlant":("SiltWorks","RailWreck","FurnaceRuin"),
 "MarketArcade":("RootArcade","BrokenWalk","CanopyYard"),
}
def tenement(v,p):
 if v==0:
  p.core(-3,.8,19,21,.22,15.4,"brick",4)
  p.core(5,4.4,11,12.2,.22,8.8,"concrete",2)
  p.core(-5,3.7,12.2,12.3,15.62,6.8,"zinc",2)
  p.fracture(-5,-2.35,12.1,.66,22.4,2.8,"brick")
  p.ruinedfloor(4,-4.8,10,12,9)
  p.collapsed(7,-8.8,.24,5.3,4.5)
 elif v==1:
  p.core(-5.3,2,13.8,20,.22,17.5,"brick",4)
  p.core(-1.8,3.4,10.5,13.2,17.72,7.4,"concrete",2)
  for zz in (4.1,8.4,12.7): p.ruinedfloor(3.3,-2,zz,14,13,True)
  p.fracture(4.4,-8.4,16,.75,.22,6.3,"brick",True)
  p.exposed(3.3,-7.95,.24,10.7,12.8)
  p.collapsed(8.3,2.9,.24,6.2,5.9)
 else:
  p.core(-7.3,2.4,8.2,20.7,.22,18,"concrete",5)
  p.core(7,3.7,8.6,18.2,.22,12.4,"brick",3)
  p.core(-7.7,5.4,7.35,8.8,18.22,4.5,"zinc",1)
  p.fracture(7,7.4,8.6,.70,12.62,3.3,"brick")
  p.ruinedfloor(.6,1.4,12.8,11.6,6.8)
  p.exposed(0,3,.24,10,12.4)
  p.collapsed(-1,-7.1,.24,5.8,4.4)
 front=(-9.71,-8.03,-8.01)[v]
 p.derelict_sign(0,-6,front-.30,3.16,("CINDER COURT","SILT ROOMS","COURT / EAST")[v],6.4)
 p.o("FragmentedAwning","zinc",-6,front-.72,2.94,6.7,1.41,.20)
 p.exposed(-6,front-.36,.24,6,3.0)
 for j in range(2):
  z=6.25+4.05*j
  p.o("BrokenBalcony","concrete",-6.8,front-.68,z,5.9-j*.92,1.46,.22)
  p.fracture(-7.1,front-1.37,5.0-j*.7,.23,z+.22,.77,"brick",j==0)
  p.clump(-7.15,front-.79,z+.24,.54,12)
 p.o("OldShopShutter","zinc",-6,front-.05,.23,5.1,.42,2.68)
 p.lamp(-6,front-.78,2.80)
 for i in range(4):
  x=(-9.8+i*1.64)
  p.vines(x,front-.09,8.06+v*.28,5.3+(i%2)*1.7,0,15)
 p.vines(-10.4,(11.33,12.02,12.77)[v],8.1,7,2)
 for x,y in ((4,-8),(10,4),(-8,9)): p.rubble(x,y,.24,1.32); p.clump(x,y,.24,1.15)
 p.load_disused(-8.9,-11.2,.24)
def tower(v,p):
 if v==0:
  p.core(0,.5,23,21.5,.22,6.3,"concrete")
  p.core(-2,1.2,16.2,16.9,6.52,22.1,"zinc",5,4.25,"office")
  p.core(2.1,3.8,12.4,11.8,28.62,12.2,"concrete",3,3.8,"office")
  p.fracture(2.1,-1.85,12.5,.7,40.82,5.2,"zinc")
  p.ruinedfloor(1.6,3.2,41,13.1,13.5)
  p.slab("LeaningSlab","zinc",2,-3.56,43,6.3,4.9,.6,.6,-.2)
 elif v==1:
  p.core(-4,1.3,14.5,22,.22,6.2,"concrete")
  p.core(-5.7,3.0,11.5,16.5,6.42,31.2,"zinc",7,4.3,"office")
  p.core(5.9,5.0,8.4,13,6.42,19.7,"concrete",4,4.5,"office")
  for zz in (12.3,19.2,25.5): p.ruinedfloor(1,2.6,zz,9.6,12.5,True)
  p.fracture(-5.7,-5.4,11.3,.75,37.62,6.2,"zinc",True)
  p.exposed(2.3,-3.4,6.5,7.5,19.8)
 elif v==2:
  p.core(2,3.5,19,16,.22,5.8,"concrete")
  p.core(3.7,3.5,15,14,6.02,25.4,"zinc",5,4.55,"office")
  p.core(6,5.6,10.4,10.2,31.42,7.6,"concrete",2,3.6,"office")
  p.fracture(-5.2,-4.15,11.2,.7,.22,8.5,"concrete")
  p.exposed(-6,-6.2,.22,12.1,6.2)
  p.slab("LeaningSlab","concrete",-6.2,-6.5,3.3,10.3,5.8,.68,.76,-.19)
  p.ruinedfloor(2.3,-1.5,31.3,13.6,8.2)
 front=(-10.29,-9.74,-4.53)[v]
 sx=(2,-4,2)[v]
 p.derelict_sign(0,sx,front-.25,4.2,("HELIOSTAT / CIVIC","HELIO / SOUTH","CIVIC HALL")[v],8.6)
 p.o("CanopyRemnant","zinc",sx,front-.75,4.03,8.9,1.52,.27)
 p.lamp(sx,front-.78,3.81)
 p.o("Barricade","board",.8,-10.9,.23,5.8,.44,1.7)
 for j in range(5):
  x=((-9.4,-10.5,-2.7)[v])+j*2.1
  p.vines(x,(-7.33,-5.33,-3.57)[v],9.5+j*.45,7.3,0,14)
 p.vines((6.13,10.13,11.23)[v],5.4,13,6.3 if v==1 else 8.2,1)
 p.vines((-8,-8,-2.7)[v],(9.68,11.28,10.53)[v],15,8.1,2)
 p.collapsed(-7.2,-8.9,.24,6.0,4.6)
 p.rubble(5.3,-9,.24,1.66,15); p.clump(-7.1,-5.1,.25,1.8,36)
def derailed(p,x,y,z,angle=0):
 p.o("RailcarChassis","iron",x,y,z,3.45,10,.49,angle)
 p.o("RailcarShell","rust",x,y,z+.49,3.63,9.7,2.43,angle)
 p.o("RailcarRoof","zinc",x,y,z+2.92,3.92,9.73,.39,angle)
 c,s=math.cos(angle),math.sin(angle)
 for i in range(4):
  yy=-3.58+i*2.10
  xx=-1.86
  p.o("RailcarBlankWindows","darkglass",x+xx*c-yy*s,y+xx*s+yy*c,z+1.5,.095,1.47,.79,angle)
  xx=1.86
  p.o("RailcarBlankWindows","soot",x+xx*c-yy*s,y+xx*s+yy*c,z+1.5,.095,1.47,.79,angle)
 for hy in (-3.4,3.4):
  for hx in (-1.5,1.5):
   a=x+hx*c-hy*s;b=y+hx*s+hy*c
   p.rod("RailWheel","rust",(a-.28*c,b-.28*s,z+.22),(a+.28*c,b+.28*s,z+.22),.40,12)
 for q in (-1.05,1.05):
  p.o("BuriedRails","rust",x+q,y,.23,.14,11.2,.13)
 for j in range(7):
  p.o("RailTies","board",x,y-4.5+j*1.42,.23,2.7,.44,.1)
def plant(v,p):
 p.core(-4.7,2.7,16.1,15.5,.22,9.7,"zinc",2)
 if v==0:
  p.core(7.1,5.4,10,9,.22,14.4,"concrete",3)
  p.ruinedfloor(-2,2.6,10.1,15.4,14.7)
  for x,y,h in ((-9,6.8,9.1),(-1.7,1.5,5.1),(8,7.8,12)):
   p.tank(x,y,14.62 if x>0 else 10,1.12,h)
  p.fracture(-3,-5.1,16.1,.6,9.91,3.7,"zinc")
  p.collapsed(7.9,-6.5,.24,6,4.9)
 elif v==1:
  p.core(-6.2,5.4,12,12,.22,14.1,"concrete",3)
  p.fracture(-4.7,-5.11,16,.58,9.92,5.5,"zinc",True)
  p.ruinedfloor(-4.25,-1.1,10.15,15,8.4)
  derailed(p,8.8,-3.1,.51,-.28)
  p.tank(-8.7,8.4,14.32,1.35,12.2)
  p.exposed(6,-5.9,.24,7.2,7.4)
 else:
  p.core(7.2,4.7,9.7,15,.22,14.5,"concrete",3)
  p.ruinedfloor(-4.8,.85,10.03,15.1,12.1)
  p.fracture(5.2,-3.08,9.9,.69,14.72,3.2,"brick")
  p.slab("FallenStack","rust",6.3,-6.1,1.68,2.16,10.1,2.14,.28,-.17)
  p.tank(7.8,7.3,14.72,1.22,11.4)
  p.exposed(5.85,-6.1,.24,8.0,9.4)
 p.derelict_sign(0,-4.8,-5.36,5.1,("SILT / PUMP 3","TRANSFER 12","FURNACE B")[v],8.6)
 p.lamp(-9.1,-5.3,4.31)
 for x in (-9.7,-4.65,.4):
  p.face("LoadingBays","iron",0,x,-5.14,.23,4.06,.55,4.0)
  for j in range(8): p.face("RolledShutters","zinc",0,x,-5.45,.4+j*.36,3.45,.23,.14)
 for j in range(4):
  y=j*1.13-1.51
  p.rod("FallenPipework","rust",(-12.55,y,1.1),(-12.55,y+7.5,1.1),.14,7)
  p.vines(-11+j*2.65,-5.27,10,5.3+j*.62)
 p.vines((12.14,3.39,12.08)[v],5.0,9,7.8,1)
 p.rubble(-2,-8.3,.24,1.7); p.rubble(9.3,-9.6,.24,1.7)
 p.clump(-8,-7.9,.24,1.4,36)
def market(v,p):
 p.core(-8,1.25,9.6,21,.22,(6.1,9.2,4.35)[v],"brick",(1,2,1)[v])
 p.core(8,1.25,9.6,21,.22,(8.6,5.35,8.05)[v],"ivory",(2,1,2)[v])
 if v==0:
  p.core(8.1,4.65,7,8.7,8.82,4.1,"zinc",1)
  p.o("BridgeDeck","concrete",0,4.2,6.29,7.5,4.1,.42)
  p.rail(0,4.2,6.72,7.3,3.96)
  p.fracture(-8,-9.15,9.1,.64,6.32,3.4,"brick")
  p.ruinedfloor(8.2,-2,9.0,8.5,8)
 elif v==1:
  p.core(-8.2,2.9,7.4,9.1,9.42,4.6,"zinc",1)
  p.ruinedfloor(-1.65,5.6,7.35,11,5)
  p.fracture(8,6.3,9.25,.75,5.57,5.1,"ivory")
  p.collapsed(-1.48,5.21,.24,3.2,4.8)
  p.exposed(0,4.2,.24,6.4,7.4)
 else:
  p.core(8.1,5.4,7.7,9.1,8.27,4.4,"zinc",1)
  p.fracture(-8,6,9.3,.77,4.57,4.8,"brick",True)
  p.exposed(-5,-6.4,.24,6.1,5.5)
  p.slab("FallenCanopy","zinc",-3.8,-2.6,2.05,4.9,7.8,.23,.47,.18)
  p.ruinedfloor(8.5,-2.5,8.55,8.0,7.0,True)
 for x,txt in ((-8.1,"COLD TEA"),(8.1,"GRAIN / 23")):
  p.face("SealedVendorShutter","zinc",0,x,-9.5,.22,5.6,.37,2.71)
  p.derelict_sign(0,x,-9.79,3.02,txt,6.2)
 for f,x in ((1,-3.2),(3,3.2)):
  for j,y in enumerate((-7,-2.5,2,7.6)):
   t=1 if f==1 else -1
   p.face("VendorCounters","brick",f,y,x+t*.40,.23,2.6,.73,.82)
   if j%3!=v:
    p.face("VendorCanopies","zinc",f,y,x+t*.56,2.86,3.25,1.18,.15)
   if j in (0,2): p.vines(x+t*.12,y,4.2+(v*.35),3.0+(j%3)*.46,f)
 for xx in (-3.05,3.05):
  p.o("MarketPortal","rust",xx,-8.24,.23,.25,.40,6.48)
 p.o("MarketPortal","rust",0,-8.23,6.56,6.2,.34,.34)
 p.derelict_sign(0,0,-8.46,4.48,("ROOT ARCADE","OLD WALK","WEST YARD")[v],5.9)
 p.lamp(0,-8.59,4.35,.66)
 p.lamp(-3.02,2.1,2.55,.52)
 p.cable((-3.2,-5.3,5.3),(3.2,-5.2,5.8),.8,"iron")
 p.rubble(2.6,-6.1,.24,.77,12); p.rubble(-2.6,9,.24,.77,10)
 p.clump(-2.9,-.4,.24,.59,19); p.clump(2.7,5.5,.24,.55,19)
FUNCS={"Tenement":tenement,"CorpTower":tower,"FabPlant":plant,"MarketArcade":market}
def model(kind,v):
 p=Ruin(f"{kind}_{VARIANTS[kind][v]}",239+v*978+len(kind)*416)
 p.pad()
 FUNCS[kind](v,p)
 for i in range(3):
  p.water(-8+i*5.4,-12.4,.229,2.1+i*.46,1.45)
 if v>0: p.clump(-3.7,8.1,.23,1.35,28)
 return p

PAL={
 "concrete":((.40,.415,.34),(.115,.155,.07),.81,.03),
 "brick":((.37,.282,.211),(.115,.132,.068),.79,.03),
 "zinc":((.245,.278,.241),(.075,.11,.067),.51,.56),
 "ivory":((.46,.446,.341),(.127,.17,.084),.80,.02),
 "rust":((.37,.269,.19),(.115,.134,.069),.68,.29),
 "board":((.285,.29,.219),(.096,.124,.053),.78,.03),
}
FLAT={
 "dark":(.017,.022,.018),"iron":(.065,.078,.064),"fence":(.08,.088,.071),
 "soot":(.023,.029,.023),"darkglass":(.030,.048,.038),"water":(.034,.049,.032),
 "stem":(.076,.129,.041),"leaf_a":(.115,.184,.063),"leaf_b":(.157,.207,.076),
 "leaf_c":(.056,.106,.039),"oldpaint":(.45,.428,.316),"glow_a":(.94,.84,.59)
}
def textures():
 (ROOT/"textures").mkdir(exist_ok=True)
 yy,xx=np.mgrid[0:256,0:256]; x=xx/256; y=yy/256
 for i,(name,(clean,dirty,rough,metal)) in enumerate(PAL.items()):
  rng=np.random.default_rng(918+i*189)
  g=rng.standard_normal(x.shape)
  stripes=(.6+.4*np.sin(y*math.tau*2+.3*np.sin(x*9)))*np.maximum(0,np.sin(x*math.tau*17+.6*np.sin(y*math.tau)))**5
  patch=np.sin((x*7.3+y*9.1)*math.tau)+np.sin((x*3.3-y*8.7)*math.tau)
  bloom=(np.maximum(0,np.sin(4*x*math.tau+np.sin(3*y*math.tau))*np.cos(3.3*y*math.tau+x)))**2
  wet=np.clip(.52*stripes+.44*bloom+.13*patch+.056*g,.0,.94)
  height=wet*.057+g*.014
  norm=np.stack((-(np.roll(height,-1,1)-np.roll(height,1,1))*3,-(np.roll(height,-1,0)-np.roll(height,1,0))*3,np.ones_like(x)),axis=-1)
  norm/=np.linalg.norm(norm,axis=-1)[...,None]
  rgb=np.asarray(clean)*(1-wet[...,None])+np.asarray(dirty)*wet[...,None]
  rgb+=np.stack([g*.012]*3,axis=-1)
  alpha=np.ones_like(x)[...,None]
  for suffix,arr,nc in (("albedo",rgb,False),("roughness",np.repeat((rough-.27*wet)[...,None],3,axis=-1),True),("normal",norm*.5+.5,True)):
   base.png(name+"_"+suffix,np.concatenate((np.clip(arr,0,1),alpha),axis=-1),nc)
def materials():
 M.clear()
 for k,c in FLAT.items():
  m=bpy.data.materials.new(k); m.diffuse_color=(*c,1); m.use_nodes=True
  p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1)
  p.inputs["Roughness"].default_value=.22 if k=="water" else .55 if k=="darkglass" else .73
  p.inputs["Metallic"].default_value=.73 if k in {"iron","fence"} else .02
  if k=="water": p.inputs["Coat Weight"].default_value=.38
  if k in {"leaf_a","leaf_b","leaf_c"}: p.inputs["Subsurface Weight"].default_value=.04
  if k=="glow_a": p.inputs["Emission Color"].default_value=(*c,1); p.inputs["Emission Strength"].default_value=.44
  M[k]=m
 for k,(c,_,rough,metal) in PAL.items():
  m=bpy.data.materials.new(k); m.diffuse_color=(*c,1); m.use_nodes=True
  ns=m.node_tree.nodes; ls=m.node_tree.links; p=ns.get("Principled BSDF")
  p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
  for suf,inp,nc in (("albedo","Base Color",False),("roughness","Roughness",True),("normal","Normal",True)):
   n=ns.new("ShaderNodeTexImage"); n.label=k+" "+suf
   n.image=bpy.data.images.load(str(ROOT/"textures"/f"{k}_{suf}.png"),check_existing=True)
   if nc: n.image.colorspace_settings.name="Non-Color"
   if suf=="normal":
    conv=ns.new("ShaderNodeNormalMap"); conv.inputs["Strength"].default_value=.41; ls.new(n.outputs["Color"],conv.inputs["Color"]); ls.new(conv.outputs["Normal"],p.inputs[inp])
   else: ls.new(n.outputs["Color"],p.inputs[inp])
  M[k]=m
def look(name,height,draft=False):
 s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=8; s.cycles.use_denoising=True
 s.cycles.max_bounces=6; s.cycles.volume_bounces=1
 s.render.resolution_x=780; s.render.resolution_y=630; s.render.resolution_percentage=100; s.render.image_settings.file_format="PNG"
 s.world=bpy.data.worlds.new("Green storm ceiling"); s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value=(.203,.29,.223,1); bg.inputs["Strength"].default_value=.62 if draft else .85
 s.view_settings.view_transform="AgX"; s.view_settings.exposure=.12 if draft else .34
 bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,-.021))
 plane=bpy.context.object; plane.name="Preview only wet street"
 plane.data.materials.append(M["water"])
 base.light("Cloud ceiling",(0,-11,height+36),24000 if draft else 40000,(.74,.85,.75),55,(0,0,height*.36))
 base.light("Diffuse rear",(-18,30,height+15),14500,(.69,.78,.67),35,(0,0,height*.63))
 if not draft: base.light("Neutral street reflection",(4,-24,9),2600,(.81,.86,.80),21,(0,0,10))
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,35))
 fog=bpy.context.object; fog.name="Preview fog volume"; fog.scale=(205,205,85)
 fm=bpy.data.materials.new("Preview overcast mist"); fm.use_nodes=True
 ns=fm.node_tree.nodes; ns.clear()
 out=ns.new("ShaderNodeOutputMaterial"); n=ns.new("ShaderNodeVolumePrincipled"); n.inputs["Color"].default_value=(.48,.59,.47,1)
 n.inputs["Density"].default_value=.0021 if draft else .00125
 n.inputs["Anisotropy"].default_value=.28
 fm.node_tree.links.new(n.outputs["Volume"],out.inputs["Volume"]); fog.data.materials.append(fm)
 d=bpy.data.cameras.new("PreviewCamera"); cam=bpy.data.objects.new("PreviewCamera",d); s.collection.objects.link(cam); s.camera=cam
 for suffix,at,tgt,ort in [
  ("overview",(55,-66,height+16),(0,0,height*.48),max(48,height*1.45)),
  ("street",((29 if name=="FabPlant_RailWreck" and not draft else -26),-36,6.3),(-.1,-1.3,min(10,height*.36)),0),
 ]:
  if draft and suffix!="street": continue
  cam.location=at; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat("-Z","Y").to_euler()
  d.type="ORTHO" if ort else "PERSP"
  if ort: d.ortho_scale=ort
  else: d.lens=33
  s.render.filepath=str(ROOT/f"{name}_{suffix}{'_draft' if draft else ''}.png")
  bpy.ops.render.render(write_still=True)
def one(kind,v,draft=False):
 bpy.ops.wm.read_factory_settings(use_empty=True); materials()
 scene=bpy.context.scene; scene.unit_settings.system="METRIC"; scene.unit_settings.scale_length=1
 p=model(kind,v); objs=p.build()
 bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
 hi=[-100]*3; lo=[100]*3
 glow=0
 for o in objs:
  o.select_set(True); o.data.calc_loop_triangles()
  if any(mat and mat.name=="glow_a" for mat in o.data.materials): glow+=len(o.data.loop_triangles)//12
  assert len(o.data.loop_triangles)<17000,(p.name,o.name)
  for vert in o.data.vertices:
   x=o.matrix_world@vert.co
   for j in range(3): hi[j]=max(hi[j],x[j]);lo[j]=min(lo[j],x[j])
 assert max(abs(lo[0]),abs(hi[0]),abs(lo[1]),abs(hi[1]))<=15.001 and abs(lo[2])<.002,(p.name,lo,hi)
 assert 1<=glow<=3,(p.name,glow)
 if not draft:
  bpy.ops.export_scene.fbx(filepath=str(ROOT/(p.name+".fbx")),use_selection=True,axis_up="Y",axis_forward="-Z",apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",bake_anim=False,path_mode="RELATIVE",object_types={"MESH"})
  print("EXPORTED",p.name,lo,hi,"glow pieces",glow,flush=True)
 look(p.name,hi[2],draft)
def main():
 args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
 if args and args[0] in VARIANTS and len(list((ROOT/"textures").glob("*.png")))==18:
  for i in range(3): one(args[0],i)
  return
 textures()
 if args==["draft"]:
  one("Tenement",0,True); one("FabPlant",1,True)
 else:
  for kind in VARIANTS:
   for i in range(3): one(kind,i)
if __name__=="__main__": main()

