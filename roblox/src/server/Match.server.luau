-- Floorfall slice: teams, finite crates, team cache, body fabricator, physical Core, Beacon-lite, attrition.
-- Server owns everything. Clients only read attributes and send DropCore / Fire / Reload.
local Players = game:GetService("Players")
local Teams = game:GetService("Teams")
local RS = game:GetService("ReplicatedStorage")
local Config = require(RS.Shared.Config)
local Combat = require(script.Parent.Combat)
local City = require(script.Parent.City)
local Kit = require(script.Parent.Kit)
local Templates = require(script.Parent.Templates)

Players.CharacterAutoLoads = false -- bodies are resources: no free respawn

local dropRemote = Instance.new("RemoteEvent")
dropRemote.Name = "DropCore"
dropRemote.Parent = RS

local teams = {} -- [name] = { team, def, queue, building, core, fab, cache, spawn }
for _, def in Config.Teams do
	local t = Instance.new("Team")
	t.Name, t.TeamColor, t.AutoAssignable = def.name, def.color, false
	t.Parent = Teams
	teams[def.name] = { team = t, def = def, queue = {} }
end

local folder, gen, matchOver, ready = nil, 0, false, false
local setupDone = {}
local newMatch -- forward

-- helpers ------------------------------------------------------------------
local function alive(plr)
	local h = plr.Character and plr.Character:FindFirstChildOfClass("Humanoid")
	return h ~= nil and h.Health > 0 and not plr:GetAttribute("Fallen")
end

local function weight(plr)
	local w = 0
	for _, i in Config.ItemOrder do w += (plr:GetAttribute(i) or 0) * Config.Items[i].weight end
	return w
end

local function addToSatchel(plr, item, n) -- returns how many fit
	local room = math.floor((Config.Capacity - weight(plr)) / Config.Items[item].weight)
	local fit = math.max(0, math.min(n, room))
	plr:SetAttribute(item, (plr:GetAttribute(item) or 0) + fit)
	return fit
end

local function canAfford(t)
	for i, n in Config.BodyCost do
		if (t.team:GetAttribute(i) or 0) < n then return false end
	end
	return true
end

local function enemyNear(t, pos, r)
	for _, p in Players:GetPlayers() do
		if p.Team ~= t.team and alive(p) then
			local root = p.Character:FindFirstChild("HumanoidRootPart")
			if root and (root.Position - pos).Magnitude <= r then return true end
		end
	end
	return false
end

local function part(name, size, cf, color, material, shape)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Color = name, size, cf, color
	p.Anchored = true
	p.Material = material or Enum.Material.Metal
	if shape then p.Shape = shape end
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = folder
	return p
end

local function prompt(parent, action, object, hold)
	local p = Instance.new("ProximityPrompt")
	p.Name, p.ActionText, p.ObjectText, p.HoldDuration = "Prompt", action, object, hold
	p.MaxActivationDistance, p.RequiresLineOfSight = 10, false
	p.Parent = parent
	return p
end

local function applySpeed(plr)
	local hum = plr.Character and plr.Character:FindFirstChildOfClass("Humanoid")
	if hum then hum.WalkSpeed = Config.PlayerSpeed * (plr:GetAttribute("HasCore") and Config.Core.speedMul or 1) end
end

-- Core ------------------------------------------------------------------------
local function dropCore(c, pos)
	local w = c:FindFirstChild("CarryWeld")
	if w then w:Destroy() end
	local carrier = Players:GetPlayerByUserId(c:GetAttribute("Carrier") or 0)
	c:SetAttribute("Carrier", 0)
	c.CanCollide, c.Massless = true, false
	if pos then c.CFrame = CFrame.new(pos) end
	c.Prompt.Enabled = true
	if carrier then
		carrier:SetAttribute("HasCore", false)
		applySpeed(carrier)
	end
end

local function pickCore(c, plr)
	if (c:GetAttribute("Carrier") or 0) ~= 0 or not alive(plr) or plr:GetAttribute("HasCore") then return end
	local root = plr.Character:FindFirstChild("HumanoidRootPart")
	if not root then return end
	c.CFrame = root.CFrame * CFrame.new(0, 0.5, 1.8)
	c.CanCollide, c.Massless = false, true
	local w = Instance.new("WeldConstraint")
	w.Name, w.Part0, w.Part1, w.Parent = "CarryWeld", c, root, c
	c:SetAttribute("Carrier", plr.UserId)
	plr:SetAttribute("HasCore", true)
	c.Prompt.Enabled = false
	applySpeed(plr)
end

