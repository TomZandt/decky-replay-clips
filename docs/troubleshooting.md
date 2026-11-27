# Troubleshooting

Findings from setting this up on NVIDIA (GTX 10-series, legacy 580xx driver) with a gamescope Gaming Mode session.

| Symptom | Cause | Fix |
|---|---|---|
| Steam clips are solid green | gamescope sends all-zero NV12 frames on NVIDIA proprietary (gamescope [#2489](https://github.com/ValveSoftware/gamescope/issues/2489)) | gamescope 3.17.0 or newer |
| Game drops from 120 to about 40 fps while Steam records; `pipewire: out of buffers` in the gamescope log | Steam's PipeWire NV12 route; likely the conversion and copy cost (inferred) | Use this plugin instead (ADR 0001) |
| `driver only supports nvenc api version 13.0 but FFmpeg requires 13.1` | system FFmpeg built for a newer NVENC API than the legacy driver | `scripts/build-gsr.sh` (ADR 0002) |
| Decky service dies with `SIGILL` right after install | prebuilt `PluginLoader` needs a CPU feature (AVX2) the CPU lacks (inferred) | AUR `decky-loader` (ADR 0003) |
| Plugin loads as the wrong user / folder not writable | Decky derives the user from the plugins folder owner | `install.sh` fixes ownership |
| No `Replay Clips` icon in Quick Access | Decky not running, or Steam started before the debug flag existed | `systemctl status decky-loader@$USER`, then restart Gaming Mode fully |
| Recorder asks for a password each start | KMS helper lacks capture permission | `sudo setcap cap_sys_admin+ep ~/.local/gsr/bin/gsr-kms-server` |
| `nvidia-smi encodersessions` hangs | it never exits while an encoder session is active | read its first second only, or use NVML (ADR 0005) |
| `gsr_window_wayland_init failed: failed to connect to the Wayland server` | the Decky service has no session environment, so the recorder cannot find gamescope's socket | fixed in the plugin: it sets `WAYLAND_DISPLAY=gamescope-N` (ADR 0009) |
| Recording never auto-starts in Gaming Mode | the gamescope process is named `gamescope-wl` on some setups, or no Steam game is running | the plugin matches both names and starts with the game (ADR 0007, 0009) |
| A recording at a smaller size than requested | the recorder keeps the screen's aspect ratio and fits the request inside it | expected (ADR 0008) |
| Very wide or very high resolution screen | NVENC H.264 limit of about 4096 pixels (from memory, untested) | the plugin caps the size at 4096 on the longest side; report it if recording still fails |
| Colours look washed out on an HDR screen | HDR is not handled | turn HDR off while recording; not supported |
| The disk fills up | clips are never deleted by default | set "Delete oldest clips over" (ADR 0010) |

Logs: Decky's per-plugin log folder (`gsr.log`), `journalctl -u decky-loader@$USER`, and the recorder's own output.
