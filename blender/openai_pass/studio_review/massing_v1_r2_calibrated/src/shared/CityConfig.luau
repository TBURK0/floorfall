-- Generated-city data: grid, districts, 12 building types x 3 variants (36 looks). Kowloon megaslum flavor,
-- blended with the design doc's cyber-industrial relics (riveted iron, pipes, arc-glass, steam).
-- Grid mirrors public/map-schema.json in spirit (concentric districts, weighted filler) at Roblox scale.
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end

return {
	tile = 40,        -- studs per grid tile
	grid = 15,        -- tiles per side (center tile is a road crossing: the Beacon plaza)
	roadEvery = 3,    -- road when (index - center) % roadEvery == 0
	radius = 7.2,     -- tiles; tiles beyond this are void
	plot = 32,        -- max building footprint (4 stud sidewalk margin)
	floorH = 4,
	emptyChance = 0.06,

	-- district by distance from center, in tiles
	districts = { { name = "capitol", max = 2.2 }, { name = "vertical", max = 4.2 }, { name = "industrial", max = 5.8 }, { name = "outer", max = 99 } },
	weights = {
		capitol = { CorpTower = 60, DataVault = 40 },
		vertical = { CorpTower = 25, MegaBlock = 30, CapsuleHotel = 15, DataVault = 15, Tenement = 15 },
		industrial = { FabPlant = 30, ReactorAnnex = 20, ScrapYard = 25, CoolantDepot = 25 },
		outer = { Tenement = 35, MarketArcade = 20, ShantyTerrace = 25, RipperClinic = 10, CapsuleHotel = 10 },
	},

	hues = {
		amber = rgb(235, 210, 120), red = rgb(150, 72, 52), magenta = rgb(196, 168, 104),
		teal = rgb(120, 150, 110), cyan = rgb(205, 205, 140), lime = rgb(150, 170, 90),
	},
	tones = { -- grimy concrete / painted plaster
		rgb(74, 76, 80), rgb(92, 86, 78), rgb(62, 70, 68), rgb(104, 94, 84), rgb(54, 58, 66), rgb(84, 74, 68), rgb(70, 82, 76),
	},
	rust = rgb(112, 70, 48),
	dark = rgb(18, 22, 28),
	sidewalk = rgb(58, 60, 64),
	litWarm = rgb(200, 180, 100), litCool = rgb(160, 170, 110),

	kanji = { "麺", "薬", "電", "旅館", "酒", "九龍", "霓虹", "診療", "工", "龍", "金", "夜市", "当" },
	latin = { "NOODLE", "CLINIC", "24H", "BAR", "HOTEL", "PAWN", "DATA", "LUCKY", "CYBER", "MEDS", "ARCADE", "VAULT" },

	-- Shapes: slab | stepped | arcade | stacks | yard | tower. Variant fields are per-shape; defaults filled in City.luau.
	-- floors={min,max}  fp={min,max} footprint fraction of plot  tones=index list  hue=name list
	-- roof: shanty | tanks | antennas | vents | billboard     win: lit | grid | led | none
	types = {
		Tenement = { shape = "slab", variants = {
			{ name = "Rust Slab", floors = { 8, 12 }, fp = { 0.85, 1 }, mat = "Concrete", tones = { 1, 2, 4 }, roof = "shanty", signs = 3, hue = { "amber", "red" } },
			{ name = "Green Slab", floors = { 10, 14 }, fp = { 0.8, 0.95 }, mat = "Concrete", tones = { 3, 7 }, roof = "tanks", signs = 3, hue = { "teal", "lime" } },
			{ name = "Laundry Slab", floors = { 6, 9 }, fp = { 0.9, 1 }, mat = "Brick", tones = { 2, 6 }, roof = "antennas", signs = 4, hue = { "magenta", "amber" } },
		} },
		MarketArcade = { shape = "arcade", variants = {
			{ name = "Noodle Lane", floors = { 2, 3 }, hue = { "red", "amber" }, roof = "billboard", signs = 4 },
			{ name = "Night Market", floors = { 3, 4 }, hue = { "magenta", "teal" }, roof = "shanty", signs = 5 },
			{ name = "Pawn Row", floors = { 2, 3 }, hue = { "lime", "amber" }, roof = "vents", signs = 3 },
		} },
		ShantyTerrace = { shape = "stepped", variants = {
			{ name = "Terrace Tiers", tiers = { 3, 4 }, hue = { "amber" }, tones = { 4, 6 }, mat = "WoodPlanks" },
			{ name = "Pipe Terrace", tiers = { 4, 5 }, hue = { "amber", "red" }, tones = { 1, 5 }, mat = "CorrodedMetal" },
			{ name = "Lantern Terrace", tiers = { 3, 5 }, hue = { "red", "magenta" }, tones = { 6, 2 }, mat = "Concrete" },
		} },
		RipperClinic = { shape = "slab", variants = {
			{ name = "Green Cross", floors = { 4, 6 }, fp = { 0.7, 0.9 }, tones = { 7, 3 }, roof = "antennas", signs = 4, hue = { "lime" } },
			{ name = "Chrome Clinic", floors = { 5, 7 }, fp = { 0.75, 0.9 }, tones = { 5, 1 }, roof = "vents", signs = 4, hue = { "cyan", "teal" } },
			{ name = "Back-Alley Surgery", floors = { 3, 5 }, fp = { 0.8, 1 }, tones = { 2, 4 }, roof = "shanty", signs = 3, hue = { "red", "lime" } },
		} },
		CapsuleHotel = { shape = "slab", variants = {
			{ name = "Capsule Stack", floors = { 7, 10 }, fp = { 0.7, 0.85 }, tones = { 5, 1 }, win = "grid", roof = "antennas", signs = 2, hue = { "cyan", "magenta" } },
			{ name = "Coffin Hotel", floors = { 9, 13 }, fp = { 0.6, 0.8 }, tones = { 1, 3 }, win = "grid", roof = "tanks", signs = 3, hue = { "amber", "teal" } },
			{ name = "Hourly Rates", floors = { 5, 8 }, fp = { 0.8, 0.95 }, tones = { 6, 4 }, win = "grid", roof = "billboard", signs = 3, hue = { "magenta", "red" } },
		} },
		FabPlant = { shape = "stacks", variants = {
			{ name = "Foundry", k = { 2, 3 }, kind = "stack", hue = { "amber" }, tones = { 5, 1 } },
			{ name = "Assembly Shed", k = { 1, 2 }, kind = "stack", hue = { "teal" }, tones = { 3, 5 } },
			{ name = "Smelter", k = { 3, 4 }, kind = "stack", hue = { "red", "amber" }, tones = { 1, 4 } },
		} },
		ReactorAnnex = { shape = "stacks", variants = {
			{ name = "Arc Reactor", k = { 1, 2 }, kind = "reactor", hue = { "cyan" }, tones = { 5, 1 } },
			{ name = "Fusion Cell", k = { 2, 3 }, kind = "reactor", hue = { "lime", "teal" }, tones = { 3, 5 } },
			{ name = "Overclock Hall", k = { 1, 3 }, kind = "reactor", hue = { "magenta" }, tones = { 1, 5 } },
		} },
		CoolantDepot = { shape = "stacks", variants = {
			{ name = "Tank Farm", k = { 3, 5 }, kind = "tank", hue = { "teal" }, tones = { 3, 7 } },
			{ name = "Pipe Yard", k = { 2, 4 }, kind = "tank", hue = { "amber" }, tones = { 1, 2 } },
			{ name = "Chem Store", k = { 2, 3 }, kind = "tank", hue = { "lime", "red" }, tones = { 7, 5 } },
		} },
		ScrapYard = { shape = "yard", variants = {
			{ name = "Container Stacks", rows = { 3, 4 }, hue = { "amber", "red" } },
			{ name = "Salvage Crane", rows = { 2, 3 }, hue = { "teal" }, crane = true },
			{ name = "Wreck Lot", rows = { 2, 3 }, hue = { "magenta", "lime" }, cars = true },
		} },
		CorpTower = { shape = "tower", variants = {
			{ name = "Monolith", floors = { 16, 24 }, kind = "monolith", hue = { "cyan" } },
			{ name = "Crown Tower", floors = { 14, 20 }, kind = "crown", hue = { "teal", "cyan" } },
			{ name = "Logo Block", floors = { 12, 18 }, kind = "logo", hue = { "magenta", "cyan" } },
		} },
		MegaBlock = { shape = "slab", variants = {
			{ name = "Sign Canyon", floors = { 13, 18 }, fp = { 0.9, 1 }, tones = { 1, 3 }, roof = "billboard", signs = 7, hue = { "magenta", "amber", "teal" } },
			{ name = "Housing Wall", floors = { 15, 20 }, fp = { 0.9, 1 }, tones = { 2, 4 }, roof = "tanks", signs = 6, hue = { "red", "amber" } },
			{ name = "Sky Slum", floors = { 12, 16 }, fp = { 0.85, 1 }, tones = { 5, 7 }, roof = "shanty", signs = 7, hue = { "lime", "magenta", "cyan" } },
		} },
		DataVault = { shape = "tower", variants = {
			{ name = "Server Vault", floors = { 6, 9 }, kind = "vault", hue = { "cyan" } },
			{ name = "Cold Storage", floors = { 7, 10 }, kind = "vault", hue = { "teal" } },
			{ name = "Black Archive", floors = { 8, 11 }, kind = "vault", hue = { "magenta" } },
		} },
	},

	cover = { chance = 0.4, clearRadius = 34 }, -- street barriers / wrecks, skipped near bases and Beacon
}