local function dropCoresOf(plr)
	for _, t in teams do
		if t.core and t.core:GetAttribute("Carrier") == plr.UserId then
			local root = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
			dropCore(t.core, root and (root.Position + Vector3.new(0, 2, 0)) or t.def.base + Vector3.new(0, 4, 0))
		end
	end
end

dropRemote.OnServerEvent:Connect(function(plr)
	local root = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
	if not root then return end
	for _, t in teams do
		if t.core and t.core:GetAttribute("Carrier") == plr.UserId then
			dropCore(t.core, root.Position + root.CFrame.LookVector * 4 + Vector3.new(0, 2, 0))
		end
	end
end)

-- Match end ----------------------------------------------------------------------
local function finish(winner, route)
	if matchOver then return end
	matchOver = true
	RS:SetAttribute("Winner", winner)
	RS:SetAttribute("Route", route)
	local g = gen
	task.delay(Config.ResultTime, function()
		if gen == g then newMatch() end
	end)
end

local function checkAttrition()
	if matchOver then return end
	for _, t in teams do
		local members = t.team:GetPlayers()
		if #members > 0 and not t.building then
			local living = 0
			for _, p in members do if alive(p) then living += 1 end end
			if living == 0 then -- nobody left to start a rebuild, none in progress
				for name, o in teams do
					if o ~= t then finish(name, "Attrition") return end
				end
			end
		end
	end
end

-- Spawning -----------------------------------------------------------------------
local function spawnPlayer(plr)
	local t = plr.Team and teams[plr.Team.Name]
	if not t then return end
	plr:SetAttribute("Fallen", false)
	plr:SetAttribute("HasCore", false)
	plr:LoadCharacter()
	local ch = plr.Character
	if ch then
		ch:PivotTo(CFrame.new(t.def.base + Vector3.new(math.random(-6, 6), 4, math.random(-6, 6))))
		Combat.refill(plr)
		task.delay(1, function()
			local r = ch:FindFirstChild("HumanoidRootPart")
			if r then RS:SetAttribute("SpawnInfo", ("spawn %s base %d,%d now %d,%d,%d"):format(plr.Team.Name, t.def.base.X, t.def.base.Z, r.Position.X, r.Position.Y, r.Position.Z)) end
		end)
	end
end

local function onDeath(plr)
	if matchOver or plr:GetAttribute("Fallen") then return end
	plr:SetAttribute("Fallen", true)
	local root = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
	local pos = root and root.Position or Vector3.new(0, 3, 0)
	dropCoresOf(plr)
	-- satchel spills into a wreck anyone can salvage
	local any = false
	for _, i in Config.ItemOrder do if (plr:GetAttribute(i) or 0) > 0 then any = true end end
	if any and folder then
		local wreck = part("Wreck", Vector3.new(3, 1, 3), CFrame.new(pos.X, 0.5, pos.Z), Color3.fromRGB(70, 60, 55), Enum.Material.Metal)
		for _, i in Config.ItemOrder do
			wreck:SetAttribute(i, plr:GetAttribute(i) or 0)
			plr:SetAttribute(i, 0)
		end
		local pp = prompt(wreck, "Salvage", "Body wreck", 0.8)
		pp.Triggered:Connect(function(who)
			if not alive(who) then return end
			local left = 0
			for _, i in Config.ItemOrder do
				local n = wreck:GetAttribute(i) or 0
				local fit = n > 0 and addToSatchel(who, i, n) or 0
				wreck:SetAttribute(i, n - fit)
				left += n - fit
			end
			if left == 0 then wreck:Destroy() end
		end)
	end
	local t = plr.Team and teams[plr.Team.Name]
	if t then table.insert(t.queue, plr) end
	checkAttrition()
end

local function setupPlayer(plr)
	if setupDone[plr] then return end
	setupDone[plr] = true
	plr.CharacterAdded:Connect(function(ch)
		local hum = ch:WaitForChild("Humanoid")
		hum.MaxHealth, hum.Health = Config.PlayerHealth, Config.PlayerHealth
		applySpeed(plr)
		hum.Died:Connect(function() onDeath(plr) end)
	end)
	local a, b = 0, 0
	for _, p in Players:GetPlayers() do
		if p ~= plr and p.Team then
			if p.Team.Name == Config.Teams[1].name then a += 1 else b += 1 end
		end
	end
	plr.Team = (a <= b) and teams[Config.Teams[1].name].team or teams[Config.Teams[2].name].team
	for _, i in Config.ItemOrder do plr:SetAttribute(i, 0) end
	if ready then spawnPlayer(plr) end
