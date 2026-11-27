# 0002. Build the recorder with a bundled FFmpeg

Status: Accepted (2026-11-27)

## Context
The distro's gpu-screen-recorder refused to start on the legacy NVIDIA driver:

> your nvidia driver only supports nvenc api version 13.0 but the FFmpeg version on your system requires nvenc api version 13.1

The system FFmpeg was built against newer NVENC headers than the driver offers. The error lists three
workarounds: an older FFmpeg, the Flatpak/AppImage, or building with `-Dffmpeg_static=true`. No Flatpak was
installed and the only older FFmpeg in the repos (4.4) is very likely too old (not tested).

## Decision
Build gpu-screen-recorder from source with `-Dffmpeg_static=true` ([scripts/build-gsr.sh](../../scripts/build-gsr.sh)).
The project describes this option as making GSR work on GTX 1080 and older. It pins nv-codec-headers 13.0 and
patches FFmpeg's runtime NVENC version check. Install into `~/.local/gsr`, leaving the system package alone.
The KMS helper needs `cap_sys_admin` (`setcap`) to avoid a password prompt on every start.

## Consequences
- A one-time source build (several minutes) with extra build dependencies (meson, ninja, nasm, cmake, vulkan-headers).
- We own updating it; the plugin points at `~/.local/gsr/bin`.
- Recorder verified at 2560x1440, 60 fps, H.264 on the desktop with this build.
