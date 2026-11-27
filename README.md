# Replay Clips (Decky plugin)

Always-on replay buffer for Gaming Mode (gamescope) using
[gpu-screen-recorder](https://git.dec05eba.com/gpu-screen-recorder/about/). Controlled from the
Quick Access menu. Built for NVIDIA setups where Steam's own Game Recording is slow or broken.

> **Status: working.** Verified on the desktop and in Gaming Mode on a GTX 1070 Ti (1440p60 H.264
> clips from gamescope while the game stayed at 120 fps; GPU about 38 %, NVENC about 8 %).

## Features
- Buttons: **Start buffer**, **Stop buffer (discard)**, **Save clip**, **Save clip & stop buffer**
- Auto record while a game is running (starts when it launches, stops when it exits)
- Clip length 1 / 3 / 5 / 10 / 15 / 30 / 60 min
- 1440p or 1080p, 30 or 60 fps, bitrate Low / Medium / High / Ultra (8 / 12 / 16 / 22 Mbps at 1440p)
- Sounds for start, stop, save and error
- Steam-style names: `Hollow Knight- Silksong - 2026-11-27 20-38-31.mp4` (24h time)
- Optional `Save stats with clips`: a `.stats.csv` next to each clip (GPU %, encoder %, encoder fps and
  latency, recorder fps). Read in-process through NVML, about 0.2 % of one CPU core, nothing is
  written until you save, so there is no growing log. `gsr.log` is capped at 3 MB.

## Requirements
- Decky Loader (the AUR `decky-loader` package builds from source; the official prebuilt binary
  needs AVX2 and crashes with SIGILL on older CPUs)
- `gpu-screen-recorder` (the Arch package, or `scripts/build-gsr.sh` for a build with its bundled
  FFmpeg, needed when the driver's NVENC API is older than the system FFmpeg expects)
- `pnpm`, PipeWire (`pw-play`), an NVIDIA GPU with NVENC

## Install
### Arch Linux (Arch, Omarchy, CachyOS, ...)
```sh
curl -fsSL https://raw.githubusercontent.com/TomZandt/decky-replay-clips/main/install-arch.sh | sh
```
Installs `gpu-screen-recorder` from the Arch repos, downloads the latest release and installs it into
Decky Loader. On an older NVIDIA driver (for example legacy 580xx, GTX 10 series) where recording
fails with an NVENC version error, use `sh install-arch.sh --bundled` instead; it builds a recorder
with its own FFmpeg.

### From source
```sh
sh scripts/build-gsr.sh                       # recorder -> ~/.local/gsr
sudo setcap cap_sys_admin+ep ~/.local/gsr/bin/gsr-kms-server
pnpm install && pnpm build
sudo sh install.sh                            # copies the plugin, restarts Decky
```
Restart Gaming Mode, open Quick Access, pick the camera icon.

## Resolution, frame rate and other hardware
- The recording size is worked out from your screen, not fixed. The **Resolution** options are
  Native, 1440p, 1080p and 720p. They are a maximum: the plugin never upscales, so on a 720p screen
  every option records at 720p. The aspect ratio is kept (16:10 and ultrawide screens work).
- Bitrate follows the pixel count. The presets are for 1440p; 1080p uses 56 %, 720p about 25 %, with a
  2 Mbps floor.
- **Frame rate** can be 30, 60 or 120. It cannot exceed what the game and display produce, so choose
  a value at or below your display's refresh rate.
- Only the first screen the recorder lists is captured. In Gaming Mode there is one (gamescope).
- Needs `pw-play` (PipeWire) for the sounds. Stats use NVIDIA's NVML; on AMD or Intel the stats are
  skipped and the recorder uses its own hardware encoder, but this is untested.
- Game titles are read from native Steam, `~/.steam/steam` and Flatpak Steam library folders.

## Notes
- It records the **whole screen** (Steam UI, menus, Decky toasts), not just the game.
- The buffer lives in RAM (about 1.8 GB for 15 min at High). **Stop buffer discards it**; use
  *Save clip & stop buffer* to keep it.
- System audio is recorded, so the chimes end up in later clips.
- Game title comes from the running process's `SteamGameId` and Steam's `appmanifest` files; non-Steam
  shortcuts are named `Replay - ...`.

## Files
`main.py` backend (runs the recorder, auto start, stats) · `src/index.tsx` panel ·
`gsr-on-save.py` rename/chime hook · `make_sounds.py` generates `sounds/*.wav`

## Acknowledgements

This plugin stands on other people's work:

- **[gpu-screen-recorder](https://git.dec05eba.com/gpu-screen-recorder/about/)** by dec05eba
  (GPL-3.0-only): the recorder that does all the capture and encoding. It is not bundled; the build
  script downloads it. The replay-buffer design and the `-ffmpeg_static` option that makes older
  NVIDIA cards work are theirs.
- **[Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader)** and the
  **[decky-plugin-template](https://github.com/SteamDeckHomebrew/decky-plugin-template)** by the
  Steam Deck Homebrew team (BSD-3-Clause for the template): the plugin framework, the build setup
  and the project scaffolding this started from. `@decky/api` and `@decky/ui` provide the panel.
- **[restitux](https://aur.archlinux.org/packages/decky-loader)**, maintainer of the AUR
  `decky-loader` package, which builds from source and runs on CPUs without AVX2.
- **FFmpeg** and **[nv-codec-headers](https://github.com/FFmpeg/nv-codec-headers)**: bundled by
  gpu-screen-recorder's static build to match the driver's NVENC version.
- **[gamescope](https://github.com/ValveSoftware/gamescope)** by Valve, and **Steam Game Recording**,
  whose clip naming and settings (length, bitrate presets) this follows. The investigation started
  from gamescope issue [#2489](https://github.com/ValveSoftware/gamescope/issues/2489).
- **[Deckshift](https://github.com/28allday/deckshift)** by 28allday and
  **[Omarchy](https://omarchy.org/)**: the Gaming Mode setup this was developed on.
- Prior art that shaped the idea: [Decky Recorder](https://github.com/marissa999/decky-recorder)
  (marissa999, and the [safijari fork](https://github.com/safijari/decky-recorder-fork)),
  [DeckCast](https://github.com/dPacc/DeckCast) and
  [OpenDeckStream](https://github.com/Epictek/OpenDeckStream).
- [react-icons](https://react-icons.github.io/react-icons/) for the panel icon.
- Developed with the help of [Claude Code](https://claude.com/claude-code) (Anthropic).

## License

BSD 3-Clause, see [LICENSE](LICENSE). Third-party software keeps its own licenses.

## Documentation

- [Decision records](docs/adr/README.md): why it is built this way
- [Troubleshooting](docs/troubleshooting.md)

## Contributing and versions

Commits follow [Conventional Commits](https://www.conventionalcommits.org/) and releases follow
[Semantic Versioning](https://semver.org/); see [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).
