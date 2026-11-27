# Findings

What was measured, tested or looked up, with its status. Dates are 2026-11-27 unless noted.
"Verified" means observed on the author's machine; "not tested" means nobody has run it.

## Test machine
Omarchy (Hyprland) with Deckshift Gaming Mode, GTX 1070 Ti (Pascal), legacy `nvidia-580xx` 580.178.04,
Intel i7-3770K (no AVX2), gamescope 3.17.0, display 2560x1440 at 120 Hz over HDMI.

## Verified
| Finding | Evidence |
|---|---|
| gamescope 3.16.31 produced solid green Steam clips; 3.17.0 fixed it | gamescope issue #2489 and commit e6674a9; the author confirmed clips were normal after the upgrade |
| Steam's own recording dropped the game from 120 to about 40 fps | observed while Steam recorded 2560x1440 at 22000 kbps through PipeWire NV12 |
| This plugin records 1440p60 H.264 in Gaming Mode without dropping the game below 120 fps | Silksong clip, 50 s, frame not green, fps overlay read 120 |
| Cost while recording at 1440p60 High | GPU about 38 % (max 43), NVENC about 8 % (max 9), encode latency about 3.2 ms, recorder fps min 60 |
| Recorder keeps the screen's aspect ratio | `-s 1706x720` gave a 1280x720 clip at 120.0 fps |
| Disk replay storage works | 5 s run with `-replay-storage disk` and a USR1 save gave a 4.5 s clip |
| v1.2.0 in Gaming Mode on a controller: autostart with a game, new panel layout, confirmation prompts (including delete), clip list and delete, saving clips, RAM replay | author confirmed everything worked; a 15 min RAM buffer ran about 83 min with no errors in `gsr.log` |
| The official Decky binary crashes with SIGILL on a CPU without AVX2 | AUR `decky-loader` (built from source) works |
| The system `gpu-screen-recorder` 6.1.4 fails on the legacy driver | "driver supports nvenc api 13.0, FFmpeg needs 13.1"; a build with `-Dffmpeg_static=true` works |

## Not tested
- Steam Deck / SteamOS, any AMD or Intel GPU, any non-NVIDIA stats path.
- `install-arch.sh`, the Arch package, and `decky-replay-clips-setup` on a clean machine.
- Screens other than 2560x1440, refresh rates other than 120 Hz, HDR, rotated or multiple screens.
- The 4096 pixel cap, 90 and 144 fps recording, and the square-root bitrate scaling (the sizing arithmetic was
  checked, not the output).
- Non-Steam shortcuts and Flatpak Steam (the library lookup was extended but not run).
- Where the recorder keeps its disk buffer, and its effect on SSD wear.

## Decky plugin store (read 2026-11-27; incomplete)
Read: the `decky-plugin-database` README, its pull request template, pull request #189 (a 2023 example) and
the plugin template.
- Submit by pull request adding the plugin as a submodule. Update by another pull request that moves the
  submodule; the README also says to bump `version` in `package.json`. The store does not follow the repo.
- The pull request template is a router to per-type sub-templates (`plugin_addition.md` and others). It warns
  that not following a template may get the request denied for suspected AI usage.
- The 2023 example asked about licences, testing on Stable and Beta SteamOS channels, uniqueness, and
  whether a backend uses third-party software without static linking. The reviewer asked for a licence file.
- The template asks for `pnpm` v9 and lists `dist/index.js`, `package.json`, `plugin.json` and `LICENSE` as
  the distributed files.
- **Not read:** the `plugin_addition.md` checklist, the store's CI workflow, the wiki submission page, any
  rule on external software, and whether CI builds `dist/` itself.
- `plugin.json` still has an empty `image`; the store listing needs one.

## Open questions
- Whether the store accepts a plugin that needs an external recorder, and what it wants documented.
- How to read the real refresh rate inside gamescope for a "match the screen" frame rate option.
- Whether in-app clip playback works (CEF reading local H.264 files). Only listing and deleting exist.
