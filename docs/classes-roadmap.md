# Outside the Wall: Playtest 14 movement baseline and first four classes

## Frozen baseline
- Immutable comparison branch: `baseline/playtest-14-camera` (created before Playtest 15 changes).
- Approved tuning preset: `docs/playtest14-baseline.json`.
- **Do not redesign the camera** while adding gameplay. Keep the successful quaternion rotation, smoothed yaw, collision-aware follow, and modest speed FOV/visual effects. Changes should be opt-in and user-tested.
- Playtest 15 changes only the hold-Ctrl low-speed target to **3**, versus previous walk target **9**. Speed above 11 while holding Ctrl remains momentum sliding. Sprint is ignored while crouched.
- Classes share baseline camera and most movement parameters. New modifiers are deliberately separate from `cfg` and do not overwrite saved settings.

## Selectable classes
| Class | Core role | Passive | F active | Cooldown |
| --- | --- | --- | --- | --- |
| Basic | Generalist | Neutral, original feel | Momentum Step: short directional burst | 4.5 s |
| Crafter | Terrain support | Neutral movement | Field Launch Pad: 14-second deployable jump pad | 9 s |
| Fighter | Forward pressure | Neutral movement | Breach Rush: strong forward charge with a brief momentum-preservation window | 7 s |
| Acrobat | Vertical traversal | +25% air steering; +15% wall rebound vertical lift | Air Dash: directional burst while airborne | 5.5 s |

## Controls
- Choose a class before ENTER MOVEMENT LAB.
- `B` or HUD CLASS button: return to class selection and pause play.
- `F`: unique active class ability; ability HUD displays ready state and cooldown.
- Other controls are unchanged: WASD, Shift, hold Ctrl, Space, Q/E, V, left click cannon, C settings, F3 camera debug.

## Future class extensions
1. Add class metadata to `public/classes.js` and a corresponding card to `public/index.html`.
2. Add active effect to `useClassAbility` in `public/movement.js`, preferably as a separate ability module once more roles exist.
3. Keep class modifiers distinct from shared camera settings; test with both third-person and first-person.
4. The next iteration can add resources/crafting, weapons/enemies, cooperative synergies, and a class-specific equipment inventory after mobility is solid.

## QA
- Browser module import loads `./classes.js`.
- Class selection button, Enter, B to return, F ability, cooldown and HUD.
- Verify original camera still rotates a full 360°, looks up/down, Q/E peeks, no snapping.
- Verify hold Ctrl at speed under 11 settles near 3, not 9; above 11 initiates slide; release Ctrl immediately ends crouch/slide.