end

-- World pieces --------------------------------------------------------------------
local function buildBase(t)
	local base, col = t.def.base, t.def.color.Color
	part("Pad", Vector3.new(30, 0.6, 30), CFrame.new(base + Vector3.new(0, 0.3, 0)), col, Enum.Material.Concrete)

	t.cache = part("Cache", Vector3.new(4, 4, 4), CFrame.new(base + Vector3.new(-8, 2.6, -10)), col, Enum.Material.DiamondPlate)
	prompt(t.cache, "Deposit satchel", "Team cache", 0.3).Triggered:Connect(function(plr)
		if plr.Team ~= t.team or not alive(plr) then return end
		for _, i in Config.ItemOrder do
			local n = plr:GetAttribute(i) or 0
			if n > 0 then
				t.team:SetAttribute(i, (t.team:GetAttribute(i) or 0) + n)
				plr:SetAttribute(i, 0)
			end
		end
	end)

	t.fab = part("Fabricator", Vector3.new(5, 6, 5), CFrame.new(base + Vector3.new(8, 3.6, -10)), Color3.fromRGB(60, 64, 72), Enum.Material.Metal)
	local ring = part("FabGlow", Vector3.new(5.2, 0.5, 5.2), CFrame.new(base + Vector3.new(8, 5.5, -10)), col, Enum.Material.Neon)
	ring.CanCollide = false
	local fp = prompt(t.fab, "Rebuild", "Body fabricator", Config.HoldSeconds)
	fp.MaxActivationDistance = 12

	local function nextFallen()
		while #t.queue > 0 do
			local p = t.queue[1]
			if p.Parent and p.Team == t.team and p:GetAttribute("Fallen") then return p end
			table.remove(t.queue, 1)
		end
	end

	task.spawn(function() -- keep prompt text honest
		local g = gen
		while gen == g do
			local nf = nextFallen()
			fp.ActionText = nf and ("Rebuild " .. nf.Name) or "No one to rebuild"
			fp.Enabled = nf ~= nil and not t.building
			task.wait(0.4)
		end
	end)

	fp.Triggered:Connect(function(plr)
		if plr.Team ~= t.team or not alive(plr) or t.building or matchOver then return end
		local target = nextFallen()
		if not target or not canAfford(t) then return end
		for i, n in Config.BodyCost do t.team:SetAttribute(i, t.team:GetAttribute(i) - n) end
		t.building = true
		t.team:SetAttribute("Building", target.Name)
		local g, done = gen, 0
		task.spawn(function()
			while done < Config.BodySeconds do
				task.wait(0.25)
				if gen ~= g then return end
				if not enemyNear(t, t.fab.Position, Config.BuildPauseRadius) then done += 0.25 end
				t.team:SetAttribute("BuildProgress", done / Config.BodySeconds)
			end
			t.building = false
			t.team:SetAttribute("Building", "")
			t.team:SetAttribute("BuildProgress", 0)
			local idx = table.find(t.queue, target)
			if idx then table.remove(t.queue, idx) end
			if target.Parent and target.Team == t.team then spawnPlayer(target) end
			checkAttrition()
		end)
	end)

	local c = part("Core", Vector3.new(2.4, 3.2, 2.4), CFrame.new(base + Vector3.new(0, 3, 10)), col, Enum.Material.Neon)
	c.Anchored = false
	c.Shape = Enum.PartType.Ball
	c.Size = Vector3.new(3, 3, 3)
	c:SetAttribute("Carrier", 0)
	c:SetAttribute("Home", base + Vector3.new(0, 3, 10))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = col, 18, 2
	light.Parent = c
	prompt(c, "Carry Core", t.def.name .. " Core", Config.Core.pickupSeconds).Triggered:Connect(function(plr) pickCore(c, plr) end)
	t.core = c
end

local function buildBeacon()
	local B = Config.Beacon
	local ring = part("BeaconZone", Vector3.new(0.4, B.radius * 2, B.radius * 2), CFrame.new(B.pos + Vector3.new(0, 0.3, 0)) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(0, 220, 200), Enum.Material.Neon, Enum.PartType.Cylinder)
	ring.Transparency, ring.CanCollide = 0.6, false
	local pillar = part("BeaconPillar", Vector3.new(4, 70, 4), CFrame.new(B.pos + Vector3.new(0, 35, 0)), Color3.fromRGB(40, 48, 56), Enum.Material.Metal)
	local tip = part("BeaconTip", Vector3.new(6, 3, 6), CFrame.new(B.pos + Vector3.new(0, 71.5, 0)), Color3.fromRGB(0, 220, 200), Enum.Material.Neon)
	tip.CanCollide = false
	pillar.CanCollide = false
