# Floorfall V5 isolated review

Open `Floorfall_Weather_V5_Final_Review.rbxlx` in desktop Roblox Studio. Press F5. Do not connect the main Rojo server or publish this review.

- Z street, X terrace, C shop, V threshold, E edge; F gives back first-person control.
- 1 motion off, 2 standard, M cycles Standard → Reduced → Off; J logs a timestamped effect sample. 3/4 hide/show V4 dressing; V5 also suppresses automatically when those mounts disappear.
- T/Y exercise the fixed street/terrace humanoid out-and-back routes.

This builds one existing 3×3 pilot into a scoped review, not the main game. V5 adds a local 32-strand bounded rain pool, four low-opacity layers for one service-grille plume, and a slow neutral meter/readout cycle (no flashing, new fixture, emissive light or audio). Reduced mode uses eight strands, two plume samples and a steady indicator. Off restores the base readout color and hides both pools. No hologram or separate block-wide flashing sign was implemented; the subdued meter was approved instead. No city-wide wetness, closer-to-photo guarantee or substantive additional coverage.

V1/V2/V3 passed their scoped Studio reviews. V4 showed the same dressing geometry in Studio and passed the mechanical projection check; the final support-probe change adds the unchanged Roblox Baseplate only to the **audit** inclusion list. It and native A/B captures and final walks remain untested after the Windows battery shutdown. V4 source-driven renders verify mounting/scale only. V5 was built on cloud, tested via its actual shared Lua generator, and rendered into offline advancing samples. No native V5 Play, motion appearance, route, frame time or full-device validation. Remaining visual limits include visible terrace sliver, angular threshold wet patches, and flat or undressed surfaces beyond the pilot. These are review artifacts, not releases.

The exact added Weather module and client scripts parse with `texluac -p`. `test_weather.lua` checks the actual shared module; run `texlua test_weather.lua src/shared/Weather.luau`. `render_weather_samples.py` uses `texlua` and the prior native anchors/locked camera; it emits actual source-derived samples and illustrative projections, not Roblox renders. Blender, paid art assets and web resources are not needed. The built place is source embedded and ready for native Play verification.

