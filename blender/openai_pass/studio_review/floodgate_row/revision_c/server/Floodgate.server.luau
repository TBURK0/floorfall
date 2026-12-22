local W=workspace
local R=game:GetService("ReplicatedStorage")
local L=game:GetService("Lighting")
local V=Vector3.new
local C=Color3.fromRGB
local rng=Random.new(18062)
local stage=Instance.new("Folder",W); stage.Name="Floodgate_Row"
local fields={}
for _,label in ipairs({"Primary","Site","Wear","Finishing"})do
 local f=Instance.new("Folder",stage);f.Name=label;fields[label]=f
end
local Palette={
 far={C(110,120,99),Enum.Material.Concrete}, wet={C(46,61,44),Enum.Material.Slate}, sheltered={C(112,109,91),Enum.Material.Concrete},
 stone={C(129,129,111),Enum.Material.Concrete}, pale={C(165,159,133),Enum.Material.Concrete},
 aggregate={C(102,109,92),Enum.Material.Concrete}, soffit={C(81,89,76),Enum.Material.Concrete},
 old={C(112,104,87),Enum.Material.Concrete}, steel={C(78,84,73),Enum.Material.Metal},
 oxide={C(106,86,65),Enum.Material.Metal}, black={C(40,49,44),Enum.Material.Metal},
 window={C(51,66,63),Enum.Material.Glass}, curb={C(146,147,122),Enum.Material.Concrete},
 dry={C(122,124,103),Enum.Material.Concrete}, asphalt={C(89,95,79),Enum.Material.Asphalt},
 water={C(32,57,49),Enum.Material.SmoothPlastic}, edge={C(66,77,59),Enum.Material.Concrete},
 moss={C(77,101,60),Enum.Material.Grass}, algae={C(68,86,60),Enum.Material.Concrete},
 dirt={C(89,99,81),Enum.Material.Concrete}, mineral={C(168,166,139),Enum.Material.Concrete},
 faded={C(165,148,109),Enum.Material.Concrete}, glow={C(236,217,153),Enum.Material.Neon}
}
local all={}
local function make(n,s,cf,m,group,collide,shape)
 local p=Instance.new(shape or "Part")
 if typeof(cf)=="Vector3" then cf=CFrame.new(cf) end
 p.Name=n;p.Size=s;p.CFrame=cf;p.Anchored=true
 p.CanCollide=collide==true;p.CanTouch=false;p.CanQuery=collide==true
 p.CastShadow=group~="Wear";p.Color=Palette[m][1];p.Material=Palette[m][2];p.Parent=fields[group]
 if p:IsA("Part") then p.TopSurface=Enum.SurfaceType.Smooth;p.BottomSurface=Enum.SurfaceType.Smooth end
 all[#all+1]={p,m,group};return p
end
local function b(n,x1,x2,y1,y2,z1,z2,m,g,solid)
 return make(n,V(x2-x1,y2-y1,z2-z1),V((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),m,g or "Primary",solid~=false)
end
local function bar(name,a,bp,width,depth,mat,group,solid)
 return make(name,V(width,depth,(bp-a).Magnitude),CFrame.lookAt((a+bp)*.5,bp),mat,group,solid)
end
local function tube(name,a,bp,diam,m,g,solid)
 local d=bp-a
 local p=make(name,V(d.Magnitude,diam,diam),CFrame.lookAt((a+bp)/2,bp)*CFrame.Angles(0,math.pi/2,0),m,g,solid)
 p.Shape=Enum.PartType.Cylinder
 return p
end
local main=fields.Primary
-- Site: a depressed wet apron separated by a clear, continuous 4.8-stud curb route.
b("Subgrade",-320,320,-3,-1.2,-260,360,"asphalt","Site")
b("South approach",-38,38,-1.2,0,-44,-11,"asphalt","Site")
b("Street shelf",-35,-9,-1.2,0,-11,49,"asphalt","Site")
b("Wet basin floor",-9,7,-1.2,-.45,-11,27,"edge","Site")
b("Annex foundations",7,36,-1.2,0,0,29,"aggregate","Site")
b("Raised dry path",-7.30,-.64,-1.0,.34,-12.35,29.25,"dry","Site")
b("Inner curb face",-.65,-.37,-.7,.40,-12.31,29.19,"curb","Site")
b("Outer curb face",-7.54,-7.28,-.7,.40,-12.32,29.19,"curb","Site")
b("Return plaza",-18,38,-1,0,29,44,"asphalt","Site")
b("Raised entrance bridge",-.88,8.25,-.62,.32,19.67,26.28,"dry","Site")
b("Step to covered bay",7.6,10.8,-.35,.34,19.69,26.25,"pale","Site")
b("Water field",-8.97,6.97,-.42,-.377,-10.96,26.97,"water","Site",false).Reflectance=.038
-- Architecture: a 29x29 corner with real wall thickness, high notched roof and volume loss.
b("Annex rear spine",33.85,35.1,0,20.4,0,27.9,"stone")
b("North return",7.3,35.1,0,20.35,26.6,28.6,"stone")
b("Inboard shear wall",16.1,17.5,0,6.6,1.45,20.05,"soffit")
b("Annex service floor",8.12,35.07,-.03,.44,5,28.4,"aggregate")
-- Mezzanine is open to the player on the broken corner and has a real slab edge.
b("Surviving lower mezzanine",11.9,34.9,7.05,8.12,9.4,26.7,"stone")
b("Projecting mezzanine catwalk",9.9,15.8,7.1,7.89,13.8,26.4,"aggregate")
b("Intact deep arcade lintel",7.3,10.6,6.14,7.62,11.3,26.8,"pale")
b("Arcade soffit",7.3,16.1,7.4,8.1,12.4,26.6,"soffit")
for _,z in ipairs({12.2,18.7,25.8})do
 b("Tapered arcade column",7.9,8.92,0,6.2,z-.66,z+.66,"stone")
 b("Pier plinth",7.72,9.1,0,.66,z-.80,z+.80,"aggregate")
 b("Profiled capital",7.64,9.18,5.91,6.27,z-.81,z+.81,"pale")
end
-- Three distinct bays on the inboard wall: the open recessed destination, the flooded bay, bent shutter.
b("Bay wall south",16,17.3,0,6.5,20.05,20.6,"stone")
b("Bay wall north",16,17.3,0,6.5,25.1,26.7,"stone")
b("Destination header",16,17.65,5.65,6.5,20.55,25.2,"stone")
b("Maintenance door back",23,23.5,.35,5.75,20.32,25.4,"black")
b("Recess interior south",17.0,23.6,.34,5.75,20.02,20.55,"soffit")
b("Recess interior north",17.0,23.6,.34,5.75,25.17,25.7,"soffit")
b("Interior slab",17.2,23.4,0,.33,20.53,25.18,"stone")
for _,z in ipairs({20.5,25.05})do b("Deep steel jamb",15.85,16.6,.33,5.71,z,z+.15,"steel") end
b("Flooded hatch",15.89,16.16,.56,4.94,14.2,17.7,"steel")
b("Hatch recess ledge",15.62,16.1,4.82,5.08,14.05,17.92,"oxide")
b("Collapsed panel exterior",15.74,15.93,1.74,5.22,4.2,8.9,"steel")
bar("Buckled steel bottom seam",V(15.64,1.55,4.13),V(15.13,.69,8.92),.27,.28,"oxide","Primary",false)
for _,z in ipairs({4.15,8.97})do b("Guide roller frame",15.61,16.1,.37,5.38,z,z+.13,"black") end
-- Upper surviving mass: near corner removed in both directions, not a painted cut.
local tiers={{1,6.3,16.5,22.3,16.9},{6.3,9.2,13.4,19.7,16.4},{9.2,11.2,13.3,20.3,14.34},
 {11.2,14.6,9.1,20.3,9.6},{14.6,20.2,7.75,20.4,8.1},{20.2,27.9,7.75,22.6,8.1}}
for i,t in ipairs(tiers)do
 local xa,z1,z2=t[3],t[1],t[2]
 if i<5 then
  b("Surviving west wall "..i,xa,xa+1.05,t[5],t[4],z1,z2,"stone")
 else
  local lo,hi=13.85,15.65
  b("Utility wall below slit group",xa,xa+1.05,t[5],lo,z1,z2,"stone")
  b("Utility wall above slit group",xa,xa+1.05,hi,t[4],z1,z2,"stone")
  for _,zz in ipairs({z1,z1+(z2-z1)*.53,z2-.38}) do
   b("Deep window masonry jamb",xa,xa+1.06,lo,hi,zz,zz+.38,"aggregate")
  end
  b("Slit groups heavy lintel",xa-.30,xa+1.01,hi-.17,hi+.20,z1,z2,"pale")
  b("Slit groups sloped drip sill",xa-.37,xa+1.02,lo-.12,lo+.19,z1,z2,"aggregate")
  b("Recessed old utility glass",xa+.88,xa+1.06,lo+.18,hi-.15,z1+.18,z2-.16,"window","Primary",false)
  for j=0,4 do
   local y=lo+.24+j*.29
   b("Deep utility louver blades",xa+.22,xa+.45,y,y+.13,z1+.32,z2-.31,"steel","Primary",false)
  end
 end
end
b("Early exposed south return",21.6,35.05,8.1,22.3,1,2.15,"stone")
b("Missing-corner rear partition",21.4,22.7,8.17,21.14,1.2,12.7,"soffit")
b("Roof plate far wing",15.6,35.7,21.33,22.2,1.18,10.2,"aggregate")
b("Roof rear left lip",12.0,35.7,20.02,21.05,10.2,17.2,"stone")
b("Roof back wing",7.42,35.7,22.0,23.05,17.0,28.66,"aggregate")
b("Roof parapet return",7.52,8.14,23.05,24.46,17.6,28.67,"stone")
b("Roof parapet tail",7.52,35.65,23.05,24.12,27.95,28.69,"stone")
b("Roof plant",23.2,30.4,22.2,26.3,19.5,26.1,"steel")
b("Exhaust head",26.4,28.2,25.8,27.4,21.6,23.2,"oxide")
b("Wind collar",25.95,28.64,27.15,27.48,21.24,23.62,"steel")
-- Frame and diagonal break wraps around facade into a double-height opening.
b("Exposed edge beam return",11.7,22.0,12.95,13.71,9.5,10.21,"pale")
b("Exposed cavity pier",19.3,20.24,.25,19.1,10.20,11.15,"stone")
b("Interior support pier",15.5,16.59,7.71,14.62,11.18,12.22,"pale")
local damageNodes={
 {V(16.7,16.85,4.5),V(16.57,15.94,6.16),1.00},

 {V(9.46,9.67,12.3),V(9.22,8.61,13.46),.93}
}
for j,cut in ipairs(damageNodes)do
 local aa,bb=cut[1],cut[2]
 bar("Separated fracture chunk "..j,aa,bb,cut[3],.69,"aggregate","Primary",false)
 local wedge=make("Angular concrete tear",V(.88,1.04,1.12),CFrame.new(aa)*CFrame.Angles(.45,.41*j,-.31),"pale","Primary",false,"WedgePart")
 for k=0,3 do
  local core=aa:Lerp(bb,k/3)
  local tip=core+V(-rng:NextNumber(.38,.96),-rng:NextNumber(.29,.82),rng:NextNumber(-.31,.33))
  tube("Exposed slab rebar",core,tip,.058,"oxide","Site",false)
 end
end
b("Mezzanine lateral steel",11.95,21.35,8.76,9.03,10.62,10.96,"steel","Primary",true)
b("Mezzanine deep joist",12.51,13.06,13.11,13.66,10.35,18.04,"steel","Primary",true)
b("Mezzanine surviving floor shelf",13.15,21.41,12.95,13.42,10.42,15.07,"soffit","Primary",true)
b("Interior dark header",20.7,22.1,16.63,17.37,3.4,12.86,"soffit","Primary",true)
local ps=V(18.45,12.75,9.43)
local pm=V(10.31,12.75,9.43)
tube("Old discharge header",ps,pm,.72,"steel","Primary",false)
tube("Bent discharge downleg",pm,V(9.58,7.89,8.81),.70,"steel","Primary",false)
tube("Broken discharge neck",V(9.58,7.89,8.81),V(9.04,6.92,8.29),.66,"oxide","Primary",false)
for _,k in ipairs({11.24,13.63,17.82})do
 tube("Pipe flange",V(k-.09,12.75,9.43),V(k+.09,12.75,9.43),.95,"oxide","Wear",false)
end
for j=0,2 do
 b("Mezzanine interrupted safety rail",12.68,12.79,13.43,14.45,10.68+j*1.20,10.78+j*1.20,"oxide","Wear",false)
end
bar("Twisted mezzanine handrail",V(12.70,14.43,10.65),V(12.7,14.28,13.37),.098,.103,"oxide","Wear",false)
-- Fallen fragment follows the fracture and leaves the walking strip clear.
make("Displaced heavy pier",V(1.19,1.2,5.85),CFrame.lookAt(V(4.56,.10,8.4),V(6.9,.25,10.8)),"stone","Site",true)
make("Fallen roof panel",V(4.6,.60,3.2),CFrame.new(4.46,.11,10.2)*CFrame.Angles(-.14,-.38,.10),"aggregate","Site",true)
-- Quiet neighbor: regular brick rhythm, far lower than the collapsed annex.
b("Neighbor backing",-30.5,-25,0,14.8,-2,23,"old")
b("Neighbor low roof",-30.8,-13.2,12.85,13.57,-2.7,23.7,"aggregate")
b("Neighbor corner return",-30.4,-13.34,0,13.22,-2.2,-.75,"old")
b("Neighbor tail return",-30.4,-13.34,0,13.22,22.2,23.4,"old")
b("Neighbor street parapet",-13.85,-13.1,13.32,14.03,-2.5,23.5,"stone")
for i=0,3 do
 local z=2+6.05*i
 b("Brick pier",-14.63,-12.78,0,12.86,z-.82,z+.76,"old")
 b("Deep quiet shop pocket",-18.2,-17.82,.36,5.9,z+.52,z+4.9,"black")
 b("Upper masonry lintel",-14.62,-12.91,8.83,9.29,z+.69,z+4.84,"stone")
 b("Upper window pocket",-14.88,-14.54,6.6,8.86,z+.75,z+4.75,"window")
 b("Plain projecting sill",-14.68,-12.63,6.38,6.63,z+.68,z+4.81,"pale")
end
-- A low service arcade compresses the entry; the notch opens above it.
b("Entry arcade depth",-31,3.2,6.22,6.75,-17.0,-12.65,"aggregate")
for _,x in ipairs({-15.0,2.9})do b("Entry arcade pier",x-.58,x+.58,0,6.15,-16.4,-15.2,"stone") end
b("Low entry beam",-18,3.52,5.91,6.26,-16.25,-15.25,"soffit")

-- Mid-size story details follow the water and the utilities instead of covering every bay.
for i=0,12 do
 local y=2.0+i*.25
 if i%3~=1 then
  b("Buckled shutter rib",15.43-i*.013,15.73-i*.012,y,y+.095,4.23,8.88,"oxide","Wear",false)
 end
end
for k=1,3 do
 local z=12.9+k*.34
 tube("Hatch return pipe",V(15.3,3.7,z),V(15.3,.4,z),.19,"oxide","Wear",false)
 tube("Hatch return pipe bend",V(15.3,.4,z),V(12.85,.4,z),.19,"steel","Wear",false)
end
b("Flood stain under hatches",15.88,15.911,.39,1.05,10.2,19.65,"algae","Wear",false)
b("Flood stain side",7.89,7.941,.36,1.09,11.7,12.89,"algae","Wear",false)
b("Flood line at quay",-1.02,-.99,-.11,.08,-10.97,27.0,"algae","Wear",false)
for _,z in ipairs({4.1,21.7})do
 b("Drain channel",-5.86,-5.06,.346,.362,z-.83,z+.83,"black","Wear",false)
 for i=0,7 do b("Drain iron bar",-5.87,-5.05,.366,.421,z-.77+i*.22,z-.68+i*.22,"oxide","Wear",false) end
end
local hatchLight=b("Single destination fixture",17.4,17.66,4.88,5.04,22.00,22.94,"glow","Finishing",false)
local warm=Instance.new("PointLight",hatchLight)
warm.Name="Single pale lamp";warm.Color=C(237,219,161);warm.Range=13;warm.Brightness=2.6;warm.Shadows=true
b("Protective lamp shroud",17.45,17.95,5.04,5.24,21.91,23.01,"oxide","Finishing",false)
local function faceLabel(parent,name,text,face,ink)
 local surf=Instance.new("SurfaceGui",parent);surf.Name=name;surf.Face=face;surf.SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud;surf.PixelsPerStud=36;surf.LightInfluence=.48
 local l=Instance.new("TextLabel",surf);l.Font=Enum.Font.GothamBold;l.TextScaled=true;l.TextColor3=ink;l.BackgroundTransparency=1;l.Size=UDim2.fromScale(1,1);l.Text=text
end
for _,lane in ipairs({19.76,26.12}) do
 b("Return landing dry nosing",-.64,8.04,.322,.383,lane,lane+.13,"pale","Finishing",false)
end
b("Warm landing dry inset",.27,6.94,.323,.349,20.02,25.84,"dry","Finishing",false)
b("Terminated curb stop",-.63,-.32,-.1,.39,26.2,27.05,"curb","Site")
local s=b("Floodwall service stencil",15.885,15.948,5.48,6.02,20.83,24.91,"black","Finishing",false)
faceLabel(s,"Stencilled utility ID","PUMP ANNEX   /   06",Enum.NormalId.Left,C(199,189,150))
local c=b("Gate edge height plate",8.51,8.56,2.6,3.25,24.2,25.39,"black","Finishing",false)
faceLabel(c,"Gate height","DRY ENTRY",Enum.NormalId.Right,C(194,187,138))
for i=0,12 do
 local z=11.66+(i%6)*.194
 local x=i<6 and 7.885 or 7.89
 local y=i<6 and 4.97 or 3.65
 b("Local limescale drip",x-.015,x,y-rng:NextNumber(.6,1.32),y,z,z+rng:NextNumber(.06,.11),i%4==0 and "mineral" or "dirt","Finishing",false)
end
for i=0,9 do
 local z=20.31+rng:NextNumber(0,4.8)
 local top=rng:NextNumber(.71,1.78)
 b("Waterline bloom",15.82,15.85,.63,top,z,z+rng:NextNumber(.11,.39),i%4==1 and "mineral" or "algae","Finishing",false)
end
for _,rubble in ipairs({{4.16,7.2,13},{5.65,3.1,11},{9.6,9.4,8},{.82,17.1,7}})do
 for i=1,rubble[3] do
  local x=rubble[1]+rng:NextNumber(-1.05,1.05)
  local z=rubble[2]+rng:NextNumber(-1.8,1.7)
  local h=rng:NextNumber(.13,.36)
  make("Local displaced rubble",V(rng:NextNumber(.15,.66),h,rng:NextNumber(.19,.60)),CFrame.new(x,-.21+h*.45,z)*CFrame.Angles(.14,rng:NextNumber(-3.1,3.1),.12),i%3==0 and "old" or "aggregate","Wear",false)
 end
end
local function vine(start,h,direction)
 local prev=start
 for i=1,11 do
  local v=start+V(-.14,-(h*i/11),direction*i*.16+math.sin(i*1.01)*.16)
  tube("Attached moss stem",prev,v,.047,"moss","Finishing",false)
  for _,s in ipairs({-1,1})do
   local cp=v+V(-.07,.025,s*.12)
   make("Bent local moss growth",V(.05,.14,.31),CFrame.new(cp)*CFrame.Angles(.30*s,.34,s*.46),"moss","Finishing",false)
  end
  prev=v
 end
end
vine(V(7.73,23.65,19.38),7.7,1)
vine(V(7.76,22.85,20.07),4.1,-1)
vine(V(7.87,6.14,12.33),4.4,1)
vine(V(15.78,5.10,14.15),1.6,1)
for i=0,8 do
 local z=17.4+i*.36
 b("Raised curb route wear",-5.87,-5.64,.346,.357,z,z+.21,"mineral","Finishing",false)
end
for z=14,23,2.5 do
 b("Dry-route curb nose",-.69,-.38,.399,.421,z,z+1.45,"pale","Finishing",false)
end
-- Short reflections are localized to the recessed puddle; never painted over the walking line.
for k=1,19 do
 local xx=rng:NextNumber(.28,5.8)
 local zz=rng:NextNumber(11.8,26.2)
 local p=make("Wet apron sheen",V(rng:NextNumber(.18,1.36),.019,rng:NextNumber(.7,2.1)),CFrame.new(xx,-.365,zz)*CFrame.Angles(0,rng:NextNumber(-.4,.4),0),"water","Finishing",false)
 p.Color=C(61,71,54);p.Reflectance=.075
end
b("Far concrete service enclosure",-22,30,-1.15,4.6,40.6,42.1,"aggregate","Wear",false)
b("Far enclosure capping",-22.17,30.22,4.55,4.88,40.43,42.23,"soffit","Wear",false)
for _,x in ipairs({-19,-9.2,2,13.7,25.2}) do
 b("Weathered enclosure pier",x-.34,x+.32,-.07,4.94,40.32,41.7,"stone","Wear",false)
end
b("Neighbor low street plinth",-13.56,-12.65,.09,.48,-1.9,23.16,"aggregate","Wear",false)
b("Neighbor interruption entry nose",-17.99,-13.1,.0,.30,8.71,13.3,"stone","Wear",false)
b("Neighbor intact transom",-14.86,-13.68,3.88,4.29,9.17,12.89,"aggregate","Wear",false)
for _,z in ipairs({9.25,12.72})do b("Neighbor recessed lower jamb",-16.4,-15.76,.4,4.2,z,z+.18,"steel","Wear",false) end
-- A perimeter of working street buildings, not freestanding skyline boxes.
-- Everything is behind the playable court; preserve the entire avatar/camera benchmark.
b("Opposing pumphouse base",-15.6,-12.77,0,2.10,-2.15,23.2,"old")
b("Opposing continuous window apron",-15.1,-12.86,5.38,6.31,-2.15,23.2,"old")
b("Opposing low masonry crown",-15.1,-12.77,9.25,12.88,-2.15,23.2,"old")
b("Opposing raised utility loft",-23,-13.9,13.28,18.18,12.5,23.3,"aggregate")
b("Opposing loft coping",-23.3,-13.61,18.14,18.52,12.25,23.59,"old")
for _,zz in ipairs({13.4,16.7,20.0}) do
 b("Loft sealed vent niche",-13.96,-13.69,15.0,16.12,zz,zz+2.0,"black","Wear",false)
 b("Loft lintel",-14.02,-13.38,16.06,16.34,zz-.08,zz+2.08,"aggregate","Wear",false)
end
local function row(prefix,z0,z1,slots,near)
 for i,t in ipairs(slots) do
  local x0,x1,h=t[1],t[2],t[3]
  local front=near and z0 or z1
  local sign=near and -1 or 1
  local xmid=(x0+x1)/2
  b(prefix.." masonry "..i,x0,x1,-1.23,h,z0,z1,i%2==0 and "aggregate" or "old","Wear",false)
  b(prefix.." cap "..i,x0-.26,x1+.24,h,h+.36,z0-.27,z1+.27,"edge","Wear",false)
  b(prefix.." setback "..i,x0+1.6,x1-1.8,h+.36,h+1.10+i%3,z0+2,z1-1.5,"soffit","Wear",false)
  for j=0,2 do
   local x=xmid-3.2+j*2.48
   local za,zb=math.min(front,front+.16*sign),math.max(front,front+.16*sign)
   b(prefix.." old clerestory",x,x+1.83,5.32,6.48,za,zb,"window","Wear",false)
   b(prefix.." clerestory sill",x-.10,x+1.93,5.14,5.34,za-.17,zb+.17,"aggregate","Wear",false)
  end
 end
end
row("North service court",43.0,55.5,{{-45,-25,8},{-25,-8,14},{-8,7,9},{7,26,17},{26,47,11},{47,72,14}},true)
row("South mechanical street",-38.2,-29.5,{{-25,-9,11},{-9,7,7.7},{7,23,13.2},{23,43,9.8},{43,66,14.6}},false)
b("East enclosing brick workshops",45,53,-1.25,10.6,-31,44,"old","Wear",false)
b("East rhythm string course",44.7,45.5,7.0,7.33,-31,44,"aggregate","Wear",false)
for _,zz in ipairs({-27,-15,-3,9,21,33}) do
 b("East workshop masonry pier",44.14,45.2,-.3,11.1,zz,zz+.89,"aggregate","Wear",false)
 b("East blind transom",44.81,45.04,5.03,6.72,zz+2,zz+6.45,"window","Wear",false)
end
b("East central stepped roof",45,52,10.6,15.8,6,29,"aggregate","Wear",false)
b("Far overlapping east housing mass A",68,85,-1.22,22.5,-48,3,"far","Wear",false)
b("Far overlapping east housing mass B",75,88,-1.22,26.6,-17,48,"far","Wear",false)
b("Far overlapping east housing mass C",88,108,-1.22,17.8,12,60,"far","Wear",false)
b("Opposite far terrace at southwest",-46,-25,-1.22,16.6,-48,-38,"far","Wear",false)
b("Opposite nearer quiet screen",-25,-14,-1.15,7.88,-27,-19,"old","Wear",false)
-- Damp finishes flow from the real water edge; do not trim the clean walking envelope.
b("Wet concrete foundation at basin",6.91,7.01,-.46,-.04,.35,19.64,"wet","Finishing",false)
b("Drowned curb smooth band",-.355,-.320,-.458,-.119,-10.15,19.62,"wet","Finishing",false)
b("Bridge wet edge south",-.35,6.95,-.46,-.12,19.61,19.66,"wet","Finishing",false)
b("Dry recessed arcade underside",7.5,15.9,7.385,7.398,12.51,26.5,"sheltered","Finishing",false)
for k=1,14 do
 local zz=.57+k*1.27
 local hh=.15+(k*11%9)*.032
 b("Irregular shore damp cap",6.884,6.923,-.31,-.3+hh,zz,zz+.86+(k%3)*.12,"wet","Finishing",false)
end
for k=1,12 do
 local zz=1+k*1.34
 local x=6.65-(k*13%7)*.10
 make("Silt and chipped aggregate at bank",V(.26+(k%4)*.11,.07,.20+(k%3)*.15),
 CFrame.new(x,-.33,zz)*CFrame.Angles(0,k*.61,.08),"edge","Finishing",false)
end
for _,q in ipairs({{6.59,2.67},{6.61,12.66},{5.89,16.34}}) do
 for j=1,5 do
  local at=V(q[1]+(j-3)*.06,-.36,q[2]+(j%3)*.10)
  bar("Waterline reed shoots",at,at+V((j-3)*.14,.31+(j%3)*.15,(j%2==0 and 1 or -1)*.19),.037,.043,"moss","Finishing",false)
 end
end

local spawn=Instance.new("SpawnLocation",stage);spawn.Name="Floodgate entry spawn";spawn.Anchored=true;spawn.CanCollide=false;spawn.Transparency=1;spawn.Size=V(3,.2,3)
spawn.Neutral=true;spawn.Duration=0;spawn.CFrame=CFrame.new(-7,.15,-27)*CFrame.Angles(0,math.pi,0)
local function env(cl,t)
 local v=Instance.new(cl)
 for k,prop in pairs(t)do v[k]=prop end
 v.Parent=L
 return v
end
local a=env("Atmosphere",{Glare=0,Offset=.06})
local grade=env("ColorCorrectionEffect",{TintColor=C(239,244,226),Saturation=-.2})
local bloom=env("BloomEffect",{Intensity=.045,Size=11,Threshold=1.9})
local clouds=Instance.new("Clouds",W.Terrain);clouds.Cover=.96;clouds.Density=.94
local function presentation(i)
 stage:SetAttribute("Phase",i)
 local clay=i==1
 L.ClockTime=15.4;L.GlobalShadows=true;L.Brightness=i==3 and 2.22 or 2.03
 L.ExposureCompensation=clay and .08 or i==2 and .04 or .24
 L.OutdoorAmbient=clay and C(146,145,135) or i==2 and C(110,119,104) or C(147,151,137)
 L.Ambient=clay and C(137,134,129) or i==2 and C(95,110,93) or C(139,143,127)
 L.ColorShift_Top=clay and C(232,232,227) or C(216,224,198)
 L.EnvironmentDiffuseScale=.47;L.EnvironmentSpecularScale=i==3 and .37 or .24
 clouds.Color=clay and C(154,156,151) or i==2 and C(82,98,79) or C(108,118,102)
 a.Color=clay and C(182,186,180) or C(141,157,130)
 a.Decay=clay and C(158,157,153) or C(121,140,115)
 a.Density=clay and .17 or i==2 and .38 or .32
 a.Haze=clay and .45 or i==2 and 2.0 or 1.55
 grade.TintColor=clay and C(243,240,236) or C(230,237,218)
 grade.Saturation=clay and -.86 or -.25;grade.Contrast=i==3 and .058 or .11
 warm.Enabled=i==3;bloom.Enabled=i==3
 for _,t in ipairs(all)do
  local p,m,g=t[1],t[2],t[3]
  local show=g=="Primary" or g=="Site" or g=="Wear" and not clay or g=="Finishing" and i==3
  p.Transparency=show and 0 or 1
  if clay then
   local mono=m=="water" and C(96,97,95) or g=="Primary" and C(151,147,141) or C(130,129,124)
   p.Color=mono;p.Material=Enum.Material.SmoothPlastic
  else p.Color=Palette[m][1];p.Material=Palette[m][2] end
  if m=="water" and not clay then p.Reflectance=i==3 and .095 or .047 else p.Reflectance=0 end
  for _,v in ipairs(p:GetChildren())do if v:IsA("SurfaceGui") then v.Enabled=show end end
 end
end
presentation(3)
local ctl=Instance.new("RemoteEvent",R);ctl.Name="FloodgatePhase"
ctl.OnServerEvent:Connect(function(_,n)if n==1 or n==2 or n==3 then presentation(n) end end)
task.delay(5,function()
 local ray=RaycastParams.new()
 ray.FilterType=Enum.RaycastFilterType.Include;ray.FilterDescendantsInstances={stage}
 local hits=0;local dry=0
 for z=-10,28,2 do
  local result=W:Raycast(V(-3.45,1,z),V(0,-3,0),ray)
  if result and result.Instance.CanCollide and math.abs(result.Position.Y-.34)<.02 then dry+=1 end
  if not W:Raycast(V(-3.45,2,z),V(0,3.3,0),ray) then hits+=1 end
 end
 local function test(f,t)
  local ps=game:GetService("PathfindingService"):CreatePath({AgentRadius=1.4,AgentHeight=4.5,AgentCanJump=false})
  local ok=pcall(ps.ComputeAsync,ps,f,t)
  return ok and ps.Status.Name.."/"..#ps:GetWaypoints() or "error"
 end
 local source=V(-3.45,2,-21)
 local goal=V(14.35,2.4,22.7)
 local route=test(source,goal);local reverse=test(goal,source)
 local msg=("Dry contacts %d/20  /  Headroom %d/20  /  Out %s  /  Back %s"):format(dry,hits,route,reverse)
 stage:SetAttribute("Probe",msg)
 print("[FLOODGATE ENGINE] "..msg.." / Parts "..#all)
end)

