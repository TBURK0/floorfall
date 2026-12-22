[Snapshot guide, goals and evidence index](SNAPSHOT_GUIDE.md) · [v002 release increment](snapshot_versions/v002/INCREMENT.jsonl) · latest cutoff: 76/129 canonical jobs; archive selective.

# Floorfall / Outside the Wall

A first-person scavenging and assembly game prototype in an abandoned futuristic city. Node.js 18+; no runtime dependencies to install.

## Play

Run `node server.js` and open [Floorfall match](http://localhost:3100/index.html?world=1&templates=1&match=1&district=1&room=FALL01). Choose a team and share a room code with other players on the same server. Use a separate browser profile or private window for another player.

WASD / mouse move and look; Shift sprints; Space jumps; Ctrl slides; E opens loot; hold E uses a chamber; I opens equipment; K opens the tabbed recipe book; hold C opens the available quick-craft wheel (release to craft); O tracks objectives and stations; left click fires; R reloads; X uses the +25-health syringe; J drops carried objects.

Choose a class with 2–5 large-item slots, keep track of health/crystal on the HUD, and scavenge finite shared crates with Take All, divide crystal manually, craft equipment and machine components, and pay to fabricate replacement bodies. Win through Ascension, the Capital Beacon or total attrition. [Rules, recipe flow, multiplayer setup and prototype limits](docs/floorfall-playable-match.md).

## Explore and tune

[Building exploration](http://localhost:3100/building-playtest.html) retains the free exploration tools, original movement abilities and chamber checkpoints. The main menu also links the procedural world, movement lab and building previews. These modes are separate from the authoritative resource match.

## Check

```sh
node --test tests/floorfall-match.test.cjs tests/floorfall-api.test.cjs
node tests/building-playtest.test.cjs
node tests/template-routes.test.cjs
```

Browser checks require Playwright Chromium. The single-process server checkpoints bodies, finite loot and district identity in data/floorfall-state.json. Restart resumes a compatible checkpoint; invalid or unsupported saves are preserved and refused. Keep backups. See docs/match-hosting.md for checkpoint rollback and private hosting limits. This is a shared gameplay prototype, with basic NPCs and client-predicted movement; it is not ready for competitive public hosting. GitHub Pages cannot run its Node backend.

[Project goals and verification channels](docs/verification/CHANNELS.md).
