-- Client input for the weapon: click/hold = fire toward the mouse, R = reload.
-- The server validates everything (rate, ammo, reload state, ray); this only sends a direction.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local Config = require(RS.Shared.Config)

local W = Config.Weapon
local plr = Players.LocalPlayer
local fire = RS:WaitForChild("Fire")
local reload = RS:WaitForChild("Reload")
local dropCore = RS:WaitForChild("DropCore")

local holding = false
local lastShot = 0

local function aimDirection()
	local cam = workspace.CurrentCamera
	local char = plr.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not (cam and root) then return nil end

	local loc = UIS:GetMouseLocation()
	local ray = cam:ViewportPointToRay(loc.X, loc.Y)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { char }
	local reach = ray.Direction * W.Range * 2
	local res = workspace:Raycast(ray.Origin, reach, params)
	local aim = res and res.Position or (ray.Origin + reach)

	local origin = root.Position + Vector3.new(0, W.OriginHeight, 0)
	local d = aim - origin
	if d.Magnitude < 0.5 then return nil end
	return d.Unit
end

local function tryFire()
	if plr:GetAttribute("Reloading") or (plr:GetAttribute("Ammo") or 0) <= 0 then return end
	local rate = W.FireRate
	local now = os.clock()
	if now - lastShot < 1 / rate then return end
	local dir = aimDirection()
	if not dir then return end
	lastShot = now
	fire:FireServer(dir)
end

UIS.InputBegan:Connect(function(input, processed)
	if processed then return end
	local t = input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
		holding = W.HoldToFire
		tryFire()
	elseif input.KeyCode == Enum.KeyCode.R then
		reload:FireServer()
	elseif input.KeyCode == Enum.KeyCode.G then
		dropCore:FireServer()
	end
end)

UIS.InputEnded:Connect(function(input)
	local t = input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then holding = false end
end)

RunService.RenderStepped:Connect(function()
	if holding then tryFire() end
end)
