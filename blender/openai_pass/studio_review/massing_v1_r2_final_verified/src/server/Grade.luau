-- Low grounded terraces outside the active city. Two stepped, hooked landforms; not a backdrop wall.
local Grade={}
function Grade.build(root,C,st)
 local f=Instance.new("Folder")
 f.Name="Nonplayable edge grade"; f.Parent=root
 local V=Vector3.new
 local asphalt=require(game:GetService("ReplicatedStorage").Shared.LookConfig).palette.ground
 local function part(name,s,c,col,form,material)
  local p=Instance.new(form or "Part"); p.Name=name; p.Anchored=true
  p.CanCollide=false; p.CanTouch=false; p.CanQuery=false
  p.Size=s; p.CFrame=c; p.Color=col; p.Material=material or Enum.Material.Concrete
  p.TopSurface=Enum.SurfaceType.Smooth; p.BottomSurface=Enum.SurfaceType.Smooth; p.Parent=f
 end
 local half,step=360,C.tile
 local target=half+step*3
 local function flat(x1,x2,z1,z2)
  part("Continuous neutral approach grade",V(x2-x1,3.9,z2-z1),CFrame.new((x1+x2)/2,-1.977,(z1+z2)/2),asphalt,"Part",Enum.Material.Asphalt)
 end
 flat(-target,target,half,target); flat(-target,target,-target,-half)
 flat(-target,-half,-half,half); flat(half,target,-half,half)
 local function cf(x,y,z) return st.side=="x" and CFrame.new(x,y,z) or CFrame.new(z,y,-x)*CFrame.Angles(0,math.pi/2,0) end
 local function slope(x,z,width,depth,crest,yaw,name,col)
  local c=cf(x,crest*.5-.03,z)*CFrame.Angles(0,yaw,0)
  part(name,V(width,crest,depth),c,col,"WedgePart")
 end
 -- At cross-axis ends the next overlapping step comes toward camera, folding
 -- each contour into the adjoining corner. No new road, collision or active plot.
 for _,side in ipairs({-1,1}) do
  local yaw=side<0 and math.pi or 0
  local bands=20
  local span=(target*2)/bands
  for i=1,bands do
   local x=-target+(i-.5)*span
   local corner=math.clamp((math.abs(x)-step*3.2)/(step*7),0,1)
   local fold=step*.32*math.noise(i*.21,side*1.7)
   local attach=half+step*(1.85-.55*corner)+fold
   local depth=step*1.4
   local rise=12.5+corner*8.5+math.noise(i*.31,side*2.6)*5.6
   local tint=math.floor(math.noise(i*.25,side)*5)
   local col=Color3.fromRGB(69+tint,72+tint,65+tint)
   local width=math.min(span*1.12,2*(target-math.abs(x)))
   slope(x,attach*side,width,depth,rise,yaw,"Long broken rise on continuous grade",col)
   local heel=math.min(target-step*.28,attach+step*.56)
   slope(x,heel*side,width,step*.55,rise*.87,yaw+math.pi,"Grounded back of terrace",col)
  end
  for _,endSide in ipairs({-1,1}) do
   -- Short perpendicular return has separate low shoulder, not a barrier across
   -- the canal sightline. Everything lies on existing new 120-stud margin.
   for j=1,8 do
    local span=half/8
    local z=side*((j-.5)*span)
    local x=endSide*(half+step*(1.65+math.noise(j*.35,side*1.9)*.32))
    local rise=12+math.noise(j*.38,endSide*1.6)*6+5*(j/8)
    local yaw=endSide*math.pi/2
    slope(x,z,span*1.14,step*1.2,rise,yaw,"Terraced side return",Color3.fromRGB(65,69,62))
    slope(x+endSide*step*.37,z,span*1.14,step*.72,rise*.88,yaw+math.pi,"Grounded side backslope",Color3.fromRGB(68,71,64))
   end
  end
 end
 -- A planted earthwork and two grounded service-end forms at the actual road end.
 -- Derived from road width/centerline and existing city span; keep the lane open.
 local roadEnd=C.grid*step*.5
 local direction=-st.sign
 local mirrored=st.sign
 local transverse=st.side=="x" and st.axis or -st.axis
 local function form(offset,start,depth,width,height,cap,style)
  local x=transverse+offset*step*mirrored
  local z=(roadEnd+start*step+depth*.5)*direction
  local ground=Color3.fromRGB(59,65,59)
  local concrete=Color3.fromRGB(64,66,60)
  local head=direction<0 and math.pi or 0
  if style=="earth" then
   slope(x,z,width,depth,height,head,"Grounded shallow road-end rise",ground)
   slope(x,z+depth*.33*direction,width*.83,depth*.43,height*.78,head+math.pi,"Earthwork backslope",ground)
  else
   part("Low terminal context mass",V(width,height,depth),cf(x,height*.5-.027,z),concrete)
   part("Back-set top on terminal mass",V(width*.68,cap,depth*.60),cf(x+width*.10*mirrored,height+cap*.5-.027,z+depth*.15*direction),Color3.fromRGB(68,69,61))
   slope(x,z-depth*.43*direction,width*1.02,depth*.51,height*.27,head,"Deep grounded grade apron",ground)
  end
 end
 form(-1.32,.18,step*.80,step*1.25,step*.36,step*.09,"service")
 form(1.82,.39,step*1.12,step*1.57,step*.23,step*.07,"service")
 form(.13,1.17,step*2.05,step*1.25,step*.27,0,"earth")
 return f
end
return Grade