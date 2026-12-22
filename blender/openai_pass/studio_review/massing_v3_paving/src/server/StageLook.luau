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
 local function apply(on)
  for _,c in ipairs(changes) do
   for key,value in pairs(on and c.new or c.old) do c.target[key]=value end
  end
 end
 local function values()
  return {clock=L.ClockTime,brightness=L.Brightness,spec=L.EnvironmentSpecularScale,
   density=a.Density,haze=a.Haze,roadCount=roads,puddleCount=puddles,
   roadColor="100:98:90",surface="Coarse Concrete .065; preexisting separated puddles .12-.174"}
 end
 return apply,values
end
return Stage
