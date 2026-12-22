-- The "look" as data (GAME-FORMAT.md section 4). Edit numbers here; Look.server.luau applies them.
return {
	name = "kowloon megaslum night",
	palette = {
		ground = Color3.fromRGB(58, 62, 70),
		wall = Color3.fromRGB(44, 48, 56),
		cover = Color3.fromRGB(78, 70, 64),
		accent = Color3.fromRGB(255, 150, 60), -- sodium orange, lamps
		neon = Color3.fromRGB(0, 220, 200),    -- teal strips
		danger = Color3.fromRGB(255, 40, 120), -- magenta
	},
	light = {
		ClockTime = 15.5,
		Brightness = 1.2,
		Ambient = Color3.fromRGB(84, 92, 70),
		OutdoorAmbient = Color3.fromRGB(104, 116, 84),
		ColorShift_Top = Color3.fromRGB(150, 170, 110),
		EnvironmentDiffuseScale = 0.5,
		EnvironmentSpecularScale = 0.3,
		ExposureCompensation = 0.2,
	},
	atmosphere = { Density = 0.38, Offset = 0.1, Color = Color3.fromRGB(128, 146, 92), Decay = Color3.fromRGB(150, 156, 96), Glare = 0, Haze = 2.6 },
	clouds = { Cover = 0.92, Density = 0.85, Color = Color3.fromRGB(110, 124, 84) },
	bloom = { Intensity = 0.25, Size = 20, Threshold = 2 },
	grade = { TintColor = Color3.fromRGB(226, 234, 196), Saturation = -0.22, Contrast = 0.1 },

}
