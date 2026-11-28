# Replay Clips (Decky plugin)

![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-blue)
![Release](https://img.shields.io/github/v/release/TomZandt/decky-replay-clips)
![Platform: Linux](https://img.shields.io/badge/platform-Linux-informational)

An always-on replay recorder for Gaming Mode. Press a button to save the last few minutes of gameplay as
a video file. It uses [gpu-screen-recorder](https://git.dec05eba.com/gpu-screen-recorder/about/) and is
controlled from the Quick Access menu. It was built for NVIDIA setups where Steam's own Game Recording is
slow or broken.

Think of it as a dashcam for your games: it keeps recording over the last N minutes, and you only keep
the stretch you save.

Replay Clips is free to use, and it is built and maintained by one person. If it saves you a great clip, or you would like to see it keep improving, a small donation genuinely helps me keep working on it. Never expected, always appreciated.

<a href="https://www.buymeacoffee.com/tomzandtvalentine"><img src="https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20coffee&emoji=%E2%98%95&slug=tomzandtvalentine&button_colour=FFDD00&font_colour=000000&font_family=Cookie&outline_colour=000000&coffee_colour=ffffff" alt="Buy me a coffee" height="48"></a>

## What has been tested
Verified on **Arch-based Omarchy with a GTX 1070 Ti** (legacy 580xx driver), in Gaming Mode on gamescope
3.17.0: 1440p60 H.264 clips while the game stayed at 120 fps (GPU about 38 %, NVENC about 8 %).

Also confirmed in Gaming Mode on a controller (1.2.0): starting with a game, the reorganised panel, the
confirmations, the clips list and clip delete.

**Not tested:** Steam Deck / SteamOS, AMD and Intel GPUs, HDR, several screens, Flatpak Steam, and the
installers on a clean machine. They may work; nobody has checked. Details are in
[docs/findings.md](docs/findings.md).

## Privacy
It records the **whole screen**, not only the game: the Steam menus, notifications, chat overlays and Decky
panels all appear in clips. It also records **all system audio**, including the plugin's own sounds. Clips
stay on your machine in `~/Videos/Replays`. Nothing is uploaded.

## Install

> **Availability:** Replay Clips is **not yet on the AUR and not yet in the Decky plugin store**. For now, install it
> with the script or the zip from GitHub Releases below.

### Arch, Omarchy, CachyOS and other Arch-based systems
You need Gaming Mode (gamescope) and [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader)
(AUR: `decky-loader`; the official prebuilt binary crashes on CPUs without AVX2).

```sh
curl -fsSL https://github.com/TomZandt/decky-replay-clips/releases/latest/download/install-arch.sh | sh
```
This installs `gpu-screen-recorder` with pacman, then installs the plugin into Decky Loader. The script
is attached to each release and installs that same release. Read it first if you like.

**Older NVIDIA cards** (for example the legacy 580xx driver, GTX 10 series): if recording fails with an
NVENC version error, run the script with `--bundled`. It builds a recorder with its own FFmpeg.

### Arch package (AUR) - not published yet
The package files are ready but it is **not on the AUR yet**, so these commands will not work today. Once published: `omarchy pkg aur add decky-replay-clips` on Omarchy, or `yay -S decky-replay-clips`, then
run `decky-replay-clips-setup` once as your own user. Run it again after each update. The package files
are in [packaging/arch](packaging/arch).

### Any system with Decky Loader
In Decky: Settings, Developer, turn on developer mode, then "Install plugin from URL":
`https://github.com/TomZandt/decky-replay-clips/releases/latest/download/Replay-Clips.zip`.
You also need `gpu-screen-recorder` installed, and PipeWire (`pw-play`) for the sounds. This route follows
Decky's own developer feature and has not been tried with this plugin.

### Decky plugin store - not listed yet
It is **not in the store yet**, so it will not appear when you browse the store in Decky.

After installing, restart Gaming Mode, open Quick Access and pick the camera icon.

### From source
```sh
sh scripts/build-gsr.sh                       # only for old NVIDIA drivers; builds the recorder
sudo setcap cap_sys_admin+ep ~/.local/gsr/bin/gsr-kms-server
pnpm install && pnpm build
sudo sh install.sh                            # copies the plugin, restarts Decky
```

## Using it
The panel, top to bottom:
1. **Status and actions.** Shows whether it is recording and how much replay is ready. *Save last N min*
   keeps recording; *Save and stop recording* saves then stops; *Stop recording (discard)* throws the replay
   away.
2. **Clips.** The newest clips with size and date. Tap one to delete it (it asks first).
3. **Options**, applied immediately: record automatically with games, delete oldest clips over a size,
   save a performance log with each clip.
4. **Recording quality**, which restarts recording (it asks first and can save a clip before it does):
   replay length, resolution, frame rate, video quality.
5. **Advanced:** keep the replay in RAM or on disk.

**Quitting a game stops recording and throws away anything you have not saved**, so save before you leave.
Saving is done from the Quick Access panel; there is no controller button shortcut yet.

Clips are named like the Steam ones: `Hollow Knight- Silksong - 2026-11-27 20-38-31.mp4`. Games that are
not Steam games are named `Replay - ...`.

## Defaults
| Setting | Default |
|---|---|
| Record automatically with games | On (starts when a game launches, stops when it exits) |
| Replay length | 15 min |
| Resolution | 1440p, never larger than your screen |
| Frame rate | 60 fps |
| Video quality | High (16 Mbps at 1440p) |
| Delete oldest clips over | Off |
| Save performance log with clips | Off |
| Keep replay in | RAM (about 1.8 GB for 15 min at High) |

## Resolution, frame rate and other hardware
- The size comes from your screen. Resolution options are Same as screen, 1440p, 1080p and 720p, and they
  are maximums: the plugin never upscales, so on a 720p screen every option records at 720p. The aspect
  ratio is kept.
- Bitrate follows the pixel count and, more gently, the frame rate. The presets are for 1440p at 60 fps;
  1080p uses 56 %, 720p about 25 %, 120 fps about 1.4 times, with a 2 Mbps floor.
- Frame rate can be 30, 60, 90, 120 or 144. It cannot exceed what the game and screen produce, so pick a
  value at or below your refresh rate.
- The size is capped at 4096 pixels on the longest side (the H.264 limit), keeping the aspect ratio, so
  a 5120x1440 screen records at 4096x1152.
- Only the first screen the recorder lists is captured. In Gaming Mode there is one (gamescope).
- Known gaps: the 40, 45 and 50 Hz handheld modes and 165 or 240 Hz screens are not offered, HDR is not
  handled, and the 4096 limit is from memory and untested.
- Stats use NVIDIA's NVML. On AMD or Intel they are skipped and the recorder uses its own hardware encoder
  (untested).

## Troubleshooting and design notes
- [docs/troubleshooting.md](docs/troubleshooting.md): symptoms and fixes.
- [docs/findings.md](docs/findings.md): what was measured, what is untested, store research.
- [docs/adr](docs/adr/README.md): why it is built this way.
- [CONTRIBUTING.md](CONTRIBUTING.md): commit style, versions and releases.

## Files
`main.py` backend (runs the recorder, auto start, stats, clips) · `src/index.tsx` panel ·
`gsr-on-save.py` rename and chime hook · `make_sounds.py` generates `sounds/*.wav` ·
`install-arch.sh` Arch installer · `packaging/arch` Arch package · `scripts/` build helpers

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

## Support

If Replay Clips earns its place in your Gaming Mode setup, please consider [supporting its development on Buy Me a Coffee](https://www.buymeacoffee.com/tomzandtvalentine): it is what lets one person keep building it.

## Contributing and versions

Commits follow [Conventional Commits](https://www.conventionalcommits.org/) and releases follow
[Semantic Versioning](https://semver.org/); see [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).
