-- Seeded grid city. City.build(parent, seed, clearSpots) -> { crateSpots, plots }.
-- Same seed = same city. Types/variants live in CityConfig; shapes below are the "kits".
local RS = game:GetService("ReplicatedStorage")
local C = require(RS.Shared.CityConfig)
local Kit = require(script.Parent.Kit)
local Templates = require(script.Parent.Templates)

local FH = C.floorH
local V3, CF = Vector3.new, CFrame.new
local DIRS = { V3(0, 0, -1), V3(0, 0, 1), V3(1, 0, 0), V3(-1, 0, 0) }
local City = {}

-- helpers ----------------------------------------------------------------------
local function mk(f, name, size, cf, color, mat, props)
	local p = Instance.new("Part")
	p.Anchored, p.Name, p.Size, p.CFrame, p.Color = true, name, size, cf, color
	p.Material = mat or Enum.Material.Concrete
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if props then for k, v in props do p[k] = v end end
	p.Parent = f
	return p
end

local function cyl(f, name, base, h, dia, color, mat, props) -- vertical cylinder standing on `base`
	local p = mk(f, name, V3(h, dia, dia), CF(base + V3(0, h / 2, 0)) * CFrame.Angles(0, 0, math.pi / 2), color, mat, props)
	p.Shape = Enum.PartType.Cylinder
	return p
end

local function pick(rng, list) return list[rng:NextInteger(1, #list)] end
local function range(rng, r) return rng:NextNumber(r[1], r[2]) end
local function irange(rng, r) return rng:NextInteger(r[1], r[2]) end
local function shade(c, k) return Color3.new(c.R * k, c.G * k, c.B * k) end

local function glyphs(s) -- split a UTF-8 string into stacked lines
	local t = {}
	for _, cp in utf8.codes(s) do table.insert(t, utf8.char(cp)) end
	return table.concat(t, "\n")
end

local function signText(rng, vertical)
	local s = (rng:NextNumber() < 0.55) and pick(rng, C.kanji) or pick(rng, C.latin)
	return vertical and glyphs(s) or s
end

local function gui(part, face, text, color)
	local g = Instance.new("SurfaceGui")
	g.Face, g.LightInfluence, g.Brightness = face, 0, 2
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 30
	g.Parent = part
	local t = Instance.new("TextLabel")
	t.Size, t.BackgroundTransparency, t.Text, t.TextColor3 = UDim2.fromScale(1, 1), 1, text, color
	t.TextScaled, t.Font = true, Enum.Font.GothamBold
	t.Parent = g
end

-- context-bound dressing ----------------------------------------------------------
local function lamp(ctx, part, color, range_)
	if ctx.state.lights <= 0 then return end
	ctx.state.lights -= 1
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = color, range_ or 16, 1.6, false
	l.Parent = part
end

local function bladeSign(ctx, pos, n, hue)
	local rng, f = ctx.rng, ctx.f
	local h = rng:NextNumber(6, 11)
	local t = V3(-n.Z, 0, n.X) -- along the street
	local cf = CFrame.lookAt(pos, pos + t)
	mk(f, "SignFrame", V3(3.6, h + 0.6, 0.3), cf, hue, Enum.Material.Neon)
	local plate = mk(f, "SignPlate", V3(3, h, 0.7), cf, C.dark, Enum.Material.Metal)
	local txt = signText(rng, true)
	gui(plate, Enum.NormalId.Front, txt, hue)
	gui(plate, Enum.NormalId.Back, txt, hue)
	mk(f, "Bracket", V3(0.3, 0.3, 1.8), CFrame.lookAt(pos - n * 0.9, pos), C.dark, Enum.Material.Metal)
	if rng:NextNumber() < 0.3 then lamp(ctx, plate, hue, 18) end
end

local function flatSign(ctx, pos, n, w, hue)
	local f = ctx.f
	local cf = CFrame.lookAt(pos, pos + n)
	mk(f, "SignFrame", V3(w + 0.5, 4.5, 0.3), cf, hue, Enum.Material.Neon)
	local plate = mk(f, "SignPlate", V3(w, 4, 0.6), cf, C.dark, Enum.Material.Metal)
	gui(plate, Enum.NormalId.Front, signText(ctx.rng, false), hue)
end

local function cable(f, a, b)
	local len = (b - a).Magnitude
	if len < 1 then return end
	mk(f, "Cable", V3(0.12, 0.12, len), CFrame.lookAt((a + b) / 2, b), C.dark, Enum.Material.Metal, { CanCollide = false })
end

local function steam(f, pos)
	local v = mk(f, "Vent", V3(1.6, 1, 1.6), CF(pos), C.dark, Enum.Material.Metal)
	local e = Instance.new("ParticleEmitter")
	e.Rate, e.Lifetime, e.Speed = 7, NumberRange.new(2, 4), NumberRange.new(3, 6)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 6) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1) })
	e.Color = ColorSequence.new(Color3.fromRGB(170, 185, 195))
	e.Acceleration = V3(0, 2, 0)
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = v
end

-- facade windows. mode: lit | grid | none
local function windows(ctx, cx, cz, w, d, y0, floors, mode, faces)
	if mode == "none" then return end
	local f, rng = ctx.f, ctx.rng
	for _, i in faces do
		local n = DIRS[i]
		local fw = (i <= 2) and w or d
		local half = (i <= 2) and d / 2 or w / 2
		for fl = 0, floors - 1 do
			local c = V3(cx, y0 + fl * FH + FH * 0.55, cz) + n * (half + 0.06)
			local cf = CFrame.lookAt(c, c + n)
			if mode == "grid" then
				local cols = math.max(2, math.floor(fw / 3.2))
				for k = 1, cols do
					if rng:NextNumber() < 0.4 then
						local ox = (k - (cols + 1) / 2) * (fw / cols)
						mk(f, "Cap", V3(fw / cols * 0.45, FH * 0.3, 0.3), cf * CF(ox, 0, -0.05), ctx.lit, Enum.Material.Neon)
					end
				end
			else
				mk(f, "Win", V3(fw * 0.86, FH * 0.42, 0.25), cf, Color3.fromRGB(16, 22, 30), Enum.Material.SmoothPlastic)
				for _ = 1, 2 do
					if rng:NextNumber() < 0.3 then
						local sw = fw * rng:NextNumber(0.08, 0.22)
						local ox = rng:NextNumber(-fw * 0.4, fw * 0.4)
						mk(f, "Lit", V3(sw, FH * 0.36, 0.2), cf * CF(ox, 0, -0.08), (rng:NextNumber() < 0.7) and ctx.lit or C.litCool, Enum.Material.Neon)
					end
				end
			end
		end
	end
