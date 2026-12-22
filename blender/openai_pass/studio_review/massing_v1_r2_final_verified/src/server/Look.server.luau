-- G2 look-dev: lighting, post effects, arena dressing. Pure visuals; no gameplay logic.
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local L = require(RS.Shared.LookConfig)
local P = L.palette

for k, v in L.light do Lighting[k] = v end
Lighting.GlobalShadows = true

local function fx(class, props)
	local old = Lighting:FindFirstChildOfClass(class)
	if old then old:Destroy() end
	local o = Instance.new(class)
	for k, v in props do o[k] = v end
	o.Parent = Lighting
end
fx("Atmosphere", L.atmosphere)
fx("BloomEffect", L.bloom)
local terrain = workspace.Terrain
local cl = terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds", terrain)
for k, v in L.clouds do cl[k] = v end
fx("ColorCorrectionEffect", L.grade)
fx("SunRaysEffect", { Intensity = 0.05, Spread = 0.4 })

local base = workspace:FindFirstChild("Baseplate")
if base then
	base.Color = P.ground
	base.Material = Enum.Material.Asphalt
end
