# 0009. Capture inside gamescope

Status: Accepted (2026-11-27)

## Context
Decky runs as a system service with no session environment. The recorder failed with
`gsr_window_wayland_init failed: failed to connect to the Wayland server`. The process may also be called
`gamescope` or `gamescope-wl`.

## Decision
Build the recorder's environment explicitly: `XDG_RUNTIME_DIR=/run/user/<uid>`, `PULSE_SERVER`, and
`WAYLAND_DISPLAY=gamescope-N` (the first `gamescope-<n>` socket) while gamescope runs. Capture the monitor by
name (`-w HDMI-A-1`), not the generic `screen`. Detect gamescope with `pgrep -x "gamescope|gamescope-wl"`.

## Consequences
- Verified in Gaming Mode on a GTX 1070 Ti: 1440p60 H.264, not green, the game stayed at 120 fps.
- Measured while recording: GPU about 38 %, NVENC about 8 %, encode latency about 3 ms, recorder at 60 fps.
- The first listed monitor is captured. With several screens this may not be the one wanted.
- Depends on gamescope 3.17.0 or newer for correct frames on NVIDIA (see the troubleshooting guide).