end

local function shopfront(ctx, cx, cz, w, d, i, y0, hue)
	local f, rng = ctx.f, ctx.rng
	local n = DIRS[i]
	local fw = (i <= 2) and w or d
	local half = (i <= 2) and d / 2 or w / 2
	local c = V3(cx, y0 + 1.7, cz) + n * (half + 0.1)
	local cf = CFrame.lookAt(c, c + n)
	mk(f, "Shop", V3(fw * 0.8, 3.2, 0.3), cf, C.dark, Enum.Material.Metal)
	for _ = 1, rng:NextInteger(1, 3) do
		local sw = fw * rng:NextNumber(0.1, 0.25)
		mk(f, "ShopLit", V3(sw, 2.2, 0.2), cf * CF(rng:NextNumber(-fw * 0.35, fw * 0.35), 0, -0.1), (rng:NextNumber() < 0.5) and hue or ctx.lit, Enum.Material.Neon)
	end
	local ac = CFrame.lookAt(c + n * 1.4 + V3(0, 2, 0), c + n * 1.4 + V3(0, 2, 0) + n) * CFrame.Angles(math.rad(18), 0, 0)
	mk(f, "Awning", V3(fw * 0.82, 0.25, 3.2), ac, shade(hue, 0.45), Enum.Material.Fabric)
end

local function roofKit(ctx, cx, cz, w, d, y, kind, hue)
	local f, rng = ctx.f, ctx.rng
	local function spot(m) return V3(cx + rng:NextNumber(-w / 2 + m, w / 2 - m), y, cz + rng:NextNumber(-d / 2 + m, d / 2 - m)) end
	if kind == "antennas" then
		local tall
		for _ = 1, rng:NextInteger(2, 4) do
			local h = rng:NextNumber(6, 16)
			local p = spot(1)
			cyl(f, "Antenna", p, h, 0.4, C.dark, Enum.Material.Metal)
			if not tall or h > tall.h then tall = { h = h, p = p } end
		end
		mk(f, "Beacon", V3(0.9, 0.9, 0.9), CF(tall.p + V3(0, tall.h + 0.4, 0)), C.hues.red, Enum.Material.Neon, { Shape = Enum.PartType.Ball })
	elseif kind == "tanks" then
		for _ = 1, rng:NextInteger(1, 3) do
			local p = spot(3)
			local dia = rng:NextNumber(3, 5)
			cyl(f, "Tank", p + V3(0, 1.2, 0), rng:NextNumber(4, 6), dia, C.rust, Enum.Material.CorrodedMetal)
			for _, o in { V3(1, 0, 1), V3(-1, 0, 1), V3(1, 0, -1), V3(-1, 0, -1) } do
				mk(f, "Leg", V3(0.3, 1.2, 0.3), CF(p + o * dia * 0.3 + V3(0, 0.6, 0)), C.dark, Enum.Material.Metal)
			end
		end
	elseif kind == "shanty" then
		for _ = 1, rng:NextInteger(3, 6) do
			local p = spot(3)
			local s = V3(rng:NextNumber(3.5, 7), rng:NextNumber(2.6, 4), rng:NextNumber(3.5, 7))
			local col = (rng:NextNumber() < 0.5) and C.rust or shade(pick(rng, { C.hues.teal, C.hues.amber, C.hues.red }), 0.35)
			mk(f, "Shack", s, CF(p + V3(0, s.Y / 2, 0)) * CFrame.Angles(0, rng:NextNumber(0, 0.6), 0), col, Enum.Material.CorrodedMetal)
			if rng:NextNumber() < 0.5 then
				mk(f, "ShackLit", V3(1.2, 1, 0.2), CF(p + V3(0, s.Y * 0.55, -s.Z / 2 - 0.1)), ctx.lit, Enum.Material.Neon)
			end
		end
	elseif kind == "vents" then
		for _ = 1, rng:NextInteger(2, 3) do steam(f, spot(2) + V3(0, 0.5, 0)) end
	elseif kind == "billboard" then
		local i = pick(rng, ctx.streetDirs)
		local n = DIRS[i]
		local bw = ((i <= 2) and w or d) * 0.8
		local p = V3(cx, y + 6, cz) + n * ((i <= 2 and d or w) / 2 - 1)
		local t = V3(-n.Z, 0, n.X)
		for _, sgn in { -1, 1 } do mk(f, "Stilt", V3(0.6, 6, 0.6), CF(p + t * (sgn * bw / 3) - V3(0, 3, 0)), C.dark, Enum.Material.Metal) end
		flatSign(ctx, p + n * 0.5, n, bw, hue)
	end
end

