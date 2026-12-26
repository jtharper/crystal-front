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
  - `map.js` – map layouts and generation, terrain painting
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
  - `scenery.js` – trees, grass, rocks, cliffs, ruins, crystals and marks on the ground
  - `fx.js` – fire, smoke, dust, sparks and the light of explosions
  - `loading.js` – loading screen
  - `main.js` – main loop and menu wiring
  - `lock.js` – keeps the mouse inside the game during a match (desktop)
  - `diag.js` – F3 performance overlay, GPU warning

Top-level code in a file may only call functions from the same or earlier files.

## Single-file build
`npm run build && python3 tools/bundle.py` writes `dist/crystal-front.html` for the iOS wrapper or offline play: everything
is inside, nothing is downloaded. It holds the half-size model textures; `--full` adds the full-size ones.

## Models, textures and effects
Everything is made by scripts in `blender/`, with Blender as a Python module (`pip install bpy==5.3.1 numpy scipy numba pillow`,
Python 3.13). No Blender window is needed, and nothing is drawn by hand or downloaded.

- `python blender/make.py tank_v htank_v` builds models and bakes their textures; without names it builds all of them.
  `--preview DIR` also renders a picture of each, `--look` renders the picture only.
  - `blender/models/*.py` – one function per model. Contract: 1 unit = 1 game unit, front to +X, Z up; muzzle positions
    (`MUZ` in `js/sim.js`), roof heights (`BTOP`) and the refinery dock must stay where they are.
  - `cfart.py` – shapes (hulls, plates, tracks, pipes, lamps...); `cfbake.py` – paint, wear and dirt, the texture bake and the
    `.glb` export; `pack.py` – picture compression and the half-size copies.
- `ground.py` – ground textures, roads, craters and tracks; `trees.py` – trees, bushes and grass.
- `fx.py` – the films of fire, smoke and dirt, computed by a small gas simulation.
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
