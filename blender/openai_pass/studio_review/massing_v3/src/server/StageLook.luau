-- V3 look only. Captures the inherited V2 photometric/material state and restores it exactly.
local Stage={}
local RGB=Color3.fromRGB
local L=game:GetService("Lighting")
function Stage.build(root)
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
 assign(L,{ClockTime=19.35,Brightness=1.10,Ambient=RGB(68,72,68),OutdoorAmbient=RGB(78,84,83),
  ExposureCompensation=.16,ColorShift_Top=RGB(212,214,209),EnvironmentDiffuseScale=.52,EnvironmentSpecularScale=.48})
 assign(a,{Density=.36,Offset=.08,Color=RGB(90,108,103),Decay=RGB(50,60,56),Haze=2.0,Glare=0})
 assign(g,{TintColor=RGB(242,242,227),Saturation=-.16,Contrast=.105})
 assign(b,{Intensity=.14,Size=14,Threshold=1.85})
 local roads,puddles=0,0
 for _,p in ipairs(city:GetDescendants()) do
  if p:IsA("BasePart") then
   if p.Name=="RoadX" or p.Name=="RoadZ" then
    assign(p,{Color=RGB(43,46,47),Material=Enum.Material.Asphalt,Reflectance=.025})
    roads+=1
   elseif p.Name=="Puddle" then
    local modulation=math.abs(math.floor(p.Position.X*17+p.Position.Z*13))%7
    assign(p,{Color=RGB(28+modulation,32+modulation,32+modulation),Material=Enum.Material.SmoothPlastic,
      Reflectance=.12+modulation*.009,Transparency=.13+modulation*.012})
    puddles+=1
   end
  end
 end
 local function apply(on)
  for _,c in ipairs(changes) do
   for key,value in pairs(on and c.new or c.old) do c.target[key]=value end
  end
 end
 local function values()
  return {clock=L.ClockTime,brightness=L.Brightness,spec=L.EnvironmentSpecularScale,
   density=a.Density,haze=a.Haze,roadCount=roads,puddleCount=puddles,
   roadColor="43:46:47",surface="Asphalt .025; preexisting separated puddles .12-.174"}
 end
 return apply,values
end
return Stage
