# Game design reference photos — Dec 20, 2026

31 photos for Claude/Astra design context. Feed 4-6 at a time, not all 31.
Ask the model to extract parameters (palette, materials, density, lighting,
sign placement) before generating. Compare its screenshot against the
reference and iterate.

## Categories

- ttk-* (7): TTK Testing, the Roblox tactical FPS. Steal: PBR material
  wear, rubble and ground clutter, viewmodel framing, muted palette.
- readyornot-* (6): Ready or Not interiors and exteriors. Steal: prop
  density, realistic room dressing, light through doorways.
- insurgency-* (3): Insurgency Sandstorm maps. Steal: building massing,
  street layout, cover placement, sun angle.
- cyberpunk-* (4): Cyberpunk 2077. Steal: neon density, signage layering,
  wet street reflections, verticality.
- stray-* (3): Stray alleys. Steal: narrow street composition, lanterns
  and blade signs, cable runs, AC units, warm/cool color split. Closest
  match to the cyberpunk city game.
- ghostrunner-* (3): Ghostrunner. Steal: clean neon geometry, fog,
  silhouette readability.
- city-* (5): modular city kits and dense street scenes. Steal: kit-piece
  repetition with variation, facade rhythm.

## Prompt to use with them

> Here are reference photos. Before writing code, extract: palette (hex),
> materials, sign types and placement rules, clutter density per 10 studs,
> lighting setup. Turn that into generator parameters. Then generate one
> street block, screenshot street level, and critique it against these
> references. List what is missing before calling it done.

Sources in SOURCES.md. Reference only, do not ship these images in the game.