end

local function rollLoot()
	local total = 0
	for _, e in Config.Crates.loot do total += e.weight end
	local r = math.random() * total
	for _, e in Config.Crates.loot do
		r -= e.weight
		if r <= 0 then return e.item, math.random(e.min, e.max) end
	end
end

local function buildCrates(info)
	local C = Config.Crates
	local spots = info.crateSpots
	for n = 1, math.min(C.count, #spots) do
		local k = math.random(n, #spots) -- partial shuffle: random distinct spots
		spots[n], spots[k] = spots[k], spots[n]
		local crate = part("Crate" .. n, Vector3.new(3, 2.4, 3), CFrame.new(spots[n]) * CFrame.Angles(0, math.random() * 6.28, 0), Color3.fromRGB(120, 100, 60), Enum.Material.WoodPlanks)
		local pp = prompt(crate, "Search", "Supply crate", C.searchSeconds)
		pp.Triggered:Connect(function(plr)
			if not alive(plr) then return end
			for _ = 1, C.rolls do
				local item, count = rollLoot()
				addToSatchel(plr, item, count)
			end
			pp:Destroy() -- finite: no refill
			crate.Color = Color3.fromRGB(40, 36, 30)
		end)
	end
end

-- Match lifecycle -------------------------------------------------------------------
newMatch = function()
	gen += 1
	matchOver, ready = false, false
	if folder then folder:Destroy() end
	local seed = math.random(1, 1000000000)
	RS:SetAttribute("Seed", seed)
	folder = Instance.new("Folder")
	folder.Name = "Match"
	folder.Parent = workspace
	RS:SetAttribute("Winner", "")
	RS:SetAttribute("Route", "")
	for _, t in teams do
		t.queue, t.building = {}, false
		for _, i in Config.ItemOrder do t.team:SetAttribute(i, Config.StartStock[i] or 0) end
		t.team:SetAttribute("Beacon", 0)
		t.team:SetAttribute("Building", "")
		t.team:SetAttribute("BuildProgress", 0)
		t.team:SetAttribute("CoreVisible", false)
		t.beacon = 0
		buildBase(t)
	end
	buildBeacon()
	if not Kit.ok then Kit.load() end
if not Templates.ok then Templates.load() end
	RS:SetAttribute("TplInfo", ("tpl ok=%s n=%d fail=%d"):format(tostring(Templates.ok), #Templates.names, Templates.fail))
	local g0 = gen
	local okb, info = xpcall(City.build, debug.traceback, folder, seed, { Config.Teams[1].base, Config.Teams[2].base, Config.Beacon.pos })
	if not okb then
		warn(info)
		RS:SetAttribute("BuildError", tostring(info):sub(1, 300))
		info = { crateSpots = {}, plots = 0, seed = seed }
	end
	if gen ~= g0 then return end
	buildCrates(info)
	ready = true
	for _, p in Players:GetPlayers() do
		for _, i in Config.ItemOrder do p:SetAttribute(i, 0) end
		spawnPlayer(p)
	end

	local g = gen -- Core tracking + Beacon loop for this match
	task.spawn(function()
		local dt = 0.25
		local B = Config.Beacon
		while gen == g and not matchOver do
			task.wait(dt)
			for _, t in teams do
				local c = t.core
				if c.Position.Y < -50 then dropCore(c, c:GetAttribute("Home")) end
				t.team:SetAttribute("CorePos", c.Position)
				local flat = (c.Position - B.pos) * Vector3.new(1, 0, 1)
				local inZone = flat.Magnitude <= B.radius
				t.team:SetAttribute("CoreVisible", inZone or enemyNear(t, c.Position, Config.Core.revealRadius))
				if inZone then
					if enemyNear(t, B.pos, B.contestRadius) then
						t.beacon = math.max(0, t.beacon - B.contestDecay * dt)
					else
						t.beacon += dt
					end
				else
					t.beacon = math.max(0, t.beacon - B.idleDecay * dt)
				end
				t.team:SetAttribute("Beacon", t.beacon / B.seconds)
				if t.beacon >= B.seconds then finish(t.def.name, "Beacon") return end
			end
		end
	end)
end

Players.PlayerAdded:Connect(setupPlayer)
Players.PlayerRemoving:Connect(function(plr)
	dropCoresOf(plr)
	task.defer(checkAttrition)
end)

newMatch()
for _, p in Players:GetPlayers() do setupPlayer(p) end
