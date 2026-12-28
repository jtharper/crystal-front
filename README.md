# Crystal Front

https://crystalfront.us/

Browser RTS built with Three.js r128. Plays on desktop and mobile.

## Layout
- `index.html` – markup and script order
- `css/style.css` – all styling
- `js/` – classic scripts sharing one global scope, loaded in this order:
  - `core.js` – constants, factions, maps, unit/building data, shared state
  - `terrain.js` – height map, bridge decks, high-ground rules
  - `audio.js` – synthesized sound effects and announcer
  - `map.js` – map layouts and generation, ruined towns, terrain painting. `MAP_SEED` fixes one layout per map, so every match looks like
    the photo in the lobby; take new photos (`tools/map-photos.mjs`) after a change here
  - `sim.js` – entities, pathfinding, units, economy
  - `ai.js` – computer opponents
  - `game.js` – match setup and flow, fixed-step simulation (`simStep`, `TICK`), state fingerprint (`simHash`)
  - `cmd.js` – player commands: every game-changing action is a command (`issue` → `applyCmd`)
  - `net.js` – online 1v1: lockstep turns, lobby, room codes
  - `input.js` – touch, mouse and keyboard
  - `hud.js` – build tray and HUD
  - `shade.js` – shared surface shading: procedural noise, roughness, soft shadows, light through leaves and crystal, rim light, caustics, light from explosions
  - `render.js` – renderer, materials, textures
  - `models.js` – faction emblems, code-built stand-ins shown until a Blender model has arrived, terrain and scenery set-up
  - `world.js` – terrain meshes, bridges, weather, per-frame sync
  - `water.js` – water and ice surfaces, planar reflection
  - `post.js` – ambient occlusion, volumetric fog, bloom, colour grading, quality levels
  - `ground.js` – the ground: layered textures, roads, base slabs, craters, tracks
  - `pack.js` – packs textures on the graphics card (BC7) in the background, so full-size ones need a quarter of the memory
  - `art.js` – loads the Blender models (`models/`) and dresses them: team colour, lamps, damage, walking soldiers
  - `squad.js` – infantry squads: places in the formation, marching, shooting and falling one by one
  - `scenery.js` – trees, grass, rocks, cliffs, ruins, crystals and marks on the ground
  - `fx.js` – fire, smoke, dust, sparks and the light of explosions
  - `buildup.js` – a placed building goes up as a steel frame that gets its panels welded on (Helix: grows out of a web of light); a sold
    one comes apart the same way
  - `loading.js` – loading screen
  - `missions.js` – the campaign as data: characters, acts, intelligence, and one script per mission
  - `voices.js` – list of the recorded lines in `voice/`, made by `tools/voices.py`
  - `campaign.js` – runs a mission's script inside the simulation (class `Mission`: objectives, radio, reinforcements, attacks, timers), and
    the campaign map, briefing and result screens. Progress is kept in the browser (`cf-campaign`)
  - `main.js` – main loop and menu wiring
  - `lock.js` – keeps the mouse inside the game during a match (desktop)
  - `diag.js` – F3 performance overlay, GPU warning

Top-level code in a file may only call functions from the same or earlier files.

## Scale
Everything has the proportions of Kane's Wrath: a tile (`T`) is 32 units, a Command Yard covers 3 × 3 tiles, the hull of a light tank is
about 30 units long and a soldier stands 8 units tall.
- `UDEF` in `js/core.js`: `sz` is the size of a unit relative to its Blender model, `n` the number of soldiers in a squad, `r` the room a
  unit needs. Muzzle flashes, dust, wrecks, health bars, selection marks and clicking follow from these.
- Camera: `zDef()` is the distance at the start of a match, `ZMIN` and `zMax()` are the limits of the zoom (`js/core.js`), `camPitch()` is
  the viewing angle (`js/render.js`).
- The desktop interface grows with the window: `uiSize()` in `js/main.js` sets `--ui` (sidebar and panels) and `--mui` (menus), and
  `css/style.css` measures everything in them. Phones keep their own layout.

## Adding a mission
Add an entry to `MISSIONS` in `js/missions.js`: `map`, `sides` (faction, colour, corner, `ai` for a computer that builds a base, `yard`, `max` for
the most fighting units it keeps), `needs` (missions to finish first), `pos` (place on the campaign map in %), `brief`, `setup(m)` for what stands
there at the start and `script(m)`, a generator: `yield 3` waits three seconds, `yield ()=>test` waits until the test is true,
`yield m.talk([...])` until everybody has spoken. Places are tiles. `m.n(x)` and `m.k` scale numbers with the difficulty.
After new or changed lines, run `python3 tools/voices.py <model folder>` to record them (see the top of that file). The voices are made by
[Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0). A line without a recording is read by the browser's own voice.

