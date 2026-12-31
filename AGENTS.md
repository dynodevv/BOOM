# AGENTS.md

BOOM is a DOOM 1.10 rewrite in Blood (GPLv2). Match vanilla DOOM 1.10 behavior; see `README.md` for parity status, CLI flags, controls and cross-build details.

## Commands

- Toolchain is Blood 0.0.28 (`blood`; if missing from `PATH`, try `$HOME/.blood/bin/blood`). Linux builds need Clang 16+ and SDL2 headers/library.
- Full verification: `blood check && blood lint && blood test && blood build boom.main -o boom`
- Focused test: `blood test -k "substring"` or exact name `blood test 'boom.<test name>' --engine native`
- WAD-backed tests skip when no IWAD is present. Fetch shareware `doom1.wad` with `./scripts/fetch_wad.sh` (ignored by git).
- Headless smoke test: `./boom --headless --play E1M1 --ticks 1 --screenshot /tmp/opencode/shot.ppm`. Headless mode bypasses SDL init, config load/save and screen wipes.

## Blood and repository quirks

- Every `src/*.blood` file shares `namespace boom` and compiles as one package; add `pub` for cross-file visibility. Tests live in `src/*_tests.blood`.
- Never name a source file `*_spec.blood`; Blood excludes those from builds.
- `src/doomdata.blood` is generated from vanilla `linuxdoom-1.10` with `python3 scripts/gen_doomdata.py /path/to/linuxdoom-1.10 > src/doomdata.blood`; regenerate instead of hand-editing.
- `blood-lint.json` intentionally allows `large_copy_struct`, `bool_param_flag`, `unwired_export`; do not “fix” those findings by removing the config.
- Only `src/sdl_shim.c` is C (window/input/audio/clock shim). Game rules, rendering, menu logic and audio mixing stay in Blood.

## Architecture and invariants

- Entry point is `src/main.blood` (`boom.main`): CLI, fixed 35 Hz SDL loop, wipe presentation and config load/save. `src/game.blood` owns game state/menu/attract flow; `src/hud.blood` owns screen/menu drawing and `game_render`.
- Gameplay/rendering/audio are close ports of vanilla DOOM 1.10. Preserve exact RNG/M_Random call ordering, tic ordering and demo traces; tests assert DEMO1/2/3 final states and a bit-exact renderer checksum.
- Attract demos play behind the main-menu buttons. During wipes, render background with `game_render_background` and draw the menu with `draw_menu_overlay` so only the background melts.
- Options and saves persist beside the executable via `SDL_GetBasePath` (`src/config.blood`, `src/saveg.blood`): `boom.cfg` and `doomsav0.dsg`..`doomsav5.dsg`. Preserve `Game.data_dir` when loading/changing state; these runtime files are gitignored.
- `doom1.wad`, the `boom` binary, `boom.cfg` and `doomsav*.dsg` are ignored runtime/build artifacts; do not commit them.
