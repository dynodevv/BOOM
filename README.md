# BOOM — DOOM rewritten in Blood

**BOOM** (Blood DOOM) is DOOM, rewritten in the [Blood](https://blood-lang.org)
programming language. It loads the original DOOM WAD format and renders its maps, textures, flats,
sprites, palette, colormap and sky with a pure-Blood software renderer and game simulation. SDL2 is
used only as a thin host shim for a window, input events, and an audio device.

![Title screen](docs/screenshot-title.png)

> BOOM is an independent project, not affiliated with or endorsed by id Software or ZeniMax Media.
> Its DOOM 1.10 simulation core is a Blood translation/adaptation of id Software's GPLv2-released
> DOOM source code, so BOOM is distributed under the GNU General Public License version 2 (see
> `LICENSE` and `NOTICE`). No DOOM assets are included in this source repository; release archives
> bundle the freely redistributable shareware `DOOM1.WAD` under id Software's shareware terms and
> the SDL2 runtime under its zlib license.

## Download v0.1.0

GitHub Releases ships ready-to-run archives for:

| Platform | Archive | Requirements |
| --- | --- | --- |
| Linux x86-64 | `boom-0.1.0-linux-x86_64.tar.gz` | glibc 2.28+ x86-64. Baseline x86-64 build (no AVX2/AVX-512 required). SDL2 is bundled. |
| macOS arm64 | `boom-0.1.0-macos-arm64.tar.gz` | Apple Silicon, macOS 15+. SDL2.framework is bundled. |
| Windows x86-64 | `boom-0.1.0-windows-x86_64.zip` | Windows 10/11 x86-64. Baseline x86-64 build (no AVX2/AVX-512 required). SDL2.dll is bundled. |

Each archive contains the game binary, `doom1.wad`, `README.md`, `LICENSE` (GPLv2), `NOTICE`,
`SHAREWARE_NOTICE.txt`, `licenses/` (SDL2, Blood runtime and shareware-WAD notices), and the SDL2
runtime.
Unpack it and run `./boom` (Linux/macOS) or `boom.exe` (Windows).

The Linux and Windows binaries are built and smoke-tested in this environment (Windows under
Wine). The macOS arm64 binary is cross-compiled and its Mach-O linkage/rpath checked, but it has not
been run on Apple hardware here.

## What changed in v0.1.0

This release is a large gameplay/engine pass and a round of essential playability fixes:

- **Maps are no longer mirrored.** The renderer's camera right vector was opposite DOOM's; E1M1's
  opening view now matches vanilla DOOM's orientation.
- **Turning and strafing match DOOM's left/right conventions.** Right arrow / mouse-right turn
  right, left turns left, and A/D strafe correctly.
- **Weapons fire and animate again.** Player weapon sprites are now driven by DOOM's real psprite
  state machine, including muzzle flashes, raise/lower, and weapon switching. A quick mouse click
  is latched instead of being dropped between frames.
- **Monsters, pickups, projectiles, blood, puffs and corpses are drawn from the real DOOM mobj
  simulation** rather than the old placeholder arrays.
- **Level exits work again.** Exit switches trigger the intermission, and Enter advances to the
  next map (including E1M3's secret exit to E1M9).
- **Window scaling no longer crops the UI.** The 320x200 frame fills the whole window at any size
  (classic 4:3 stretch by default) instead of using SDL's overscan mode.
- **New vanilla DOOM 1.10 simulation core** in `src/doom.blood`: exact `P_Random`/`RNDTABLE`,
  fixed-point mobjs, DOOM state tables/actions, blockmap thing/line traversal, REJECT-matrix sight
  checks, `P_TryMove`/`P_SlideMove`, hitscan/puffs/blood, missiles/explosions, pickups, damage,
  enemy AI, and psprite weapon logic.
- **Linux, macOS and Windows builds** are configured in `package.blood`; release archives bundle
  the matching SDL2 runtime and shareware WAD.

Verified against a headless vanilla DOOM 1.10 reference build: BOOM's DEMO1 player position, angle,
health, armor, ammo, weapon and RNG call sequence match the reference through **tic 3982**. The
next known divergence (tic 3983) is a one-tic lift/platform height timing difference.

## Current parity status

BOOM is being brought toward 1:1 parity with vanilla DOOM 1.10, but it is **not there yet**.

Working and reference-verified in the new engine:

- DOOM fixed-point player movement, `finesine`/`finecosine` tables, `P_SlideMove`, friction and
  air control; blockmap collision and pickup touching.
- Exact DOOM RNG, mobj state machine and `info.c` tables (states, mobjinfo, sounds, flags, damage,
  pain chances, speeds, radii, heights).
- Map thing spawning by skill bits, `MF_AMBUSH`, sound propagation (`P_NoiseAlert`), REJECT-based
  sight rejection, enemy chase/movement/attack actions for shareware monsters, pain/death/drops.
- Hitscan aiming/traces, puffs, blood, bullet/shotgun/chaingun/rocket/punch/chainsaw psprite
  actions, ammo and weapon switching.
- Doors/platforms/floor movers (still partly legacy), line specials, switches, teleporters,
  damaging floors, secrets, lights, intermission and level flow.
- Rendering: walls/floors/ceilings/sky/sprites/psprites, palette/colormap lighting, HUD, menus,
  automap, title/help/intermission/victory screens.

Still approximate or missing (not 1:1 yet):

- The renderer is a portal column renderer, not DOOM's exact BSP/visplane renderer; sprite frame
  flipping for mirrored rotations and some lighting/sky details differ.
- Legacy sector movers are still updated after thinkers instead of being exact `p_doors.c` /
  `p_plats.c` / `p_floor.c` thinkers; this causes the DEMO1 divergence at tic 3983 and some
  crusher/platform edge cases.
- `P_CheckSight` uses the REJECT matrix plus a line loop rather than DOOM's full BSP sight
  traversal.
- Non-shareware monster actions (and some boss/keen specials) are incomplete stubs.
- Death currently freezes the world on the death screen instead of running DOOM's full
  `P_DeathThink` world simulation.
- Save/load slots, full intermission/finale parity, exact status-bar face logic, attract-demo loop,
  and OPL-accurate music (the MUS player is a from-scratch synth) are not done.

## What is in the box

- **Real WAD support** — reads shareware `DOOM1.WAD` (and Freedoom's `freedoom1.wad`), including
  WAD directory, `PLAYPAL`, `COLORMAP`, `TEXTURE1` + `PNAMES`, flats, sprites, UI graphics, DMX
  sounds and MUS music.
- **All nine Episode 1 maps** — E1M1 through E1M9, with BSP point lookup, blockmap, REJECT matrix,
  sector geometry, line specials, doors, lifts, stairs, switches, teleporters, secrets, E1M8 boss
  floor and E1M3's secret exit.
- **DOOM gameplay core** — fixed-point player/mobj physics, exact DOOM RNG and state tables,
  shareware monsters (zombiemen, shotgun guys, imps, demons, spectres, Barons), barrels, projectiles,
  hitscan weapons, pickups, keys, power-ups, armor, damage and drops.
- **Software renderer** — 320×200, 90° FOV, textured walls (upper/lower/masked mid), floors/ceilings,
  animated flats, scrolling textures, sky, palette/colormap lighting, depth-buffered sprites and
  DOOM psprite weapon rendering.
- **HUD and screens** — status bar with DOOM patches, messages, automap, title/skill/episode menus,
  help, options, pause, death/respawn, intermission and episode ending.
- **Audio** — Blood mixer for DMX sound effects and a from-scratch MUS parser + synthesizer for
  `D_E1M*`, `D_INTRO`, `D_INTER` and `D_VICTOR`.
- **Automation hooks** — headless simulation, screenshots, fixed camera, demo playback, and 24
  tests.

| | |
| --- | --- |
| ![E1M1](docs/screenshot-e1m1.png) | ![Action](docs/screenshot-action.png) |
| ![Combat](docs/screenshot-combat.png) | ![Automap](docs/screenshot-automap.png) |

## Running from source

Requirements on Linux: Blood 0.0.19, Clang 16+, SDL2 headers and library.

```sh
./scripts/fetch_wad.sh          # downloads shareware DOOM1.WAD into ./doom1.wad
blood build boom.main -o boom
./boom
```

BOOM looks for `doom1.wad`, `DOOM1.WAD`, `doom.wad`, `freedoom1.wad`, `assets/doom1.wad` and
`wads/doom1.wad` in the working directory (plus `~/.local/share/boom/`), or pass `--wad PATH`.
Freedoom Phase 1 (`freedoom1.wad`) also works.

Other flags: `--play E1M3` (skip the title), `--skill 0..4`, `--nosound`, `--headless`,
`--ticks N`, `--demo DEMO1`, `--screenshot out.ppm`, and for development `--auto`,
`--cam x,y,angle`, `--trace`, `--dumpstate`, `--screen inter|victory|help|dead|pause|automap`.

### Controls

| Input | Action |
| --- | --- |
| `W` / `S` or `Up` / `Down` | Move forward / back |
| `A` / `D` | Strafe left / right |
| Left / Right arrows | Turn left / right |
| Mouse | Turn (captured while playing) |
| Left mouse / `Ctrl` | Fire |
| `Shift` | Run |
| `E` / `Space` | Use: open doors, press switches |
| `1`–`5` | Fist, pistol, shotgun/chainsaw (tap `3` to toggle), chaingun, rocket launcher |
| `Tab` | Toggle automap |
| `F1` | Help screens |
| `Esc` | DOOM menu (pause) / back |
| `Enter` | Confirm menus, advance intermission |

## Cross-platform builds

`package.blood` has Linux, macOS and Windows `Ffi.Link` sections. Cross builds use SDL2 headers and
runtime libraries under `.deps/sdl2/` (git-ignored):

- **Linux:** uses system SDL2; the release binary is linked with `RUNPATH=$ORIGIN` and ships
  `libSDL2-2.0.so.0` beside it.
- **macOS arm64:** `BLOOD_MACOSX_SDK=<MacOSX15.5.sdk> BLOOD_CC=<clang wrapper with -fuse-ld=lld and
  -isysroot>`; `blood build boom.main --target aarch64-apple-darwin -o boom`. The binary links
  `@rpath/SDL2.framework/Versions/A/SDL2` with rpath `@executable_path`; ship `SDL2.framework` next
  to it.
- **Windows x86-64:** `blood build boom.main --target x86_64-pc-windows-msvc -o boom.exe` with
  Windows SDK libs on `LIB` and headers under `.deps/winsdk/`; ship `SDL2.dll` next to it.

## How it is built

Everything except `src/sdl_shim.c` is Blood. The package has no external dependencies beyond
`std`; the only FFI is the SDL2 host shim.

| File | Responsibility |
| --- | --- |
| `src/wad.blood` | WAD directory, palettes, colormaps, patch decoding, texture composition, flats, sprites, UI patches |
| `src/map.blood` | Map lumps → vertices, lines, sides, sectors, BSP nodes/subsectors, things, blockmap, REJECT |
| `src/doomdata.blood` | Generated DOOM 1.10 tables: states, mobjinfo, flags, action IDs, sounds, RNG table, tantoangle, sprite names |
| `src/doom.blood` | Vanilla DOOM simulation core: RNG, mobjs, thinkers, movement, hitscan, missiles, damage, pickups, AI, psprite weapons, sight |
| `src/render.blood` | Column portal renderer, walls/floors/ceilings/sky, lighting, animated flats, masked sprites |
| `src/actors.blood` | Sprite collection for the DOOM mobj simulation |
| `src/game.blood` | Game/player state, input model, level flow, legacy movers/specials, psprite/weapon glue |
| `src/hud.blood` | Status bar, DOOM psprite weapon view, font, messages, automap, title/help/pause/death/intermission/victory screens |
| `src/audio.blood` | DMX loading, voice mixer, SDL audio queue pump |
| `src/music.blood` | MUS parsing and real-time synthesis |
| `src/sdl.blood`, `src/sdl_shim.c` | SDL2 window/renderer/texture/input/audio bridge |
| `src/main.blood` | WAD discovery, CLI, fixed 35 Hz game loop, headless screenshot runner |
| `src/game_tests.blood` | WAD, map, door, pickup, weapon, explosion, boss, exit, music and audio tests |
| `scripts/gen_doomdata.py` | Regenerates `src/doomdata.blood` from original DOOM 1.10 sources |

### Blood notes

The game state is plain data (`Game`, `Player`, `Map`, …); simulation runs at DOOM's 35 Hz tic rate
and rendering is a separate read-only pass over the same state. The world renderer only needs
`Assets`, `Map` and a `Camera`, which made the game logic testable without SDL. All `boom.*`
functions and helpers live in one namespace split across files, matching how the Blood standard
library is organized.

## Tests and checks

```sh
blood test        # 24 tests; WAD-backed tests skip automatically when no IWAD is present
blood check
blood lint        # 0 findings
```

The WAD-backed tests use `doom1.wad` from the repo root when present (`scripts/fetch_wad.sh`).

## License and credits

BOOM is free software: you can redistribute it and/or modify it under the terms of the **GNU
General Public License, version 2** (see `LICENSE`). Portions of the code, including
`src/doom.blood`, `src/doomdata.blood` and the DOOM simulation logic in `src/game.blood`, are
translated/adapted from id Software's GPLv2 `linuxdoom-1.10` source. See `NOTICE` for the full
attribution and modification notice, and `licenses/` for the bundled third-party licenses.

DOOM is a trademark of id Software LLC, a ZeniMax Media company; DOOM and its assets remain the
property of their owners. BOOM's source repository ships no DOOM assets. Release archives bundle
the original, unmodified shareware `DOOM1.WAD`, which is redistributable under id Software's
shareware terms and is not covered by BOOM's GPLv2 license (`licenses/DOOM1_WAD_NOTICE.txt`), plus
SDL2 under its zlib license (`licenses/SDL2.txt`) and the Blood runtime under the MIT license
(`licenses/Blood.txt`). Thanks to id Software for DOOM and to the Blood project for the language
and toolchain.