-- common dressing: signs, AC units, pipes, cables, steam
local function dress(ctx, cx, cz, w, d, top, n)
	local f, rng, v = ctx.f, ctx.rng, ctx.v
	for _ = 1, (v.signs or 2) do
		local i = pick(rng, ctx.streetDirs)
		local nn = DIRS[i]
		local half = (i <= 2) and d / 2 or w / 2
		local fw = (i <= 2) and w or d
		local hue = pick(rng, ctx.hues)
		local y = rng:NextNumber(FH * 2.5, math.max(FH * 3, top - 3))
		local off = rng:NextNumber(-fw * 0.3, fw * 0.3)
		local lateral = V3(-nn.Z, 0, nn.X) * off
		if rng:NextNumber() < 0.7 then
			bladeSign(ctx, V3(cx, y, cz) + nn * (half + 1.8) + lateral, nn, hue)
		else
			flatSign(ctx, V3(cx, y, cz) + nn * (half + 0.5) + lateral, nn, fw * 0.45, hue)
		end
	end
	for _ = 1, rng:NextInteger(2, 6) do
		local i = rng:NextInteger(1, 4)
		local nn = DIRS[i]
		local half = (i <= 2) and d / 2 or w / 2
		local fw = (i <= 2) and w or d
		local lateral = V3(-nn.Z, 0, nn.X) * rng:NextNumber(-fw * 0.4, fw * 0.4)
		local ap = V3(cx, rng:NextNumber(FH, math.max(FH * 2, top - 2)), cz) + nn * (half + 0.9) + lateral
		mk(f, "AC", V3(2.2, 1.6, 1.8), CFrame.lookAt(ap, ap + nn), Color3.fromRGB(150, 152, 156), Enum.Material.Metal)
	end
	for _ = 1, rng:NextInteger(1, 2) do
		local sx, sz = (rng:NextNumber() < 0.5) and -1 or 1, (rng:NextNumber() < 0.5) and -1 or 1
		cyl(f, "Pipe", V3(cx + sx * (w / 2 + 0.4), ctx.y0, cz + sz * (d / 2 + 0.4)), top - ctx.y0, 0.6, C.rust, Enum.Material.CorrodedMetal)
	end
	if rng:NextNumber() < 0.45 then
		local i = pick(rng, ctx.streetDirs)
		local nn = DIRS[i]
		local half = (i <= 2) and d / 2 or w / 2
		for _ = 1, rng:NextInteger(1, 3) do
			local y = rng:NextNumber(FH * 3, math.max(FH * 4, top - 2))
			local a = V3(cx, y, cz) + nn * (half + 0.3) + V3(-nn.Z, 0, nn.X) * rng:NextNumber(-10, 10)
			cable(f, a, a + nn * (C.tile + 8) + V3(0, -rng:NextNumber(1, 6), rng:NextNumber(-3, 3)))
		end
	end
	if rng:NextNumber() < 0.15 then steam(f, V3(cx + rng:NextNumber(-w / 3, w / 3), top + 0.5, cz + rng:NextNumber(-d / 3, d / 3))) end
end

-- block: one stacked mass with windows; returns its top y
local function block(ctx, cx, cz, w, d, y0, floors, tone, mat, mode, faces)
	local h = floors * FH
	mk(ctx.f, "Body", V3(w, h, d), CF(cx, y0 + h / 2, cz), tone, mat)
	mk(ctx.f, "Grime", V3(w + 0.1, 1.4, d + 0.1), CF(cx, y0 + 0.7, cz), shade(tone, 0.55), mat)
	mk(ctx.f, "Parapet", V3(w + 0.6, 0.6, d + 0.6), CF(cx, y0 + h + 0.3, cz), shade(tone, 0.8), mat)
	windows(ctx, cx, cz, w, d, y0, floors, mode, faces)
	return y0 + h + 0.6
end

-- Blender-kit facade on one street face (face index i). Returns extra height used above the body.
local function kitFacade(ctx, cx, cz, w, d, i, floors, tone, hue)
	local f, rng = ctx.f, ctx.rng
	local n = DIRS[i]
	local t = V3(-n.Z, 0, n.X)
	local half = (i <= 2) and d / 2 or w / 2
	local fw = (i <= 2) and w or d
	local bays = math.max(2, math.floor(fw / 8))
	local base = V3(cx, ctx.y0, cz) + n * (half + 0.03)
	for b = 1, bays do
		local c = base + t * ((b - (bays + 1) / 2) * 8)
		Kit.place(f, "Shopfront", CFrame.lookAt(c, c + n), { tone = tone, glow = hue })
		for fl = 1, floors - 1 do
			local y = V3(0, 5 + (fl - 1) * FH, 0)
			local piece = (rng:NextNumber() < 0.4) and "BalconyCage" or "FacadeBay"
			Kit.place(f, piece, CFrame.lookAt(c + y, c + y + n), { tone = tone })
			if rng:NextNumber() < 0.3 then
				local ap = c + y + V3(0, 0.6, 0) + t * rng:NextNumber(-3, 3) + n * 1.0
				Kit.place(f, "ACUnit", CFrame.lookAt(ap, ap + n), {})
			end
		end
		local top = V3(0, 5 + (floors - 1) * FH, 0)
		Kit.place(f, "Cornice", CFrame.lookAt(c + top, c + top + n), { tone = tone })
		if rng:NextNumber() < 0.5 then
			local lp = c + V3(0, 6.2, 0) + n * 1.5
			Kit.place(f, "Lantern", CF(lp), { glow = hue })
			Kit.place(f, "Lantern_glow", CF(lp), { glow = C.litWarm })
		end
	end
	return 5 + (floors - 1) * FH + 1.8
end

-- shapes ------------------------------------------------------------------------------
local shapes = {}

function shapes.slab(ctx, cx, cz, v)
	local rng = ctx.rng
	local w, d = C.plot * range(rng, v.fp or { 0.85, 1 }), C.plot * range(rng, v.fp or { 0.85, 1 })
	local floors = irange(rng, v.floors)
	local tone = C.tones[pick(rng, v.tones or { 1, 2 })]
	local faces, kitI = ctx.faces, ctx.kitFace
	if kitI then
		faces = {}
		for _, i in ctx.faces do if i ~= kitI then table.insert(faces, i) end end
	end
	local top = block(ctx, cx, cz, w, d, ctx.y0, floors, tone, Enum.Material[v.mat or "Concrete"], v.win or "lit", faces)
	for _, i in ctx.streetDirs do
		if i ~= kitI then shopfront(ctx, cx, cz, w, d, i, ctx.y0, pick(rng, ctx.hues)) end
	end
	if kitI then
		local used = kitFacade(ctx, cx, cz, w, d, kitI, floors, tone, pick(rng, ctx.hues))
		top = math.max(top, ctx.y0 + used)
	end
	roofKit(ctx, cx, cz, w, d, top, v.roof or "antennas", pick(rng, ctx.hues))
	dress(ctx, cx, cz, w, d, top, floors)
