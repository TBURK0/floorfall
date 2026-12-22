# Floorfall template critique

I inspected the five existing renders before modeling. This is a read of those frames and the corresponding source, not a Roblox screenshot or a claim about unseen faces. Several existing camera framings cut the roofs or street base; fix the portfolio views as well as the models.

| Existing frame | What is not working |
|---|---|
| `view_Tenement1.png` | The alternating window bands, balconies and AC blocks compete at roughly the same weight. Bright orange, cyan and pink windows distribute the eye across everything instead of drawing it to a stair/service seam. The tall rust pipes read as flat vertical stripes because the surrounds don't tell you what they connect to. Upper mass crops off; the visible edge doesn't explain where the tower steps or ends. |
| `view_Tenement2.png` | Changing the sign location and permutations of AC units is not enough to earn a distinct block identity. The taller blank pilasters and repeated projection depth make the facade look modular in the wrong way: a stack of copied residential floors, not a block infilled over decades. Lower bays read as closed charcoal boxes. |
| `view_MarketArcade1.png` | Cropped to the upper facade, it is almost indistinguishable from a short Tenement. Windows wrap the corner with no pause, and the small square AC units get more visual emphasis than an arcade entrance. The source has a lane and bridge, but the render doesn't show a wet, low, inviting route between storefronts. That is the selling feature, not another balcony. |
| `view_CorpTower1.png` | The cyan perimeter traces outline every comparable floor group. Instead of an expensive lobby, heavy first setback and a roof profile, the image reads as a stack of lit server boxes. Sparse little colored rectangles feel scattered over the black faces rather than inset into bays. Pedestal is cropped and the top is outside the frame. |
| `view_FabPlant2.png` | Strongest immediate archetype, but the rectangular front, one big sign and three nearly equally weighted bays read as a loading shed. The repeated glowing stack caps all compete with the brand plate; the horizontal cornice doesn't reveal a process train. The side should visibly carry a feed, return and discharge route, with decks at different heights. |

## Common cheap cues

- Nearly every window opening is flush and the frames have little inside/outside shadow. Put a dark collar, a second metal frame and a sill around a smaller glazing area. Use warm occupied pockets rather than making every third window a different neon color.
- Treat material history directionally. Put grime below windows and along downpipes, dark splash strips around the base, rough masonry on old panels and tighter shinier highlights on new equipment. A global noisy multiplier doesn't identify where water and soot actually ran.
- Random line glyphs inside one lit rectangle are a weak city identity. Use readable original house numbers, two-line workshop boards and a single hero sign per storefront or lane, with small painted numbers in supporting roles.
- Repeated width and thickness on floor slabs and windows give projected details equal priority. Keep ubiquitous seams very thin, use projected balconies on maybe one group per building, and spend the deepest recess on a real entrance or terrace.
- The dark close-up and bright floor bloom conceal too much: show a restrained neutral-lit three-quarter silhouette, a street frame that actually catches the entrance, and a second facade before judging whether a material works.

## Ranked fixes

1. **Change the plan and silhouette first.** Tenement: offset side volumes, mid-level terrace, smaller shanty crown. Tower: solid stone podium, shifted and narrower tower stages, rooftop utility crown. Plant: low processing hall beside taller reactor block, visible pipes and stacks of unequal height. Market: two unequal blocks with a real corridor and overhead bridge.
2. **Earn the ground floor.** Mark one main entry on each, provide real shop/counter depth, include the service side, and regulate the size of signs against a six-stud player figure before approving. Show street-level camera at signed entrances.
3. **Correct the detail scale.** Thin reveals, trims and intake vents; selective stairs, balconies, exposed conduits and bundled utility cable where they describe occupancy or access.
4. **Separate lighting from texture.** Use family-specific UV tiling, normalized tangent normals and grayscale roughness, moderate luminescence, keep reflectance consistent with the material; validate with daylight and a dark in-engine pass.
5. **Validate the engine asset, not just the illustration.** Reimport all chunks, check strictly below 17k triangulated faces, origin/bounds and detached signs, bridge clearance, UVs and path dependencies; then set up simple anchored Roblox collision proxies rather than accepting concave per-object defaults.



---

# Overgrown: draft render self-critique and fixes

The neon prototypes above are the old brief, not the art target for the overgrown delivery.

| Evidence | What was wrong in the draft | What changed before export |
|---|---|---|
| `overgrown/Tenement_SiltCourt_street_draft.png` → `overgrown/Tenement_SiltCourt_street.png` | The main brick block read as intact and hotel-like. The shutters and sign were too close to or inside the blank wall. Thin vines disappeared into the silhouette. Identical flat-topped breaks looked like a designed parapet. | Moved shutters and signage outside the face, connected the sign and lamp to a remnant awning, added two broken masonry balconies with rebar openings and roof-edge foliage. Anchored the vines outside the wall, then made longer strands and broader silhouettes. Used sloped broken tops, and put a surviving terrace over a visibly leaning slab. |
| `overgrown/FabPlant_RailWreck_street_draft.png` → `overgrown/FabPlant_RailWreck_street.png` | The draft camera hid the railcar behind the shutdown building. The smog compressed the shutter, car and ribs into almost one tone, while the wet foreground looked like a mirror. | Moved the derelict car into the forward service yard and reversed the low camera to reveal it, with rail ties still visible. Retained green smog but increased large diffuse fill, softened reflection, used a muted neutral bounce, and eased the fog density in close- and high-angle renders. |
| Geometry pass: civic signs and market nameplate | A few plan-facing signs would float or be buried when the ruined mass changed. A slab test found a tilted slab clipping through the plot floor. | Matched each civic sign to the actual occupied facade, backed it with a shortened steel canopy, and added a portal frame to the market nameplate. Calculated ground contact on tilted pieces before export. |

## Remaining critique
- The 30-stud base limits how much real debris the street can hold; preserve walkable space rather than filling every blank edge. SiltCourt and the market benefit most from a scene-dressing pass with level context. Do not reuse one ruined silhouette across a whole row of plots.
- The flat windows are deliberately dark, but a real gameplay camera may need silhouette and doorway contrast. Test on a grey-green street under wildly different sky values before adding any new emissive. Use roughness and diffuse fill, not neon, to gain separation.
- Tiled damp-streak maps give directional wear, not unique footprint-level water flow. Near-camera hero damage can use one or two local decals or geometry patches if real Studio review warrants it. Hidden collision, texture wrapping and real performance still need an engine pass.

- Intermediate RailWreck review from the new yard-side camera caught a detached vine at the empty edge. Its anchor wrongly used the reactor block's footprint for the rail-yard variant. The final generator anchors side vines to each variant's existing wall and also corrected facade offsets on the tower and tenement. The check is chiefly visual, not general foliage collision certification.
