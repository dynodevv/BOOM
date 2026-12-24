# BOOM — DOOM rewritten in Blood

**BOOM** (Blood DOOM) is DOOM, rewritten from scratch in the [Blood](https://blood-lang.org)
programming language. It loads the original DOOM WAD format and renders its maps, textures, flats,
sprites, palette, colormap and sky with a pure-Blood software renderer and game simulation. SDL2 is
used only as a thin host shim for a window, input events, and an audio device.

![Title screen](docs/screenshot-title.png)

> BOOM is an independent rewrite. No DOOM source code is compiled or linked into BOOM, and no DOOM
> assets are included in this repository.

## Current parity status

BOOM is being brought toward 1:1 parity with vanilla DOOM 1.10, but it is **not there yet**. The
latest pass fixed several clear mismatches:

- Diagonal walls no longer let you walk through them (the collision broad-phase rejected most of a
  diagonal line's length).
- Texture lookup is case-insensitive like DOOM's WAD lookup, so lowercase map sidedef names such as
  `support2`, `shawn2`, `stone` and `doorstop` resolve instead of rendering as holes.
- Monsters use DOOM's front-180° sight cone (`P_LookForPlayers(actor, false)`) instead of waking
  360° around themselves, so E1M1 no longer spawns a rush of shotgun guys behind your back.
- The title and pause menus now use DOOM's own `M_*` graphics at DOOM's coordinates and flow:
  main menu → skill select → episode select → level, plus Read This (`HELP1`/`HELP2`), the Options
  screen with working messages/mouse-sensitivity controls, and the Y/N quit confirmation.
- Weapon slots follow DOOM (1 fist, 2 pistol, 3 shotgun/chainsaw toggle, 4 chaingun, 5 rocket
  launcher) and the ARMS panel shows DOOM's 2–7 slot numbers instead of custom 1–6 numbers.
- Dying sinks the view to the floor and USE/Enter respawns the level instead of showing a custom
  "YOU DIED" dialog.
- A headless vanilla DOOM 1.10 reference build (in `/tmp`, not committed) is now used to compare
  frames and counts directly.
- THINGS skill bits are honoured (ITYTD/HNTR easy, HMP medium, UV/Nightmare hard) and `MF_AMBUSH`
  monsters no longer wake from gunfire without sight. E1M1 now spawns DOOM's actual 6 monsters on
  Hurt Me Plenty (verified against vanilla DOOM 1.10: 6 kills / 37 items / 3 secrets).
- Only `MF_COUNTITEM` things count toward the item total (health/armor bonuses, soul sphere,
  invulnerability, computer map, light amplification visor), not weapons/ammo/keys. Monster pain
  chances and the Baron fireball speed now match `info.c`; only ITYTD halves incoming damage.
- Screen size now uses DOOM's `screenblocks` geometry: default `screenblocks=9` gives the 288x144
  view with `FLOOR7_2`/`BRDR_*` border, and the weapon sprite scales with the view width. The
  Options screen-size thermometer now controls this.
- The custom "E1M1: Hangar" start message was removed (vanilla DOOM does not print it on spawn).
- DEMO lump playback (`--demo DEMO1|DEMO2|DEMO3`) reads DOOM's 4-byte demo ticcmds directly
  (`forwardmove`, `sidemove`, `angleturn`, `buttons`) and runs them through the same fixed 35 Hz
  simulation, so demos can be compared frame-by-frame against vanilla DOOM. At tic 1 and tic 10
  BOOM's player position/angle match the reference to sub-0.01 unit; E1M5 DEMO1 starts at
  (-224,-624) facing 90°, turret-skill HMP, pistol.

Still approximate or missing (not 1:1 yet): DOOM's full monster state tables and AI (reaction time,
sound propagation, blockmap movement, exact attack timings), save/load slots, the exact DOOM
software renderer (BSP/visplanes vs this portal renderer), exact status-bar face logic, DOOM's
intermission/finale screens, demo playback, and OPL-accurate music (the MUS player is a
from-scratch synth).

## What is in the box

- **Real WAD support** — reads shareware `DOOM1.WAD` (and Freedoom's `freedoom1.wad`), including the
  WAD directory, `PLAYPAL`, `COLORMAP`, `TEXTURE1` + `PNAMES` patch composition, flats, all sprite
  lumps, UI graphics, DMX sound effects and MUS music.
- **All nine Episode 1 maps** — E1M1 through E1M9, loaded from `VERTEXES`, `LINEDEFS`, `SIDEDEFS`,
  `SECTORS`, `THINGS`, `SEGS`, `SSECTORS` and `NODES`. The BSP tree is used for point-in-sector
  lookup and the original sector geometry drives movement, collision, sight and rendering.
- **Software renderer** — 320×200, 90° FOV, per-column portal traversal over the real map geometry:
  textured walls (upper, lower and masked mid textures, pegging flags), animated floors and
  ceilings, animated nukage/water/lava flats, scrolling textures, sky, palette + colormap lighting
  with Doom's distance falloff and fake wall contrast, and depth-buffered billboard sprites with
  all eight rotations.
- **DOOM gameplay** — WASD + mouse, id-style acceleration/friction, wall sliding and step height,
  walking/running, weapon bob, view bob, pickups with Doom's item/health/armor/ammo rules, keys,
  power-ups, backpack and auto-switch when out of ammo.
- **Weapons** — fist (with Berserk strength), pistol, shotgun (seven pellets), chaingun, rocket
  launcher (splash damage and self-damage) and chainsaw, with original first-person sprites and
  muzzle flashes.
- **Monsters and props** — zombiemen, shotgun guys, imps (fireballs + melee), demons, spectres,
  1000-HP Barons of Hell (fireballs + melee), explosive barrels with chain reactions, dropped
  ammo/weapons, blood and bullet puffs. Monsters wake on sight and gunfire, navigate toward the
  player, flinch, attack with wind-ups and leave corpses.
- **Map specials** — manual and automatic doors (stay-open, timed, locked, blazing, shootable),
  platforms and lifts, floor raises/lowers, stairs, donuts, switches with `SW1`→`SW2` texture
  changes, teleporters, damaging floors, flickering/strobing lights, secret sectors, secret exits
  (E1M3 → E1M9) and the E1M8 Baron-triggered floor (tag 666).
- **HUD and screens** — classic 32-pixel status bar with Doom's own patches (animated health face,
  big/small numbers, weapon slots, key cards), pickup/level messages, automap, title screen with
  skill selection, how-to-play screen, pause/death menus, between-level intermission stats,
  episode ending, and a full-screen automap.
- **Audio** — a Blood mixer for all DMX sound effects (11025 Hz, 16-bit) and a from-scratch MUS
  parser + wavetable/noise synthesizer that plays the original `D_E1M*`, `D_INTRO`, `D_INTER` and
  `D_VICTOR` tracks.
- **Difficulty** — five skill levels that scale damage taken and monster attack cooldowns.
- **Cheats** — type `iddqd` (god mode), `idkfa` (all weapons, ammo and keys), `idclip` or
  `idspispopd` (noclip) during play.
- **Automation hooks** — headless simulation, screenshots, fixed-camera inspection, and 22 tests.

| | |
| --- | --- |
| ![E1M1](docs/screenshot-e1m1.png) | ![Action](docs/screenshot-action.png) |
| ![Combat](docs/screenshot-combat.png) | ![Automap](docs/screenshot-automap.png) |

## Running

Requirements: Linux x86-64, Blood 0.0.19, Clang 16+, SDL2 headers and library.

```sh
./scripts/fetch_wad.sh          # downloads shareware DOOM1.WAD into ./doom1.wad
blood build boom.main -o boom
./boom
```

BOOM looks for `doom1.wad`, `DOOM1.WAD`, `doom.wad`, `freedoom1.wad`, `assets/doom1.wad` and
`wads/doom1.wad` in the working directory (plus `~/.local/share/boom/`), or pass `--wad PATH`.
Freedoom Phase 1 (`freedoom1.wad`) also works.

Other flags: `--play E1M3` (skip the title), `--skill 0..4`, `--nosound`, `--headless`,
`--ticks N`, `--screenshot out.ppm`, and for development `--auto`, `--cam x,y,angle`,
`--screen inter|victory|help|dead|pause|automap`.

### Controls

| Input | Action |
| --- | --- |
| `W` / `S` or `Up` / `Down` | Move forward / back |
| `A` / `D` | Strafe left / right |
| Left / Right arrows | Turn |
| Mouse | Turn (captured while playing) |
| Left mouse / `Ctrl` | Fire |
| `Shift` | Run |
| `E` / `Space` | Use: open doors, press switches |
| `1`–`5` | Fist, pistol, shotgun/chainsaw (tap `3` to toggle), chaingun, rocket launcher |
| `Tab` | Toggle automap |
| `F1` | Help screens |
| `Esc` | DOOM menu (pause) / back |
| `Enter` | Confirm menus, advance intermission |

## How it is built

Everything except `src/sdl_shim.c` is Blood. The package has no external dependencies beyond
`std`; the only FFI is the SDL2 host shim.

| File | Responsibility |
| --- | --- |
| `src/wad.blood` | WAD directory, palettes, colormaps, patch decoding, texture composition, flats, sprites, UI patches |
| `src/map.blood` | Map lumps → vertices, lines, sides, sectors, BSP nodes/subsectors, things; BSP point lookup |
| `src/render.blood` | Column portal renderer, walls/floors/ceilings/sky, lighting, animated flats, masked sprites |
| `src/actors.blood` | Monster/projectile/effect state, AI ticks, explosions, sprite collection |
| `src/game.blood` | Input model, player physics and collision, doors/lifts/triggers, weapons, damage, pickups, line specials, mode machine |
| `src/hud.blood` | Status bar, weapon view, font, messages, automap, title/help/pause/death/intermission/victory screens |
| `src/audio.blood` | DMX loading, voice mixer, SDL audio queue pump |
| `src/music.blood` | MUS parsing and real-time synthesis |
| `src/sdl.blood`, `src/sdl_shim.c` | SDL2 window/renderer/texture/input/audio bridge |
| `src/main.blood` | WAD discovery, CLI, fixed 35 Hz game loop, headless screenshot runner |
| `src/game_tests.blood` | WAD, map, door, pickup, weapon, explosion, boss, exit, music and audio tests |

### Blood notes

The game state is plain data (`Game`, `Player`, `Map`, …); simulation runs at DOOM's 35 Hz tic rate
and rendering is a separate read-only pass over the same state. The world renderer only needs
`Assets`, `Map` and a `Camera`, which made the game logic testable without SDL. All `boom.*`
functions and helpers live in one namespace split across files, matching how the Blood standard
library is organized.

## Tests and checks

```sh
blood test        # 22 tests; WAD-backed tests skip automatically when no IWAD is present
blood check
blood lint        # 0 findings
```

The WAD-backed tests use `doom1.wad` from the repo root when present (`scripts/fetch_wad.sh`).

## License and credits

BOOM's source is MIT-licensed (see `LICENSE`). DOOM is a trademark of id Software LLC, a ZeniMax
Media company; DOOM and its assets remain the property of their owners. BOOM ships no DOOM assets.
The shareware `DOOM1.WAD` is redistributable under id Software's shareware terms; Freedoom is
available under its own BSD-style license. Thanks to id Software for DOOM and to the Blood project
for the language and toolchain.