end

function shapes.stepped(ctx, cx, cz, v)
	local rng = ctx.rng
	local tiers = irange(rng, v.tiers)
	local w, d = C.plot * 0.95, C.plot * 0.95
	local y = ctx.y0
	local tone = C.tones[pick(rng, v.tones)]
	for t = 1, tiers do
		local fl = rng:NextInteger(2, 3)
		local ox, oz = rng:NextNumber(-2, 2), rng:NextNumber(-2, 2)
		local top = block(ctx, cx + ox, cz + oz, w, d, y, fl, tone, Enum.Material[v.mat], "lit", ctx.faces)
		-- eave slab + lanterns
		mk(ctx.f, "Eave", V3(w + 3, 0.4, d + 3), CF(cx + ox, top + 0.1, cz + oz), shade(C.rust, 0.7), Enum.Material.WoodPlanks)
		for k = 1, 4 do
			mk(ctx.f, "Lantern", V3(0.9, 1.3, 0.9), CF(cx + ox + (k - 2.5) * w / 4, top - 1.2, cz + oz - d / 2 - 1.2), pick(rng, ctx.hues), Enum.Material.Neon, { Shape = Enum.PartType.Ball })
		end
		y = top + 0.3
		w, d = w * 0.82, d * 0.82
	end
	for _, i in ctx.streetDirs do shopfront(ctx, cx, cz, C.plot * 0.95, C.plot * 0.95, i, ctx.y0, pick(rng, ctx.hues)) end
	roofKit(ctx, cx, cz, w, d, y, "shanty", pick(rng, ctx.hues))
	ctx.v = { signs = 4 }
	dress(ctx, cx, cz, C.plot * 0.95, C.plot * 0.95, y, tiers * 2)
end

function shapes.arcade(ctx, cx, cz, v)
	local rng = ctx.rng
	local gap = 6
	local w = C.plot
	local d = (C.plot - gap) / 2
	local floors = irange(rng, v.floors)
	local tone = C.tones[pick(rng, { 1, 2, 4, 6 })]
	local topMax = 0
	for s = -1, 1, 2 do
		local oz = s * (gap / 2 + d / 2)
		topMax = block(ctx, cx, cz + oz, w, d, ctx.y0, floors, tone, Enum.Material.Brick, "lit", { 1, 2, 3, 4 })
	end
	for k = -2, 2 do -- lantern string down the lane + overhead cables
		mk(ctx.f, "Lantern", V3(1, 1.4, 1), CF(cx + k * 6, ctx.y0 + 6, cz), pick(rng, ctx.hues), Enum.Material.Neon, { Shape = Enum.PartType.Ball })
	end
	cable(ctx.f, V3(cx - w / 2, ctx.y0 + 7, cz), V3(cx + w / 2, ctx.y0 + 6, cz))
	for _, i in ctx.streetDirs do shopfront(ctx, cx, cz, w, C.plot, i, ctx.y0, pick(rng, ctx.hues)) end
	roofKit(ctx, cx, cz, w, C.plot, topMax, v.roof, pick(rng, ctx.hues))
	dress(ctx, cx, cz, w, C.plot, topMax, floors)
end

function shapes.stacks(ctx, cx, cz, v)
	local rng, f = ctx.rng, ctx.f
	local hue = pick(rng, ctx.hues)
	local tone = C.tones[pick(rng, v.tones)]
	local w, d = C.plot * range(rng, { 0.85, 1 }), C.plot * range(rng, { 0.45, 0.6 })
	local hallFloors = rng:NextInteger(2, 4)
	local top = block(ctx, cx, cz - (C.plot - d) / 2 + 0, w, d, ctx.y0, hallFloors, tone, Enum.Material.Metal, "none", ctx.faces)
	local k = irange(rng, v.k)
	local zone = C.plot - d
	for s = 1, k do
		local px = cx + (s - (k + 1) / 2) * (w / k)
		local pz = cz + C.plot / 2 - zone / 2 - 1 -- tanks in the open strip, hall on the other side
		if v.kind == "stack" then
			local h = rng:NextNumber(18, 34)
			cyl(f, "Chimney", V3(px, ctx.y0, cz + rng:NextNumber(-4, 4)), h, 3, C.rust, Enum.Material.CorrodedMetal)
			mk(f, "Glow", V3(3.4, 0.6, 3.4), CF(px, ctx.y0 + h, cz), hue, Enum.Material.Neon, { CanCollide = false })
			steam(f, V3(px, ctx.y0 + h + 1, cz))
		elseif v.kind == "tank" then
			local dia, h = rng:NextNumber(7, 10), rng:NextNumber(8, 14)
			cyl(f, "Tank", V3(px, ctx.y0, pz), h, dia, C.rust, Enum.Material.CorrodedMetal)
			cyl(f, "Band", V3(px, ctx.y0 + h * 0.6, pz), 0.6, dia + 0.2, hue, Enum.Material.Neon, { CanCollide = false })
		else -- reactor: fat cylinder, glowing core slit
			local dia, h = rng:NextNumber(9, 13), rng:NextNumber(14, 22)
			cyl(f, "Reactor", V3(px, ctx.y0, pz), h, dia, shade(tone, 0.8), Enum.Material.Metal)
			local core = cyl(f, "Core", V3(px, ctx.y0 + h * 0.3, pz), h * 0.4, dia + 0.3, hue, Enum.Material.Neon, { CanCollide = false })
			core.Transparency = 0.35
			lamp(ctx, core, hue, 24)
		end
	end
	-- pipes tying the hall to the tanks
	for _ = 1, rng:NextInteger(2, 4) do
		local y = ctx.y0 + rng:NextNumber(3, 8)
		local x = cx + rng:NextNumber(-w / 2, w / 2)
		mk(f, "Pipe", V3(0.7, 0.7, zone + 4), CF(x, y, cz + (C.plot - zone) / 2 - 2), C.rust, Enum.Material.CorrodedMetal)
	end
	roofKit(ctx, cx, cz - (C.plot - d) / 2, w, d, top, "vents", hue)
	ctx.v = { signs = 2 }
	dress(ctx, cx, cz - (C.plot - d) / 2, w, d, top, hallFloors)
