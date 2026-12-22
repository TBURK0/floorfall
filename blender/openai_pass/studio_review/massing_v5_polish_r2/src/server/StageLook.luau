-- V3 look only. Captures the inherited V2 photometric/material state and restores it exactly.
local Stage={}
local RGB=Color3.fromRGB
local L=game:GetService("Lighting")
function Stage.build(root,practicalStats)
 local city=assert(root:FindFirstChild("City"))
 local a,b,g
 local deadline=os.clock()+6
 repeat
  a=L:FindFirstChildOfClass("Atmosphere")
  b=L:FindFirstChildOfClass("BloomEffect")
  g=L:FindFirstChildOfClass("ColorCorrectionEffect")
  if not (a and b and g) then task.wait() end
 until (a and b and g) or os.clock()>=deadline
 assert(a and b and g,"Inherited Look did not initialize")
 local changes={}
 local function assign(o,u)
  local old={}
  for key in pairs(u) do old[key]=o[key] end
  changes[#changes+1]={target=o,new=u,old=old}
 end
 assign(L,{ClockTime=17.62,Brightness=1.25,Ambient=RGB(112,115,108),OutdoorAmbient=RGB(121,126,119),
  ExposureCompensation=.19,ColorShift_Top=RGB(175,173,161),EnvironmentDiffuseScale=.68,EnvironmentSpecularScale=.41})
 assign(a,{Density=.34,Offset=.06,Color=RGB(108,124,112),Decay=RGB(68,78,73),Haze=1.9,Glare=0})
 assign(g,{TintColor=RGB(242,242,227),Saturation=-.16,Contrast=.105})
 assign(b,{Intensity=.14,Size=14,Threshold=1.85})
 local roads,puddles=0,0
 for _,p in ipairs(city:GetDescendants()) do
  if p:IsA("BasePart") then
   if p.Name=="RoadX" or p.Name=="RoadZ" then
    assign(p,{Color=RGB(100,98,90),Material=Enum.Material.Concrete,Reflectance=.065})
    roads+=1
   elseif p.Name=="Puddle" then
    local modulation=math.abs(math.floor(p.Position.X*17+p.Position.Z*13))%7
    assign(p,{Color=RGB(28+modulation,32+modulation,32+modulation),Material=Enum.Material.SmoothPlastic,
      Reflectance=.12+modulation*.009,Transparency=.13+modulation*.012})
    puddles+=1
   end
  end
 end
 local patchFolder=Instance.new("Folder")
 patchFolder.Name="V3 local road finish"
 patchFolder.Parent=root
 local marked={}
 local patchParts={}
 local seen={}
 for _,view in ipairs({{x=-11.2,z=-303.2,fx=.142,fz=.9875},{x=0,z=-280,fx=0,fz=-1}}) do
  local best,bestScore=nil,-math.huge
  for _,p in ipairs(city:GetDescendants()) do
   if p:IsA("BasePart") and p.Name=="Puddle" and not seen[p] then
    local dx,dz=p.Position.X-view.x,p.Position.Z-view.z
    local along=dx*view.fx+dz*view.fz
    local side=math.abs(dx*view.fz-dz*view.fx)
    if along>1 and along<46 and side<along*1.5 then
     local score=p.Size.Y*p.Size.Z/(along*along+side*side)
     if score>bestScore then best,bestScore=p,score end
    end
   end
  end
  if best then seen[best]=true;marked[#marked+1]=best;assign(best,{Transparency=1}) end
 end
 local mossMuted=0
 local streetscape=city:FindFirstChild("Streetscape")
 local v=root:FindFirstChild("Views")
 local eye=v and v:GetAttribute("Street")
 if streetscape and typeof(eye)=="CFrame" then
  local candidates={}
  for _,p in ipairs(streetscape:GetChildren()) do
   if p:IsA("BasePart") and p.Name=="Moss" and not p.CanCollide and math.abs(p.Position.Y-.27)<.004 and p.Size.Y<=.055 then
    local pt=eye:PointToObjectSpace(p.Position)
    local depth=-pt.Z
    if depth>2 and depth<=32 and math.abs(pt.X)<depth*1.15 and math.abs(pt.Y)<depth*.64 then
     table.insert(candidates,{part=p,score=p.Size.X*p.Size.Z/(depth*depth)})
    end
   end
  end
  table.sort(candidates,function(a,b)
   if a.score~=b.score then return a.score>b.score end
   local x,z=a.part.Position,b.part.Position
   return x.X<z.X or (x.X==z.X and x.Z<z.Z)
  end)
  for i=1,math.min(3,#candidates) do
   assign(candidates[i].part,{Transparency=1})
   mossMuted+=1
  end
 end
 local ray=RaycastParams.new()
 ray.FilterType=Enum.RaycastFilterType.Include
 local solids={}
 for _,p in ipairs(city:GetDescendants()) do
  if p:IsA("BasePart") and (p.Name=="RoadX" or p.Name=="RoadZ" or p.Name=="Slab") then solids[#solids+1]=p end
 end
 ray.FilterDescendantsInstances=solids
 local function wet(role,pos,normal)
  if role=="Threshold" then return end -- Remove the seven false wet-tape patches, not the practical light.
  local tangent=Vector3.yAxis:Cross(normal)
  for i,shape in ipairs({{.28,-1.52,1.26,.34,-.1},{.14,-.40,1.48,.54,.06},{.35,.59,1.13,.43,-.13},{.24,1.43,.92,.31,.22},{.59,-.75,.86,.22,-.16},{.60,.22,.78,.24,.19},{.70,1.05,.45,.17,.03}}) do
   local x=pos+normal*shape[1]+tangent*shape[2]
   local hit=workspace:Raycast(Vector3.new(x.X,pos.Y+1,x.Z),Vector3.new(0,-4,0),ray)
   local y=hit and hit.Position.Y or pos.Y
   local q=Instance.new("WedgePart")
   q.Name=role.." broken wet seam "..i
   q.Size=Vector3.new(shape[4],.025,shape[3]);q.CFrame=CFrame.lookAt(Vector3.new(x.X,y+.02,x.Z),Vector3.new(x.X,y+.02,x.Z)+tangent)*CFrame.Angles(0,shape[5],0)
   q.Material=Enum.Material.SmoothPlastic
   q.Color=role=="Threshold" and RGB(63,63,56) or RGB(62,68,65)
   q.Reflectance=.25+(i%3)*.07;q.Transparency=1
   q.Anchored=true;q.CanCollide=false;q.CanTouch=false;q.CanQuery=false;q.CastShadow=false;q.Parent=patchFolder
   patchParts[#patchParts+1]=q
  end
 end
 for _,c in ipairs(practicalStats.trace) do
  local aim,n=Vector3.new(table.unpack(c.aim)),Vector3.new(table.unpack(c.normal))
  wet(c.role=="Warm" and "Threshold" or "Curb",Vector3.new(aim.X,.23,aim.Z)+n*1.24,n)
 end

 local function apply(on)
  for i,q in ipairs(patchParts) do q.Transparency=on and (.32 + i%3*.105) or 1 end
  for _,c in ipairs(changes) do
   for key,value in pairs(on and c.new or c.old) do c.target[key]=value end
  end
 end
 local function values()
  return {clock=L.ClockTime,brightness=L.Brightness,spec=L.EnvironmentSpecularScale,
   density=a.Density,haze=a.Haze,roadCount=roads,puddleCount=puddles,
   patchParts=#patchParts,thresholdOverlays=0,groundMossMuted=mossMuted,maxProjection=.0325,mutedOvals=#marked,roadColor="100:98:90",surface="Coarse Concrete .065; preexisting separated puddles .12-.174"}
 end
 return apply,values
end
return Stage
