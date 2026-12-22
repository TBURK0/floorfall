-- Blender-made detail pieces (blender/hero_kit.py -> uploaded meshes, ids in shared/KitData.luau).
local RS = game:GetService("ReplicatedStorage")
local AssetService = game:GetService("AssetService")
local Data = require(RS.Shared.KitData)

local Kit = { ok = false }
local tpl = {} -- [piece] = { {part=, def=} }

local function shade(c, k) return Color3.new(c.R * k, c.G * k, c.B * k) end

function Kit.load()
	local good = true
	for piece, defs in Data do
		tpl[piece] = {}
		for _, def in defs do
			local ok, mp = pcall(AssetService.CreateMeshPartAsync, AssetService, Content.fromUri(def.id))
			if ok then
				mp.Anchored, mp.CanCollide, mp.CastShadow = true, false, false
				table.insert(tpl[piece], { part = mp, def = def })
			else
				warn("Kit mesh failed", piece, def.id, mp)
				good = false
			end
		end
	end
	Kit.ok = good
	return good
end

-- opt: tone (wall color), glow (neon color)
function Kit.place(parent, piece, cf, opt)
	local list = tpl[piece]
	if not list then return end
	local tone = opt.tone or Color3.fromRGB(60, 62, 66)
	for _, e in list do
		local p, m = e.part:Clone(), e.def.mat
		p.Size, p.CFrame = e.def.size, cf * CFrame.new(e.def.pos)
		if m == "wall" then p.Color, p.Material = tone, Enum.Material.Concrete
		elseif m == "trim" then p.Color, p.Material = shade(tone, 0.6), Enum.Material.Concrete
		elseif m == "metal" then p.Color, p.Material = Color3.fromRGB(24, 26, 30), Enum.Material.Metal
		elseif m == "rust" then p.Color, p.Material = opt.rust or Color3.fromRGB(96, 52, 30), Enum.Material.CorrodedMetal
		elseif m == "glass" then p.Color, p.Material, p.Reflectance = Color3.fromRGB(14, 24, 34), Enum.Material.SmoothPlastic, 0.25
		elseif m == "ac" then p.Color, p.Material = Color3.fromRGB(140, 142, 146), Enum.Material.Metal
		else p.Color, p.Material = opt.glow or Color3.fromRGB(255, 160, 60), Enum.Material.Neon end -- cyan/warm/mag/red
		p.Parent = parent
	end
end

return Kit
