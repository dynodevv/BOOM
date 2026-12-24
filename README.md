# BOOM — DOOM rewritten in Blood

**BOOM** is DOOM, rewritten from scratch in the [Blood](https://blood-lang.org) programming language.
It reads the original DOOM WAD format and renders its maps, textures, sprites and palette with a
[pure-Blood software renderer and game simulation](src/), with SDL2 used only as a thin window,
input, and audio device shim.

> This is an independent rewrite. No DOOM source code is linked or compiled into BOOM, and no
> DOOM assets are included in this repository.

## Running

You need a DOOM-compatible IWAD. The freely redistributable shareware `doom1.wad` (or Freedoom's
`freedoom1.wad`) works:

```sh
./scripts/fetch_wad.sh          # downloads shareware DOOM1.WAD into ./doom1.wad
blood build boom.main -o boom
./boom
```

BOOM looks for `doom1.wad`, `DOOM1.WAD`, `doom.wad`, `freedoom1.wad` and `assets/doom1.wad` in
the current directory, or pass `--wad PATH`.

### Controls

| Input | Action |
| --- | --- |
| `W A S D` / arrows | Move and turn |
| Mouse | Turn (arrow keys work too) |
| Left mouse / `Ctrl` | Fire |
| `Shift` | Run |
| `E` / `Space` | Use / open doors / press switches |
| `1`–`6` | Weapons: fist, pistol, shotgun, chaingun, rocket launcher, chainsaw |
| `Tab` | Automap |
| `Esc` | Pause / menu |
| `F1` | Help |

## Development

```sh
blood test       # pure tests
blood check      # type/ownership/effects check
blood lint       # style and dead-code lint
```
