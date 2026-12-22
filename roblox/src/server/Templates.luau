-- Full-plot Blender building templates (blender/templates.py -> shared/TemplateData.luau).
local RS = game:GetService("ReplicatedStorage")
local Data = require(RS.Shared.OvergrownData)

local T = { ok = false, names = {}, fail = 0 }
local tpl = {} -- [name] = { {part, def} }

local function c(r, g, b, m) return { Color3.fromRGB(r, g, b), m } end
local LOOK = { -- non-textured materials; textured ones come from ServerStorage.TexSA
	oldpaint = c(150, 142, 110, Enum.Material.SmoothPlastic),
	fence = c(40, 42, 38, Enum.Material.Metal),
	soot = c(28, 28, 26, Enum.Material.Concrete),
	iron = c(46, 38, 32, Enum.Material.CorrodedMetal),
	dark = c(24, 26, 24, Enum.Material.Concrete),
	darkglass = c(18, 24, 22, Enum.Material.Glass),
	water = c(60, 78, 62, Enum.Material.Glass),
	stem = c(52, 62, 34, Enum.Material.Grass),
	leaf_a = c(66, 92, 38, Enum.Material.Grass),
	leaf_b = c(82, 104, 44, Enum.Material.Grass),
	leaf_c = c(54, 78, 36, Enum.Material.Grass),
	glow_a = c(236, 214, 130, Enum.Material.Neon),
}
local FOLIAGE = { stem = true, leaf_a = true, leaf_b = true, leaf_c = true, water = true }
T.height = {}
function T.load()
	local AssetService = game:GetService("AssetService")
	local TexSA = game:GetService("ServerStorage"):FindFirstChild("TexSA")
	local good, pending = true, 0
	for name, defs in Data do
		tpl[name] = {}
		table.insert(T.names, name)
			local h = 0
			for _, d in defs do if not FOLIAGE[d.mat] then h = math.max(h, d.pos.Y + d.size.Y / 2) end end
			T.height[name] = h
		for i, def in defs do
			pending += 1
			task.spawn(function() -- meshes load in parallel; ~90 sequential loads took over a minute
				local ok, mp = pcall(AssetService.CreateMeshPartAsync, AssetService, Content.fromUri(def.mesh))
				if ok then
					mp.Anchored, mp.CanCollide, mp.CastShadow, mp.Size = true, false, not FOLIAGE[def.mat], def.size
					if def.tex then
						-- SurfaceAppearance.ColorMap is plugin-only: the SAs live in the project (ServerStorage.TexSA)
						local sa = TexSA and TexSA:FindFirstChild((def.mat:gsub("%d+$", "")))
						if sa then sa:Clone().Parent = mp else warn("no TexSA for", def.mat) end
						mp.Material = Enum.Material.SmoothPlastic
					else
						local l = LOOK[def.mat] or LOOK.dark
						mp.Color, mp.Material = l[1], l[2]
					end
					tpl[name][i] = { part = mp, def = def }
				else
					warn("Template mesh failed", name, def.mat, mp)
					good = false
				end
				pending -= 1
			end)
		end
	end
	while pending > 0 do task.wait() end
	table.sort(T.names)
	T.ok = good
	return good
end

-- collide only with a simple footprint box so physics stays cheap
function T.place(parent, name, cf, footprint)
	local list = tpl[name]
	if not list then return end
	local m = Instance.new("Model")
	m.Name = name
	for _, e in pairs(list) do
		local p = e.part:Clone()
		p.CFrame = cf * CFrame.new(e.def.pos)
		p.Parent = m
	end
	if footprint then
		local b = Instance.new("Part")
		b.Name, b.Anchored, b.Transparency, b.Size = "Hull", true, 1, footprint
		b.CFrame = cf * CFrame.new(0, footprint.Y / 2 + 0.6, 0)
		b.Parent = m
	end
	m.Parent = parent
	return m
end

return T
