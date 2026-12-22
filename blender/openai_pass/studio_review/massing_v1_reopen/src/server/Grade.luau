-- Visual boundary massing only. Spawn, lot and road grids are unaltered.
-- Original deck perimeter is +/-360. New grade is 120 studs max beyond it.
local Grade={}
function Grade.build(root,C,st)
 local f=Instance.new("Folder")
 f.Name="Nonplayable edge grade";f.Parent=root
 local V=Vector3.new
 local asphalt=require(game:GetService("ReplicatedStorage").Shared.LookConfig).palette.ground
 local function part(name,s,c,m,col,form)
  local p=Instance.new(form or "Part");p.Name=name;p.Anchored=true;p.CanCollide=false;p.CanTouch=false;p.CanQuery=false
  p.Size=s;p.CFrame=c;p.Color=col;p.Material=m;p.TopSurface=Enum.SurfaceType.Smooth;p.BottomSurface=Enum.SurfaceType.Smooth;p.Parent=f
  return p
 end
 local half=360
 local step=C.tile
 local target=half+step*3
 local eps=.027
 local function flat(x1,x2,z1,z2,name)
  part(name,V(x2-x1,3.9,z2-z1),CFrame.new((x1+x2)/2,-1.95-eps,(z1+z2)/2),Enum.Material.Asphalt,asphalt)
 end
 flat(-target,target,half,target,"Extended continuous neutral grade north")
 flat(-target,target,-target,-half,"Extended continuous neutral grade south")
 flat(-target,-half,-half,half,"Extended continuous neutral grade west")
 flat(half,target,-half,half,"Extended continuous neutral grade east")
 local axis=st.side=="x" and "Z" or "X"
 local function cf(x,y,z) return axis=="Z" and CFrame.new(x,y,z) or CFrame.new(z,y,-x)*CFrame.Angles(0,math.pi/2,0) end
 -- Two low non-occupied landform ribbons beyond road and ramp endpoints.
 -- Overlapping neutral grade wedges occlude the actual terrain cut in the locked views.
 for _,side in ipairs({-1,1}) do
  for i=-8,8 do
   local x=st.axis+i*step*.55
   if math.abs(x)+step*.29<=target then
    local ridge=8.5+math.noise(i*.38,side*1.2)*3.6
    local line=half+step*1.35+math.noise(i*.27,side*2.9)*7
    local depth=step*1.25
    local yaw=side<0 and math.pi or 0
    local col=Color3.fromRGB(66,69,60)
    local base=cf(x,ridge*.5-.026,line*side)*CFrame.Angles(0,yaw,0)
    part("Sloped grounded boundary return",V(step*.58,ridge,depth),base,Enum.Material.Concrete,col,"WedgePart")
    part("Graded backslope support",V(step*.58,ridge*.67,depth*.55),cf(x,ridge*.67/2-.026,(line+depth*.43)*side),Enum.Material.Concrete,col)
   end
  end
 end
 return f
end
return Grade