end

function shapes.yard(ctx, cx, cz, v)
	local rng, f = ctx.rng, ctx.f
	local cols = { C.rust, shade(C.hues.teal, 0.4), shade(C.hues.red, 0.45), shade(C.hues.amber, 0.45), Color3.fromRGB(60, 66, 74) }
	local rows = irange(rng, v.rows)
	for r = 1, rows do
		for c = 1, 3 do
			if rng:NextNumber() < 0.85 then
				local x, z = cx + (c - 2) * 10.5, cz + (r - (rows + 1) / 2) * 8
				for lvl = 0, rng:NextInteger(0, 2) do
					mk(f, "Container", V3(9.5, 2.7, 3.6), CF(x, ctx.y0 + 1.4 + lvl * 2.8, z) * CFrame.Angles(0, (r % 2 == 0) and 0 or 0.04, 0), pick(rng, cols), Enum.Material.CorrodedMetal)
				end
			end
		end
	end
	if v.crane then
		for _, sx in { -13, 13 } do cyl(f, "Leg", V3(cx + sx, ctx.y0, cz - 12), 22, 1, C.dark, Enum.Material.Metal) end
		mk(f, "Gantry", V3(30, 1.4, 1.4), CF(cx, ctx.y0 + 22, cz - 12), shade(C.hues.amber, 0.5), Enum.Material.Metal)
		mk(f, "Hook", V3(0.4, 8, 0.4), CF(cx + rng:NextNumber(-8, 8), ctx.y0 + 17, cz - 12), C.dark, Enum.Material.Metal)
	end
	if v.cars then
		for _ = 1, 4 do
			local p = V3(cx + rng:NextNumber(-12, 12), ctx.y0 + 0.9, cz + rng:NextNumber(-12, 12))
			mk(f, "Wreck", V3(3.6, 1.5, 7.5), CF(p) * CFrame.Angles(0, rng:NextNumber(0, 3), rng:NextNumber(-0.2, 0.2)), shade(pick(rng, { C.hues.red, C.hues.teal, C.hues.amber }), 0.3), Enum.Material.CorrodedMetal)
		end
	end
	local light = mk(f, "Flood", V3(2, 0.6, 2), CF(cx - 14, ctx.y0 + 15, cz + 14), C.litCool, Enum.Material.Neon)
	cyl(f, "FloodPole", V3(cx - 14, ctx.y0, cz + 14), 15, 0.7, C.dark, Enum.Material.Metal)
	lamp(ctx, light, C.litCool, 40)
	for _, i in ctx.streetDirs do -- razor fence line
		local n = DIRS[i]
		mk(f, "Fence", V3((i <= 2) and C.plot or 0.3, 3, (i <= 2) and 0.3 or C.plot), CF(cx, ctx.y0 + 1.5, cz) + n * (C.plot / 2), C.dark, Enum.Material.DiamondPlate, { Transparency = 0.35 })
	end
end

function shapes.tower(ctx, cx, cz, v)
	local rng, f = ctx.rng, ctx.f
	local hue = pick(rng, ctx.hues)
	local floors = irange(rng, v.floors)
	local dark = Color3.fromRGB(26, 30, 38)
	if v.kind == "vault" then
		local w, d = C.plot * 0.92, C.plot * 0.92
		local top = block(ctx, cx, cz, w, d, ctx.y0, floors, dark, Enum.Material.Metal, "none", ctx.faces)
		for k = -4, 4 do -- cooling fins
			mk(f, "Fin", V3(0.4, floors * FH * 0.7, d + 1.2), CF(cx + k * w / 9, ctx.y0 + floors * FH * 0.5, cz), shade(dark, 1.6), Enum.Material.Metal)
		end
		for _, i in ctx.streetDirs do
			local n = DIRS[i]
			local half = (i <= 2) and d / 2 or w / 2
			local c = V3(cx, ctx.y0 + FH * 2, cz) + n * (half + 0.15)
			local slit = mk(f, "Slit", V3(((i <= 2) and w or d) * 0.7, 1, 0.3), CFrame.lookAt(c, c + n), hue, Enum.Material.Neon)
			lamp(ctx, slit, hue, 26)
		end
		roofKit(ctx, cx, cz, w, d, top, "vents", hue)
		ctx.v = { signs = 1 }
		dress(ctx, cx, cz, w, d, top, floors)
		return
	end
	local w, d = C.plot * range(rng, { 0.7, 0.88 }), C.plot * range(rng, { 0.7, 0.88 })
	local top = block(ctx, cx, cz, w, d, ctx.y0, floors, dark, Enum.Material.Metal, "none", ctx.faces)
	local h = floors * FH
	for _, sx in { -1, 1 } do -- LED corner bands
		for _, sz in { -1, 1 } do
			mk(f, "Led", V3(0.8, h, 0.8), CF(cx + sx * w / 2, ctx.y0 + h / 2, cz + sz * d / 2), hue, Enum.Material.Neon)
		end
	end
	for fl = 3, floors - 1, 3 do -- horizontal glow bands
		mk(f, "Band", V3(w + 0.4, 0.5, d + 0.4), CF(cx, ctx.y0 + fl * FH, cz), shade(hue, 0.6), Enum.Material.Neon, { CanCollide = false, Transparency = 0.3 })
	end
	for _, i in ctx.streetDirs do shopfront(ctx, cx, cz, w, d, i, ctx.y0, hue) end
	if v.kind == "crown" then
		local sw, sd = w * 0.55, d * 0.55
		local t2 = block(ctx, cx, cz, sw, sd, top, 4, shade(dark, 1.4), Enum.Material.Metal, "none", {})
		cyl(f, "Spire", V3(cx, t2, cz), 18, 0.8, C.dark, Enum.Material.Metal)
		mk(f, "Beacon", V3(1.2, 1.2, 1.2), CF(cx, t2 + 18.5, cz), C.hues.red, Enum.Material.Neon, { Shape = Enum.PartType.Ball })
	elseif v.kind == "logo" then
		local i = pick(rng, ctx.streetDirs)
		local n = DIRS[i]
		local half = (i <= 2) and d / 2 or w / 2
		local p = V3(cx, ctx.y0 + h * 0.75, cz) + n * (half + 0.5)
		local cf = CFrame.lookAt(p, p + n)
		mk(f, "LogoFrame", V3(14.6, 8.6, 0.3), cf, hue, Enum.Material.Neon)
		local plate = mk(f, "Logo", V3(14, 8, 0.6), cf, C.dark, Enum.Material.Metal)
		gui(plate, Enum.NormalId.Front, pick(rng, { "NEXUS", "ARASAKA-X", "KOWLOON\nCORP", "MERIDIAN", "ZAIBATSU" }), hue)
		lamp(ctx, plate, hue, 30)
	else
		cyl(f, "Spire", V3(cx, top, cz), 12, 0.6, C.dark, Enum.Material.Metal)
		mk(f, "Beacon", V3(1, 1, 1), CF(cx, top + 12.4, cz), C.hues.red, Enum.Material.Neon, { Shape = Enum.PartType.Ball })
	end
	ctx.v = { signs = 1 }
	dress(ctx, cx, cz, w, d, top, floors)