Every mission is open from the start on a branch's preview and with `?unlock` in the address; the website keeps the normal order.

## Placing and turning buildings
Press to set the spot, drag to turn the front towards the cursor, release to build (`js/input.js`). `rot` counts quarter turns and may
lie anywhere between them, to the degree. At a quarter turn a building covers whole tiles; at any other angle `footprint` (`js/sim.js`)
decides which tiles it blocks (`cells`) and into which only a corner reaches (`edge`), and outlines are compared so that two buildings
never overlap. Use `boxB` and `boxLoc` for anything that depends on the shape of a building.

## Single-file build
`npm run build && python3 tools/bundle.py` writes `dist/crystal-front.html` for the iOS wrapper or offline play: everything
is inside, nothing is downloaded. It holds the half-size model textures; `--full` adds the full-size ones.

## Models, textures and effects
Everything is made by scripts in `blender/`, with Blender as a Python module (`pip install bpy==5.3.1 numpy scipy numba pillow fonttools`,
Python 3.13). No Blender window is needed, and nothing is drawn by hand or downloaded.

- `python blender/make.py tank_v htank_v` builds models and bakes their textures; without names it builds all of them.
  `--preview DIR` also renders a picture of each, `--look` renders the picture only.
  - `blender/models/*.py` – one function per model. Contract: 1 unit = 1 game unit, front to +X, Z up; muzzle positions
    (`MUZ` in `js/sim.js`), roof heights (`BTOP`) and the refinery dock must stay where they are.
  - `cfart.py` – shapes (hulls, plates, tracks, pipes, lamps...); `cfbake.py` – paint, wear and dirt, the texture bake and the
    `.glb` export; `pack.py` – picture compression and the half-size copies;
    `lod.py` – light copies of the soldiers for squads seen from far away.
- `ground.py` – ground textures, roads, craters and tracks; `trees.py` – trees, bushes and grass.
- `fx.py` – the films of fire, smoke and dirt, computed by a small gas simulation.
- `ui.py` – the metal frames and buttons of the interface, one set for each faction (`tex/ui/`).
- `campaign.py` – the campaign's pictures (`tex/campaign/`): the characters, modelled as distance fields, and the map of the Front;
  names pick single ones, `--draft` is a quick small one
- `keyart.py` – the picture behind the main menu and the title in metal (`tex/menu/`), made of the game's own models; `--draft` is a quick
  look. It takes about ten minutes at full size.
- `node tools/map-photos.mjs` photographs the maps for the lobby and the loading screen (after `npm run build`).

Each model has a `.glb` (one mesh per moving part, plus marked points) and textures: `_c` colour with the finish (metal, paint,
team paint) in alpha, `_n` normals and roughness, `_e` lamps; `_c2` and `_n2` are half-size copies for phones and Low graphics.
The game picks up a new model by its name (`ART_LIST` in `js/art.js`, kept up to date by `make.py`).

## Deploying (Cloudflare Pages, automatic)
Every push to `main` rebuilds and publishes the site.

- Build command: `npm run build` (runs `tools/build-web.mjs`)
- Output directory: `dist/web`

The build copies only what the browser needs, gives every model and texture an address with a content hash, serves three.js
from the site itself (installed from npm, pinned to 0.128.0) and writes Cloudflare cache rules (`_headers`).

Try a build locally: `npm install && npm run build && npm run serve`, then open http://localhost:8080.

## Raspberry Pi hosting
`npm run build && python3 tools/build_pi.py` writes `dist/crystal-front-pi.zip` (site + Caddy setup scripts).
See `tools/pi/README.md`.

## Online 1v1
Lockstep: both browsers run the same deterministic simulation and exchange only commands.
- The simulation advances in fixed steps of 1/60 s. Only simulation code may use the game random stream `rng()`;
  cosmetic code uses `vr()`. Presentation may depend on `ME` (the local side), game rules never.
- Player actions go through `issue(cmd)`; offline they run on the next step, online they are sealed per turn
  (6 steps = 100 ms) and run `delay` turns later on both machines. A state fingerprint is compared every 10 turns.
- `server/` is the relay: a Cloudflare Worker (`crystal-front-mp`) with a Durable Object per room that forwards
  messages between the two players. The site reaches it at `/mp/room/<CODE>` through the Pages Function in
  `functions/`, using the `ROOMS` binding declared in `wrangler.toml`.

Local test: `cd server && npm install && npm run dev` (relay on :8787), serve the game, and open it with
`?mp=ws://127.0.0.1:8787` in two browser windows.

Cloudflare setup (once): Workers & Pages › Create › Import a repository › `jtharper/crystal-front`, root directory
`server`, deploy command `npx wrangler deploy` (Worker name `crystal-front-mp`). Then redeploy the Pages project
so it picks up the `ROOMS` binding.
