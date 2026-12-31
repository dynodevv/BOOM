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

## Download v0.2.0

GitHub Releases ships ready-to-run archives for:

| Platform | Archive | Requirements |
| --- | --- | --- |
| Linux x86-64 | `boom-0.2.0-linux-x86_64.tar.gz` | glibc 2.34+ x86-64. Baseline x86-64 build (no AVX2/AVX-512 required). SDL2 is bundled. |
| macOS arm64 | `boom-0.2.0-macos-arm64.tar.gz` | Apple Silicon, macOS 15+. SDL2.framework is bundled. |
| Windows x86-64 | `boom-0.2.0-windows-x86_64.zip` | Windows 10/11 x86-64. Baseline x86-64 build (no AVX2/AVX-512 required). SDL2.dll is bundled. |

Each archive contains the game binary, `doom1.wad`, `README.md`, `LICENSE` (GPLv2), `NOTICE`,
`SHAREWARE_NOTICE.txt`, `licenses/` (SDL2, Blood runtime and shareware-WAD notices), and the SDL2
runtime.
Unpack it and run `./boom` (Linux/macOS) or `boom.exe` (Windows).

The Linux and Windows binaries are built and smoke-tested in this environment (Windows under
Wine). The macOS arm64 binary is cross-compiled and its Mach-O linkage/rpath checked, but it has not
been run on Apple hardware here.

## What changed in v0.2.0

This release brings BOOM much closer to 1:1 vanilla DOOM 1.10 parity and finishes the front-end,
rendering, audio and persistence passes:

- **Exact vanilla simulation parity.** DEMO1, DEMO2 and DEMO3 match vanilla DOOM 1.10 to their
  final tics: fixed-point player/mobj state, RNG index, movers, line specials, REJECT/BSP sight,
  enemy and weapon actions, pickups, damage, E1M8 boss/finale, status-bar face, intermission and
  inventory carryover are reference-verified.
- **Vanilla BSP/visplane software renderer.** Replaced the earlier portal renderer with DOOM's
  fixed-point BSP traversal, visplanes, drawsegs, texture mapping, sky, sprites, psprite projection
  and palette shifts. The 320x168 DEMO1 tic-1 view checksum matches vanilla bit-for-bit.
- **Vanilla audio.** Added OPL2/GENMIDI MUS playback (exact tables, envelopes, percussion, looping
  and `D_INTRO`→`D_INTROA`) and the two-layer 8-channel DMX stereo SFX mixer with origin tracking,
  attenuation, separation, `M_Random` pitch perturbation and priority stealing.
- **Complete front-end flow.** Vanilla menus, sound-volume sliders, screen/sensitivity options,
  prompts, F-key shortcuts, `am_map.c`-style automap, six save/load slots plus quicksave/quickload,
  cheats, Nightmare fast monsters/corpse respawn, death/respawn/finale flows and vanilla
  `f_wipe.c` melt transitions. Attract demos play behind the main-menu buttons, and the menu UI
  stays static while only the background melts.
- **Real persistence beside the executable.** Options (`boom.cfg`) and save slots
  (`doomsav0.dsg`–`doomsav5.dsg`) are stored next to the binary via `SDL_GetBasePath` and saved
  when quitting instead of going to `.config`/AppData.
- **Crash and hardening fixes.** Fixed OPL voice-reset/overflow traps, blockmap traversal loops,
  attract/finale stalls, malformed WAD/map/audio handling, and bounds/overflow edge cases.
- **Quit messages** now use the original DOOM 1 shareware pool (8 messages) without the unused
  development-only profanity strings found in the source release.
- **76 automated tests** cover simulation, renderer, front-end, crash hardening, audio, wipes,
  persistence and WAD-backed regression cases.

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

The v0.1.0 release matched the headless vanilla DOOM 1.10 reference build through **tic 3982**;
v0.2.0 closes that gap and matches all three shareware demos to their final tics.

## Current parity status

BOOM is being brought toward 1:1 parity with vanilla DOOM 1.10, but it is **not there yet**.

Reference-verified exact in the simulation core:

- **All three shareware demos (DEMO1/2/3) match vanilla DOOM 1.10 to their final tics** — player
  fixed-point position/angle/health/armor/ammo/weapons/cards, view height/z, RNG index, kill/item/
  secret counts, and the complete mobj state list. Regression tests cover all three demos.
- Exact `finesine`/`finecosine` 10240-entry lookup data, `m_random` P_Random table, fixed-point
  movement, `P_SlideMove`, friction, air control, blockmap traversal and pickup touching.