end

-- city ----------------------------------------------------------------------------------
local function isRoad(i) return (i - (C.grid - 1) / 2) % C.roadEvery == 0 end

local function pickWeighted(rng, tbl)
	local names, total = {}, 0
	for name, w in tbl do
		table.insert(names, name)
		total += w
	end
	table.sort(names) -- deterministic order so one seed = one city
	local r = rng:NextNumber() * total
	for _, name in names do
		r -= tbl[name]
		if r <= 0 then return name end
	end
	return names[#names]
end

local VARIANTS = {
	Tenement = { "Tenement_SiltCourt", "Tenement_ShearedWing", "Tenement_HollowCourt" },
	CorpTower = { "CorpTower_GreyLedger", "CorpTower_RivenCrown", "CorpTower_FallenConcourse" },
	FabPlant = { "FabPlant_SiltWorks", "FabPlant_RailWreck", "FabPlant_FurnaceRuin" },
	MarketArcade = { "MarketArcade_RootArcade", "MarketArcade_BrokenWalk", "MarketArcade_CanopyYard" },
}
local TEMPLATE_BY_DISTRICT = {
	capitol = { "CorpTower", "CorpTower", "MarketArcade", "Tenement" },
	vertical = { "CorpTower", "Tenement", "Tenement", "MarketArcade" },
	industrial = { "FabPlant", "FabPlant", "Tenement", "MarketArcade" },
	outer = { "Tenement", "Tenement", "MarketArcade", "FabPlant" },
}


-- elevated road along X at z=lineZ (rotated for Z-axis roads via `rot`): deck, rails, glow strip, pillars, end ramps
local DECK_Y, DECK_W = 20, 18
local function flyover(root, lineZ, rot, len, rng)
	local f = Instance.new("Folder")
	f.Name = "Flyover"
	f.Parent = root
	local base = CF(0, 0, 0) * (rot and CFrame.Angles(0, math.pi / 2, 0) or CFrame.new())
	local function at(x, y, dz) return base * CF(x, y, lineZ + (dz or 0)) end
	local half = len / 2
	local asphalt, steel = Color3.fromRGB(24, 25, 30), Color3.fromRGB(46, 48, 54)
	mk(f, "Deck", V3(len, 1.6, DECK_W), at(0, DECK_Y, 0), asphalt, Enum.Material.SmoothPlastic, { Reflectance = 0.18 })
	mk(f, "DeckBeam", V3(len, 2.2, DECK_W - 6), at(0, DECK_Y - 1.9, 0), steel, Enum.Material.Metal, { CanCollide = false })
	for _, s in { -1, 1 } do
		mk(f, "Rail", V3(len, 1.8, 0.8), at(0, DECK_Y + 1.7, s * (DECK_W / 2 - 0.4)), steel, Enum.Material.Concrete)
		mk(f, "RailRust", V3(len, 0.4, 0.5), at(0, DECK_Y + 2.7, s * (DECK_W / 2 - 0.4)), C.rust, Enum.Material.CorrodedMetal, { CanCollide = false })
		mk(f, "Curb", V3(len, 0.3, 1.6), at(0, DECK_Y + 0.95, s * (DECK_W / 2 - 1.8)), Color3.fromRGB(70, 72, 78), Enum.Material.Concrete, { CanCollide = false })
	end
	for x = -half + 10, half - 10, 14 do mk(f, "Dash", V3(5, 0.12, 0.35), at(x, DECK_Y + 0.85, 0), Color3.fromRGB(120, 116, 90), Enum.Material.Concrete, { CanCollide = false }) end
	for x = -half + 20, half - 20, 40 do -- pillars land on the street median, pavement collar at the base
		mk(f, "Pillar", V3(4, DECK_Y - 1, 4), at(x, (DECK_Y - 1) / 2 + 0.3, 0), steel, Enum.Material.Concrete)
		mk(f, "PillarBand", V3(4.3, 0.5, 4.3), at(x, 6, 0), C.rust, Enum.Material.CorrodedMetal, { CanCollide = false })
		mk(f, "Collar", V3(7, 0.5, 7), at(x, 0.5, 0), Color3.fromRGB(70, 72, 78), Enum.Material.Concrete)
		mk(f, "Cap", V3(6, 1.2, DECK_W - 2), at(x, DECK_Y - 2.9, 0), steel, Enum.Material.Metal, { CanCollide = false })
		if rng:NextNumber() < 0.35 then -- few lights: one sickly pale-yellow lamp under some spans
			local lamp = mk(f, "UnderLamp", V3(1.2, 0.3, 1.2), at(x + 20, DECK_Y - 3.2, rng:NextNumber(-4, 4)), C.hues.amber, Enum.Material.Neon, { CanCollide = false })
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness = C.hues.amber, 22, 0.8
			l.Parent = lamp
		end
	end
	for _, s in { -1, 1 } do -- ramps: a slab aimed from street level up to the deck end
		local lo, hi = (base * CF(s * (half + 44), 0.4, lineZ)).Position, (base * CF(s * half, DECK_Y - 0.8, lineZ)).Position
		local w = Instance.new("Part")
		w.Name, w.Anchored, w.Size = "Ramp", true, V3(DECK_W, 1.6, (hi - lo).Magnitude + 1)
		w.Color, w.Material = asphalt, Enum.Material.SmoothPlastic
		w.CFrame = CFrame.lookAt((lo + hi) / 2, hi)
		w.Parent = f
	end
end

function City.build(parent, seed, clearSpots)
	local rng = Random.new(seed)
	local root = Instance.new("Folder")
	root.Name = "City"
	root.Parent = parent
	local info = { crateSpots = {}, plots = 0, seed = seed }
	local state = { lights = 45 }
	local mid = (C.grid - 1) / 2

	-- roads: reflective strips so neon doubles in the wet ground
	local span = C.grid * C.tile
	for i = 0, C.grid - 1 do
		if isRoad(i) then
			local p = (i - mid) * C.tile
			mk(root, "RoadX", V3(span, 0.2, C.tile), CF(0, 0.1, p), Color3.fromRGB(30, 33, 32), Enum.Material.SmoothPlastic, { Reflectance = 0.3, CanCollide = false })
			mk(root, "RoadZ", V3(C.tile, 0.2, span), CF(p, 0.12, 0), Color3.fromRGB(30, 33, 32), Enum.Material.SmoothPlastic, { Reflectance = 0.3, CanCollide = false })
		end
	end

	-- multi-level: two elevated roads over randomly chosen outer avenues (one per axis), seed-driven
	local lines = { -120, 120 }
	flyover(root, lines[rng:NextInteger(1, 2)], false, span - 80, rng)
	flyover(root, lines[rng:NextInteger(1, 2)], true, span - 80, rng)

	local count = 0
	for ix = 0, C.grid - 1 do
		for iz = 0, C.grid - 1 do
			local dx, dz = ix - mid, iz - mid
			local dist = math.sqrt(dx * dx + dz * dz)
			if dist <= C.radius and not isRoad(ix) and not isRoad(iz) then
				local cx, cz = dx * C.tile, dz * C.tile
				local district
				for _, dd in C.districts do
					if dist < dd.max then district = dd.name break end
				end
				local streetDirs, faces = {}, {}
				local nbr = { { 0, -1 }, { 0, 1 }, { 1, 0 }, { -1, 0 } }
				for i, o in nbr do
					if isRoad(ix + o[1]) or isRoad(iz + o[2]) then
						table.insert(streetDirs, i)
						table.insert(faces, i)
					elseif rng:NextNumber() < 0.35 then
						table.insert(faces, i) -- sometimes dress a back face too
					end
				end
				if #streetDirs == 0 then streetDirs = { 1 } end

				count += 1
				local plot = Instance.new("Folder")
				plot.Parent = root
                plot:SetAttribute("ReviewIX",ix);plot:SetAttribute("ReviewIZ",iz)
				mk(plot, "Slab", V3(C.tile - 2, 0.6, C.tile - 2), CF(cx, 0.3, cz), C.sidewalk, Enum.Material.Concrete)

				-- crate spots on the street side of this plot
				for _, i in streetDirs do
					local n = DIRS[i]
					local lateral = V3(-n.Z, 0, n.X) * rng:NextNumber(-14, 14)
					table.insert(info.crateSpots, CF(cx, 1.3, cz).Position + n * 22 + lateral)
				end

				if rng:NextNumber() < C.emptyChance then
					plot.Name = "Plot_empty"
					for _ = 1, 6 do
						mk(plot, "Junk", V3(rng:NextNumber(1, 4), rng:NextNumber(1, 3), rng:NextNumber(1, 4)), CF(cx + rng:NextNumber(-14, 14), 1.5, cz + rng:NextNumber(-14, 14)) * CFrame.Angles(0, rng:NextNumber(0, 3), 0), C.rust, Enum.Material.CorrodedMetal)
					end
				else
					local hero = Kit.ok and math.abs(dz) == 1 and math.abs(dx) >= 3
					local tname = hero and pick(rng, { "Tenement", "CapsuleHotel", "RipperClinic", "MegaBlock" }) or pickWeighted(rng, C.weights[district])
					local T = C.types[tname]
					local vi = rng:NextInteger(1, #T.variants)
					local v = T.variants[vi]
					plot.Name = ("%s_%d"):format(tname, vi)
					plot:SetAttribute("Type", tname)
					plot:SetAttribute("Variant", v.name)
					plot:SetAttribute("District", district)
					local hues = {}
					for _, hn in (v.hue or { "amber", "teal" }) do table.insert(hues, C.hues[hn]) end
					local ctx = {
						f = plot, rng = rng, v = v, y0 = 0.6, streetDirs = streetDirs, faces = faces,
						hues = hues, lit = (rng:NextNumber() < 0.7) and C.litWarm or C.litCool, state = state,
					}
					if hero then ctx.kitFace = (dz < 0) and 2 or 1 end -- face toward the center avenue
					if Templates.ok and not (tname == "ScrapYard") then
						local pool = TEMPLATE_BY_DISTRICT[district]
						local base = pick(rng, pool)
						local vs = VARIANTS[base]
						local tn = vs[rng:NextInteger(1, #vs)]
						local yaw = rng:NextInteger(0, 3) * math.pi / 2
						local hull = V3(27, Templates.height[tn] or 20, 27)
						Templates.place(plot, tn, CF(cx, 0.6, cz) * CFrame.Angles(0, yaw, 0), hull)
						plot.Name = "Tpl_" .. tn
					else
						shapes[T.shape](ctx, cx, cz, v)
					end
				end
				if count % 6 == 0 then task.wait() end
			end
		end
	end
	info.plots = count

	-- street cover: barriers and wrecks (skipped near bases and the Beacon)
	local function clear(pos)
		for _, c in clearSpots do
			if ((pos - c) * V3(1, 0, 1)).Magnitude < C.cover.clearRadius then return false end
		end
		return true
	end
	for i = 0, C.grid - 1 do
		for j = 0, C.grid - 1 do
			local dx, dz = i - mid, j - mid
			if (isRoad(i) or isRoad(j)) and math.sqrt(dx * dx + dz * dz) <= C.radius and rng:NextNumber() < C.cover.chance then
				local pos = V3(dx * C.tile + rng:NextNumber(-12, 12), 0, dz * C.tile + rng:NextNumber(-12, 12))
				if clear(pos) then
					local yaw = (isRoad(i) and not isRoad(j)) and 0 or math.pi / 2
					if rng:NextNumber() < 0.5 then
						mk(root, "Barrier", V3(7, 3, 1.6), CF(pos + V3(0, 1.5, 0)) * CFrame.Angles(0, yaw + rng:NextNumber(-0.2, 0.2), 0), Color3.fromRGB(96, 98, 100), Enum.Material.Concrete)
					else
						local cf = CF(pos + V3(0, 0.9, 0)) * CFrame.Angles(0, yaw + rng:NextNumber(-0.4, 0.4), 0)
						local col = shade(pick(rng, { C.rust, C.hues.red, C.hues.teal }), 0.4)
						mk(root, "Wreck", V3(3.8, 1.6, 8), cf, col, Enum.Material.CorrodedMetal)
						mk(root, "Cabin", V3(3.2, 1.2, 4), cf * CF(0, 1.3, -0.4), shade(col, 0.6), Enum.Material.CorrodedMetal)
					end
				end
			end
		end
	end

	-- ruin streetscape: puddles, moss, rubble piles, rusted rail cars (own RNG so the layout above is unchanged)
	local dr = Random.new(seed + 77)
	local dress = Instance.new("Folder")
	dress.Name = "Streetscape"
	dress.Parent = root
	local MOSS = Color3.fromRGB(58, 74, 44)
	for i = 0, C.grid - 1 do
		for j = 0, C.grid - 1 do
			local dx, dz = i - mid, j - mid
			if (isRoad(i) or isRoad(j)) and math.sqrt(dx * dx + dz * dz) <= C.radius then
				local base = V3(dx * C.tile, 0, dz * C.tile)
				local function spot(r) return base + V3(dr:NextNumber(-r, r), 0, dr:NextNumber(-r, r)) end
				for _ = 1, 2 do -- wet ground
					local d = dr:NextNumber(4, 12)
					mk(dress, "Puddle", V3(0.06, d, d * dr:NextNumber(0.6, 1)), CF(spot(15) + V3(0, 0.26, 0)) * CFrame.Angles(0, dr:NextNumber(0, 3), math.pi / 2), Color3.fromRGB(34, 44, 40), Enum.Material.SmoothPlastic, { Shape = Enum.PartType.Cylinder, Reflectance = 0.55, Transparency = 0.15, CanCollide = false })
					mk(dress, "Moss", V3(dr:NextNumber(4, 10), 0.05, dr:NextNumber(3, 8)), CF(spot(16) + V3(0, 0.27, 0)) * CFrame.Angles(0, dr:NextNumber(0, 3), 0), MOSS, Enum.Material.Grass, { CanCollide = false })
				end
				if dr:NextNumber() < 0.45 then
					local pos = spot(13)
					if clear(pos) then -- rubble pile
						for _ = 1, dr:NextInteger(5, 9) do
							local sz = dr:NextNumber(0.8, 3)
							mk(dress, "Rubble", V3(sz * dr:NextNumber(0.8, 1.6), sz * 0.8, sz), CF(pos + V3(dr:NextNumber(-3, 3), sz * 0.35, dr:NextNumber(-3, 3))) * CFrame.Angles(dr:NextNumber(-0.5, 0.5), dr:NextNumber(0, 6), dr:NextNumber(-0.5, 0.5)), pick(dr, { Color3.fromRGB(88, 86, 80), Color3.fromRGB(70, 72, 70), Color3.fromRGB(104, 94, 84) }), Enum.Material.Concrete)
						end
						mk(dress, "Rebar", V3(0.2, 4, 0.2), CF(pos + V3(0, 2, 0)) * CFrame.Angles(dr:NextNumber(-0.4, 0.4), 0, dr:NextNumber(-0.4, 0.4)), C.rust, Enum.Material.CorrodedMetal, { CanCollide = false })
					end
				end
				if dr:NextNumber() < 0.14 then
					local pos = spot(10)
					if clear(pos) then -- derailed rusted rail car
						local yaw = (isRoad(i) and not isRoad(j)) and 0 or math.pi / 2
						local cf = CF(pos + V3(0, 2.3, 0)) * CFrame.Angles(dr:NextNumber(-0.06, 0.06), yaw + dr:NextNumber(-0.3, 0.3), dr:NextNumber(-0.12, 0.12))
						local rust = shade(C.rust, dr:NextNumber(0.7, 1.1))
						mk(dress, "RailCar", V3(5, 4.2, 16), cf, rust, Enum.Material.CorrodedMetal)
						mk(dress, "RailCarRoof", V3(5.4, 0.5, 16.4), cf * CF(0, 2.3, 0), shade(rust, 0.6), Enum.Material.CorrodedMetal, { CanCollide = false })
						mk(dress, "RailCarGap", V3(0.3, 3, 5), cf * CF(2.55, -0.3, dr:NextNumber(-4, 4)), C.dark, Enum.Material.Metal, { CanCollide = false })
						mk(dress, "Moss", V3(4, 0.2, 8), cf * CF(0, 2.65, 2), MOSS, Enum.Material.Grass, { CanCollide = false })
					end
				end
			end
		end
	end
	return info
end

return City
