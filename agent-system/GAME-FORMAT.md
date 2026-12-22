# Game format: idea in, playable look out

You give ideas in any shape. I return a one-page **Brief**, then build in **gates**. You only approve gates. Everything below is the contract; a filled example is [briefs/outside-the-wall.md](briefs/outside-the-wall.md).

Sources: reel doc patterns (gray-box first, code = rules / models = art, vocabulary precision, distribution built in). Default target is Roblox; this repo's Three.js game remains a second target and supplies the Blender and CC0 asset pipeline.

## 1. The loop

| Gate | I deliver | You decide | Done when |
|---|---|---|---|
| G0 Brief | Filled brief from your raw idea; every guess marked `ASSUMED` | Edit / "yes" | No `ASSUMED` left, or you accepted them |
| G1 Gray-box | Playable boxes: loop works, scale right, 10-second onboarding | Is it fun? | Loop completes: earn -> spend -> risk -> repeat |
| G2 Look-dev | Graphics Setup applied to the gray-box (light, fog, post, palette), 3 fixed-camera screenshots | Pick/adjust the look | Screenshots approved |
| G3 Asset pass | Models swapped in one asset class at a time, each with a Model Card | Per-batch yes/no | Cards pass the checks in section 5 |
| G4 Proof | [PROOF.md](PROOF.md) checklist, what ran, what did not | Ship / iterate | Checklist honest |

Refine by replying in one line ("darker, more fog, rifle bigger"). I map that to a field, change only that field, and re-shoot the screenshots.

## 2. Raw idea (what you send)

Anything. Optional shorthand, one line each, skip what you do not care about:

```
Idea:  what the game is
Like:  references (games, reels, vibes)
Not:   things to avoid
Feel:  3 words
Target: roblox | threejs      (default: roblox)
```

## 3. Brief template (what I return)

```
# <Game / feature name>
Target: roblox | threejs          Loop template: wave+shop | day/night economy | sim clicker | PvPvE | extraction | other
One line: ...
Core loop: A -> B -> C -> back to A        (max 4 steps)
Player verbs: ...                          (max 5)
Choice at loop boundary: ...               (retention hook)
Win / lose: ...
Onboarding 10s: what the player sees and does first
Monetization hook: gamepass / dev product / cosmetic / none yet     (flag if skipped)
Growth hook: the one clip-able moment
Graphics Setup: (section 4)
Asset list: (section 5, one Model Card per row, gray-box id first)
Scope cut: what is explicitly NOT in v1
ASSUMED: every guess I made, one per line
```

## 4. Graphics Setup (the "look" as data)

One block, so a look can be saved, swapped and diffed. Values in `[]` are knobs.

```
look: <preset name>
render:   profile [ps1 | ps2 | hifi | clean]   internalHeight [288..1080]   msaa [on|off]
palette:  base [3 hex]  accent [1-2 hex]  emissive [hex]      # accents only on things the player must notice
light:    sun [color, intensity, angle]  hemi [intensity]  hdri [file]  shadows [on|off]
fog:      near [m]  far [m]  tint [rgb]
time:     hour [0-24]  weather [clear|overcast|rain|smog|snow]
post:     bloom [0-1]  grade [cold-filmic|warm|none]  vignette  grain  dither
materials: pack [cc0-textures/<id>]  roughness bias  grime [0-1]
budgets:  tris/scene [n]  draw calls [n]  texture px [n]  target fps [n]
```

Presets already in this repo (values read from code, not invented):

- `ps1`: `createRetroRenderer` height 288, 22 tone levels, saturation .76, pixel snap, ordered dither. `?profile=ps2` softens it (128 levels, .92 sat).
- `hifi` (rugged realism): `createHifiRenderer`, MSAA, 1/4-res bloom (threshold 1.1, strength .55), sun glare, cold filmic grade (teal shadows, warm highlights), vignette, fine grain, ACES.
- Time and weather: `environment-cycle.js`, URL `?time=0..24&weather=clear|overcast|rain|smog|snow`.
- HDRI/textures: `public/assets/cc0-hdri`, `public/assets/cc0-textures` (Poly Haven, CC0).

Adding a preset = one block like the above plus the one function it maps to. No new framework.

## 5. Model Card (one per asset)

```
id:        snake_case, matches filename
role:      what the player does with it / why it exists
stand-in:  gray-box primitive used in G1 (box/cylinder + size in meters)
scale:     real meters; checked against player height 1.8 m and door 2.1 m
style:     matches look: <preset>      polycount: <= n tris      tex: <= n px
source:    blender-script (tools/*.py) | CC0 pack | AI image -> low-poly | hand-modelled
materials: slot names; no unnamed materials
export:    .glb, +Y up, meters, applied transforms, origin at floor center
license:   CC0 / own / other  ->  entry in the pack's credits.json (source URL, author, retrieved date, changes)
check:     loaded in-engine next to the player, screenshot taken
```

Rejected without discussion: no license row, unverified license, scale never checked in-engine, texture over budget.

## 6. Target notes

**roblox (default).** Code lives in `roblox/` in Rojo layout (`default.project.json`, `src/shared|server|client`). Tunables live only in `src/shared/Config.luau`, so "make waves harder" is a number change. Rules: server owns currency, damage and purchases; client only sends requests and draws the HUD; gray-box with Parts first (enemy = red box, weapon = aura), swap meshes in G3; scale-check against the avatar (about 5 studs; confirm in Studio); UI buttons at least 44px; one gamepass + one dev product by day 1 (G3, after the loop is fun). Luau/DataStore/RemoteEvent patterns come from my own knowledge; no reel covers them.
Getting code into Studio, in order of preference: (1) Rojo sync (needs an install, I ask first); (2) paste scripts into Studio by hand, I give exact Service > Script names and types; (3) a Studio MCP if you want one (I ask first).
Per-game folder name = brief name; `roblox/` holds the current game.

**threejs (this repo's older game).** `.glb` under `public/assets/<pack>/`, license in `credits.json`, Blender generators in `tools/`, buildings in `manifest.json`. Verification is `node --test` plus Playwright screenshots.

## 7. Vocabulary I use, so your one-liners land

hit area, core loop, onboarding, gray-box, stand-in, LOD, draw call, tone mapping, bloom, grade, fog near/far, HDRI, roughness, emissive, UV, normal map, pivot/origin, collider vs visual mesh. Say any of these and I know exactly which field moves.

## 8. Guardrails

Ask first: installs, spending, publishing, committing, external downloads. Clone/IP work is out: reverse-engineer mechanics, build original names and art. Creator numbers from reels (16x installs, $4,500/mo) are claims, not facts.
