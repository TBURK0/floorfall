-- Offline review stand-in only. Preserves original successful-template RNG and hull geometry.
local raw=require(game:GetService("ReplicatedStorage").Shared.OvergrownData)
local T={ok=true,height={}}
local ignore={stem=true,leaf_a=true,leaf_b=true,leaf_c=true,water=true}
for name,defs in pairs(raw) do
 local h=0
 for _,d in ipairs(defs) do if not ignore[d.mat] then h=math.max(h,d.pos.Y+d.size.Y/2) end end
 T.height[name]=h
end
function T.place(plot,name,cf,size)
 local p=Instance.new("Part")
 p.Name="Legacy_27_Stud_Hull";p.Anchored=true;p.CanCollide=true;p.Size=size
 p.CFrame=cf*CFrame.new(0,size.Y/2+.6,0)
 p.Color=Color3.fromRGB(119,117,106);p.Material=Enum.Material.Concrete
 p.Parent=plot;return p
end
return T