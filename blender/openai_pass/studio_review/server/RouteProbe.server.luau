local Path=game:GetService("PathfindingService")
local city=workspace:WaitForChild("FLOORFALL_LOCAL_REVIEW")
task.wait(6)
local p=RaycastParams.new(); p.FilterType=Enum.RaycastFilterType.Include; p.FilterDescendantsInstances={city}
local V=Vector3.new
local road,steps=0,0
for z=-60,66,6 do
 local h=workspace:Raycast(V(0,4,z),V(0,-9,0),p)
 if h and h.Instance.CanCollide and math.abs(h.Position.Y)<.06 then road+=1 end
end
for i=1,16 do
 local h=workspace:Raycast(V(11,10,-9+i*1.02),V(0,-12,0),p)
 if h and h.Instance.CanCollide and math.abs(h.Position.Y-i*.48)<.06 then steps+=1 end
end
local function trip(from,to,radius)
 local result=Path:CreatePath({AgentRadius=radius or 1.8,AgentHeight=4.5,AgentCanJump=false})
 local ok,e=pcall(result.ComputeAsync,result,from,to)
 if not ok then return "error:"..tostring(e) end
 return result.Status.Name.."/"..#result:GetWaypoints()
end
print(("[FLOORFALL PROBE] road=%d/22 treads=%d/16 groundPath=%s scaffoldPath=%s"):format(road,steps,trip(V(0,2,-59),V(0,2,68)),trip(V(11,2,-11),V(11,9,12),1.65)))