- Exact thinker list with vanilla ordering: mobjs, `p_doors.c` vertical doors, `p_plats.c`
  platforms, `p_floor.c` floors/stairs, `p_ceilng.c` ceilings/crushers, and `p_lights.c` light
  thinkers, including `P_ChangeSector`/`P_ThingHeightClip` crushing and blockmap ordering.
- Exact `p_sight.c` REJECT + BSP traversal `P_CheckSight`.
- Exact `p_spec.c`/`p_switch.c` line specials, switches/buttons, `EV_Teleport`/`P_TeleportMove`,
  donuts, stairs, scroll specials and `P_UpdateSpecials`.
- Full `p_enemy.c` action set (all DOOM 1.10 monsters, bosses, Arch-Vile, Pain Elemental, Revenant,
  Mancubus, Spider/Cyberdemon, Keen, Icon of Sin) and full `p_pspr.c` weapon actions.
- Exact `P_DamageMobj`/`P_KillMobj`, `P_TouchSpecialThing` pickups and messages, `P_DeathThink`
  and level reload respawn, inventory carry-over between maps, E1M8 boss death and episode finale.
- Exact vanilla single-player intermission `WI_Ticker`/stats screen, finale text screen, status-bar
  face state machine and status-bar widget layout.
- Exact title-screen attract loop: TITLEPIC 170 tics -> DEMO1 -> CREDIT 200 tics -> DEMO2 ->
  HELP2 200 tics -> DEMO3, with key/mouse opening the main menu while the loop continues behind
  the buttons.
