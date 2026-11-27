# 0008. Size recordings from the screen

Status: Accepted (2026-11-27)

## Context
Resolution was fixed at 2560x1440 or 1920x1080 and frame rate at 30 or 60. On a 720p screen that upscales
(wasted bitrate), and 16:10, 4:3 and ultrawide screens do not match 16:9.

## Decision
- Read the screen size from `gpu-screen-recorder --list-capture-options` (`HDMI-A-1|2560x1440`).
- Resolution options (Same as screen, 1440p, 1080p, 720p) are maximum heights. The width follows the
  screen's aspect ratio (even number). A target at or above the screen height records at the screen size.
- Bitrate presets are for 1440p and scale with pixel count, with a 2 Mbps floor.
- Frame rate options are 30, 60 and 120.

## Verified
`-s 1706x720 -f 120` on a 2560x1440 screen produced a 1280x720 clip at 120.0 fps: the recorder keeps the
screen's aspect ratio and fits the request inside it.

## Consequences
- Open gaps: 90, 144 and 240 Hz and the 40/45/50 Hz handheld modes; bitrate does not scale with frame rate;
  H.264 is limited to about 4096 pixels wide on NVENC (from memory, not tested), so very wide screens may
  fail; HDR is not handled; only the first screen is captured; rotated panels are untested.
- A "match the display refresh rate" option needs a reliable way to read refresh inside gamescope. Unknown.
