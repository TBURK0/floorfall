-- Read-only HUD: team cache + body reserve, satchel, roster, Core compass, build/Beacon progress, result.
local Players = game:GetService("Players")
local Teams = game:GetService("Teams")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Config = require(RS.Shared.Config)
local plr = Players.LocalPlayer

local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
gui.Parent = plr:WaitForChild("PlayerGui")

local function label(anchor, pos, size, align)
	local l = Instance.new("TextLabel")
	l.AnchorPoint, l.Position, l.Size = anchor, pos, size
	l.BackgroundColor3, l.BackgroundTransparency = Color3.new(0, 0, 0), 0.5
	l.TextColor3, l.Font, l.TextSize = Color3.new(1, 1, 1), Enum.Font.Code, 16
	l.TextXAlignment, l.TextYAlignment = align or Enum.TextXAlignment.Left, Enum.TextYAlignment.Top
	l.RichText = true
	l.Parent = gui
	return l
end

local stats = label(Vector2.new(0, 1), UDim2.new(0, 8, 1, -8), UDim2.new(0, 330, 0, 170))
local top = label(Vector2.new(0.5, 0), UDim2.new(0.5, 0, 0, 8), UDim2.new(0, 460, 0, 48), Enum.TextXAlignment.Center)
local center = label(Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -60), UDim2.new(0, 420, 0, 44), Enum.TextXAlignment.Center)
local ammo = label(Vector2.new(1, 1), UDim2.new(1, -8, 1, -8), UDim2.new(0, 160, 0, 28), Enum.TextXAlignment.Right)
local banner = label(Vector2.new(0.5, 0.5), UDim2.new(0.5, 0, 0.35, 0), UDim2.new(0, 520, 0, 80), Enum.TextXAlignment.Center)
banner.TextSize, banner.Visible = 30, false

local function bearing(pos)
	local cam = workspace.CurrentCamera
	local look, d = cam.CFrame.LookVector, pos - cam.CFrame.Position
	return math.deg(math.atan2(look.X * d.Z - look.Z * d.X, look.X * d.X + look.Z * d.Z)) -- + = right
end

local function bodies(team)
	local n = math.huge
	for i, c in Config.BodyCost do n = math.min(n, math.floor((team:GetAttribute(i) or 0) / c)) end
	return n
end

local function compass(team, mine)
	local pos = team:GetAttribute("CorePos")
	if not pos or not (mine or team:GetAttribute("CoreVisible")) then return nil end
	local cam = workspace.CurrentCamera
	return ("%s CORE  %dm  %+d°"):format(team.Name:upper(), (pos - cam.CFrame.Position).Magnitude, bearing(pos))
end

RunService.RenderStepped:Connect(function()
	local mine = plr.Team
	local lines = {}
	if mine then
		local cache = {}
		for _, i in Config.ItemOrder do table.insert(cache, ("%s %d"):format(Config.Items[i].name, mine:GetAttribute(i) or 0)) end
		table.insert(lines, ("<b>%s TEAM CACHE</b>  CAN BUILD %d BODIES"):format(mine.Name:upper(), bodies(mine)))
		table.insert(lines, table.concat(cache, "  "))
		local sat, w = {}, 0
		for _, i in Config.ItemOrder do
			local n = plr:GetAttribute(i) or 0
			w += n * Config.Items[i].weight
			table.insert(sat, ("%s %d"):format(Config.Items[i].name, n))
		end
		table.insert(lines, ("SATCHEL %.1f/%d kg  %s"):format(w, Config.Capacity, table.concat(sat, " ")))
		table.insert(lines, "ROSTER")
		for _, p in mine:GetPlayers() do
			local s = "ALIVE"
			if p:GetAttribute("Fallen") then s = (mine:GetAttribute("Building") == p.Name) and "REBUILDING" or "AWAITING BODY" end
			if p:GetAttribute("HasCore") then s ..= " +CORE" end
			table.insert(lines, ("  %s  %s"):format(p.Name, s))
		end
		if plr:GetAttribute("Fallen") then table.insert(lines, "<b>YOU ARE DOWN: a teammate must rebuild you at the fabricator</b>") end
	end
	stats.Text = table.concat(lines, "\n")

	local tl = {}
	for _, t in Teams:GetTeams() do
		table.insert(tl, ("%s %d%%"):format(t.Name:upper(), math.floor((t:GetAttribute("Beacon") or 0) * 100)))
	end
	top.Text = ("BEACON (hold your Core in the zone)   CITY SEED %s\n"):format(tostring(RS:GetAttribute("Seed") or "-")) .. ((RS:GetAttribute("TplInfo") or "") .. " " .. (RS:GetAttribute("SpawnInfo") or "") .. "\n") .. (RS:GetAttribute("BuildError") and ("ERR " .. RS:GetAttribute("BuildError") .. "\n") or "") .. table.concat(tl, "   ")

	local cl = {}
	for _, t in Teams:GetTeams() do
		local c = compass(t, t == mine)
		if c then table.insert(cl, c) end
	end
	if mine and (mine:GetAttribute("Building") or "") ~= "" then
		table.insert(cl, ("REBUILDING %s  %d%%"):format(mine:GetAttribute("Building"), math.floor((mine:GetAttribute("BuildProgress") or 0) * 100)))
	end
	center.Text = table.concat(cl, "\n")

	ammo.Text = plr:GetAttribute("Reloading") and "RELOADING" or ("AMMO %d/%d"):format(plr:GetAttribute("Ammo") or 0, plr:GetAttribute("MagSize") or 0)

	local win = RS:GetAttribute("Winner") or ""
	banner.Visible = win ~= ""
	if win ~= "" then banner.Text = ("%s WINS\n%s"):format(win:upper(), (RS:GetAttribute("Route") or ""):upper()) end
end)