- Self-referencing two-sided midtexture walls (E1M1's exit-room murals) are now traversed and drawn.
- **Vanilla BSP/visplane software renderer** ported from `r_bsp.c`/`r_segs.c`/`r_plane.c`/
  `r_things.c`/`r_draw.c`/`r_sky.c`/`r_main.c`: fixed-point BSP traversal, solidsegs/drawsegs,
  visplanes and span clipping, exact texture mapping/pegging and sky column mapping, sprite
  rotation/mirroring/fuzz/fullbright, exact psprite positioning, animation phase, fixed colormaps
  and `PLAYPAL` damage/bonus/radiation palette shifts. The 320x168 DEMO1 tic-1 view checksum matches
  vanilla bit-for-bit; hundreds of sampled demo frames matched except one rare sprite edge case.
- Vanilla front-end systems: `m_menu.c`-style pages, sound-volume sliders, screen/sensitivity
  options, nightmare/episode/quit/end-game prompts, F-key shortcuts, `am_map.c` automap modes,
  save/load slots (six slots plus quicksave/quickload), full cheat sequences, Nightmare fast
  monsters/corpse respawn, death/respawn/finale flow, vanilla `f_wipe.c` melt screen transitions,
  with the attract demo loop playing behind the main-menu buttons.
- **Audio:** OPL2 FM MUS playback using DOOM's `GENMIDI` bank with exact ROM/waveform tables,
  channel-sample delay, feedback/envelope/tremolo/vibrato behavior, percussion, looping and
  `D_INTRO` -> `D_INTROA` substitution; vanilla two-layer 8-channel DMX SFX mixer with origin
  tracking, distance attenuation, stereo separation, `M_Random` pitch perturbation and priority
  stealing. SDL audio uses `SDL_AudioStream` conversion and Windows/WASAPI-safe buffering.

Still approximate or missing (not 1:1 yet):

- Renderer: one rare sprite-edge overrun case differs by a few pixels in sampled reference frames;
  the HUD/status bar uses BOOM's layout outside the 3D viewport.
- Automap line discovery approximates `R_AddLine` visibility; save files use BOOM's JSON snapshot
  format rather than vanilla binary `.dsg` byte format; some menu/control-panel timer interactions
  and non-shareware retail assets remain untested.
- Options (`boom.cfg`) and save slots (`doomsav0.dsg`..`doomsav5.dsg`) are stored beside the
  executable (not in `.config`/AppData), so the directory must be writable to persist them.
- OPL register writes are applied immediately rather than through DMX/Nuked's tiny write buffer;
  OPL2 output is mono (as on OPL2 hardware) and legacy approximation arrays still use unpositioned
  sound calls.
- Non-shareware content and actions are implemented from source but not yet reference-tested
  against retail DOOM WADs (only shareware `DOOM1.WAD` demos/maps are covered by the harness).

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
- **Software renderer** — vanilla fixed-point BSP/visplane renderer with exact wall/flat/sky
  mapping, sprite rotations/mirroring/fuzz, weapon psprite projection, colormaps and palette shifts.
- **HUD and screens** — vanilla-style menus, sound options, automap, save/load slots, status bar,
  messages, help, pause, death/respawn, intermission, finale, and vanilla falling-sand melt wipes
  between gamestates. The title attract demos keep playing behind the main menu, and menu UI
  stays static over the melt while only the background transitions.
- **Persistent options and saves** — sound/music volume, screen size, sensitivity, messages,
  detail, gamma, quicksave slot and the six save slots live beside the executable (`boom.cfg` and
  `doomsav*.dsg`).
- **Audio** — vanilla two-layer DMX stereo 8-channel SFX mixer with spatial attenuation/panning and
  an OPL2/GENMIDI MUS player for `D_E1M*`, `D_INTRO(A)`, `D_INTER` and `D_VICTOR`.
- **Automation hooks** — headless simulation, screenshots, fixed camera, demo playback, and 76
  tests.

| | |
| --- | --- |
| ![E1M1](docs/screenshot-e1m1.png) | ![Action](docs/screenshot-action.png) |
| ![Combat](docs/screenshot-combat.png) | ![Automap](docs/screenshot-automap.png) |

## Running from source

Requirements on Linux: Blood 0.0.28, Clang 16+, SDL2 headers and library.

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

- **Linux:** uses system SDL2. Blood 0.0.28 refuses `$ORIGIN` rpaths in `package.blood`; release
  builds patch RUNPATH to `$ORIGIN` after linking and ship baseline-built `libSDL2-2.0.so.0`
  beside the binary.
- **macOS arm64:** `BLOOD_MACOSX_SDK=<MacOSX15.5.sdk> BLOOD_CC=<clang wrapper with -fuse-ld=lld and
  -isysroot>`; `blood build boom.main --target aarch64-apple-darwin -o boom`. The binary links
  `@rpath/SDL2.framework/Versions/A/SDL2` with Blood 0.0.28's allowed
  `-Wl,-rpath,@loader_path/lib`; ship `SDL2.framework` in a `lib/` directory next to the binary.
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
| `src/doom.blood` | Vanilla DOOM simulation core: RNG, mobjs, movement, hitscan, missiles, damage, pickups, AI, psprite weapons, sight |
| `src/doom_special.blood` | Exact vanilla doors, platforms, floors, ceilings, line specials, switches, teleporters, light triggers |
| `src/doom_enemy.blood` | Remaining vanilla `p_enemy.c` monster/boss actions |
| `src/doom_wi.blood`, `src/doom_st.blood` | Vanilla intermission ticker and status-bar face state machine |
| `src/render.blood`, `src/render_tables.blood` | Vanilla BSP/visplane software renderer and exact trig tables |
| `src/am_map.blood`, `src/saveg.blood`, `src/config.blood` | Vanilla-style automap, save/load snapshots and persistent options |
| `src/actors.blood` | Sprite collection for the DOOM mobj simulation |
| `src/game.blood` | Game/player state, input model, level flow, legacy movers/specials, psprite/weapon glue |
| `src/hud.blood` | Status bar, DOOM psprite weapon view, font, messages, automap, title/help/pause/death/intermission/victory screens |
| `src/audio.blood` | DMX loading, voice mixer, SDL audio queue pump |
| `src/music.blood` | MUS parsing, GENMIDI loading and OPL2 FM synthesis |
| `src/sdl.blood`, `src/sdl_shim.c` | SDL2 window/renderer/texture/input/audio bridge |
| `src/main.blood` | WAD discovery, CLI, fixed 35 Hz game loop, headless screenshot runner |
| `src/game_tests.blood`, `src/audio_tests.blood`, `src/config_tests.blood` | Simulation, renderer, front-end, crash-hardening, music, audio and persistence tests |
| `scripts/gen_doomdata.py` | Regenerates `src/doomdata.blood` from original DOOM 1.10 sources |

### Blood notes

The game state is plain data (`Game`, `Player`, `Map`, …); simulation runs at DOOM's 35 Hz tic rate
and rendering is a separate read-only pass over the same state. The world renderer only needs
`Assets`, `Map` and a `Camera`, which made the game logic testable without SDL. All `boom.*`
functions and helpers live in one namespace split across files, matching how the Blood standard
library is organized.

## Tests and checks

```sh
blood test        # 76 tests; WAD-backed tests skip automatically when no IWAD is present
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
