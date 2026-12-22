-- Server-authoritative hitscan. Client sends a unit direction; server checks rate, ammo, reload, ray, team.
-- Shots pass through the shooter and teammates; only players on another team take damage.
local Players = game:GetService("Players")
local Debris = game:GetService("Debris")
local RS = game:GetService("ReplicatedStorage")
local W = require(RS.Shared.Config).Weapon

local Combat = {}
local fire = Instance.new("RemoteEvent")
fire.Name = "Fire"
fire.Parent = RS
local reloadRemote = Instance.new("RemoteEvent")
reloadRemote.Name = "Reload"
reloadRemote.Parent = RS

local state = {} -- [Player] = { last, reloading, token }

function Combat.refill(plr)
	local st = state[plr] or { last = 0, reloading = false, token = 0 }
	state[plr] = st
	st.token += 1
	st.reloading = false
	plr:SetAttribute("MagSize", W.MagSize)
	plr:SetAttribute("Ammo", W.MagSize)
	plr:SetAttribute("Reloading", false)
end

function Combat.reload(plr)
	local st = state[plr]
	if not st or st.reloading or (plr:GetAttribute("Ammo") or 0) >= W.MagSize then return end
	st.reloading = true
	plr:SetAttribute("Reloading", true)
	st.token += 1
	local token = st.token
	task.delay(W.ReloadTime, function()
		if state[plr] == st and st.token == token then
			st.reloading = false
			plr:SetAttribute("Ammo", W.MagSize)
			plr:SetAttribute("Reloading", false)
		end
	end)
end

local function tracer(from, to)
	local len = (to - from).Magnitude
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = W.TracerColor
	p.Size = Vector3.new(W.TracerThickness, W.TracerThickness, len)
	p.CFrame = CFrame.lookAt(from, to) * CFrame.new(0, 0, -len / 2)
	p.Parent = workspace
	Debris:AddItem(p, W.TracerTime)
end

fire.OnServerEvent:Connect(function(plr, dir)
	if typeof(dir) ~= "Vector3" then return end
	local mag = dir.Magnitude
	if mag ~= mag or mag < 0.9 or mag > 1.1 then return end
	dir = dir.Unit
	local char = plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local st = state[plr]
	if not (hum and root and st) or hum.Health <= 0 or st.reloading then return end
	local now = os.clock()
	if now - st.last < (1 / W.FireRate) * W.FireTolerance then return end
	local ammo = plr:GetAttribute("Ammo") or 0
	if ammo <= 0 then Combat.reload(plr) return end
	st.last = now
	ammo -= 1
	plr:SetAttribute("Ammo", ammo)

	local excluded = {}
	for _, p in Players:GetPlayers() do
		if p.Character and (p == plr or p.Team == plr.Team) then table.insert(excluded, p.Character) end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = excluded
	local origin = root.Position + Vector3.new(0, W.OriginHeight, 0)
	local res = workspace:Raycast(origin, dir * W.Range, params)
	if res then
		local model = res.Instance:FindFirstAncestorOfClass("Model")
		local victim = model and Players:GetPlayerFromCharacter(model)
		local vh = victim and model:FindFirstChildOfClass("Humanoid")
		if vh and vh.Health > 0 then vh:TakeDamage(W.Damage) end
	end
	tracer(origin, res and res.Position or (origin + dir * W.Range))
	if ammo <= 0 then Combat.reload(plr) end
end)
reloadRemote.OnServerEvent:Connect(Combat.reload)
Players.PlayerRemoving:Connect(function(plr) state[plr] = nil end)

return Combat
