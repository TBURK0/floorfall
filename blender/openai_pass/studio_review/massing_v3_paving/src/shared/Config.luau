-- Floorfall Roblox slice ("One life is expensive", Milestone 1 + Beacon-lite).
-- Numbers marked (data) come from public/floorfall-data.json; the rest are untuned proposals.
-- 1 stud is treated as 1 meter for gameplay distances.
return {
	Teams = {
		{ name = "Blue", color = BrickColor.new("Bright blue"), base = Vector3.new(-240, 0, 0) },
		{ name = "Orange", color = BrickColor.new("Deep orange"), base = Vector3.new(240, 0, 0) },
	},
	PlayerHealth = 100,
	PlayerSpeed = 16,

	ItemOrder = { "scrap", "parts", "boards", "dust" },
	Items = {
		scrap = { name = "Scrap", weight = 0.25 },   -- (data)
		parts = { name = "Parts", weight = 0.75 },   -- (data)
		boards = { name = "Electronics", weight = 0.5 }, -- (data)
		dust = { name = "Crystal dust", weight = 0.1 },  -- (data)
	},
	Capacity = 48,                                    -- (data) satchel kg
	BodyCost = { scrap = 8, parts = 2, boards = 1, dust = 8 }, -- (data)
	BodySeconds = 5,                                  -- (data)
	HoldSeconds = 2.5,                                -- (data) hold-E on the fabricator
	StartStock = { scrap = 8, parts = 2, boards = 1, dust = 8 }, -- ASSUMED: one guaranteed rebuild (design question 2)
	BuildPauseRadius = 6,                             -- (data) enemy this close pauses fabrication

	Crates = {
		count = 26, rolls = 2, searchSeconds = 0.8, -- spots come from the generated city
		loot = { -- weighted rolls
			{ item = "scrap", min = 2, max = 4, weight = 5 },
			{ item = "parts", min = 1, max = 2, weight = 3 },
			{ item = "boards", min = 1, max = 1, weight = 2 },
			{ item = "dust", min = 3, max = 6, weight = 4 },
		},
	},

	Core = { speedMul = 0.9, pickupSeconds = 0.4, revealRadius = 60 }, -- enemy sees Core only when this close or at the Beacon
	-- Beacon-lite: skips the component build; hold your Core in the zone. Design says 45 s (data).
	Beacon = { pos = Vector3.new(0, 0, 0), radius = 16, contestRadius = 18, seconds = 45, contestDecay = 2, idleDecay = 1 },
	ResultTime = 12,

	-- Hitscan pulse rifle (server raycasts; client only sends a direction). Infinite ammo in the slice (finite ammo deferred).
	Weapon = {
		Damage = 20, Range = 250, FireRate = 4, MagSize = 12, ReloadTime = 1.6,
		FireTolerance = 0.85, OriginHeight = 1.5,
		TracerTime = 0.07, TracerThickness = 0.15, TracerColor = Color3.fromRGB(255, 220, 120),
		HoldToFire = true,
	},
}
