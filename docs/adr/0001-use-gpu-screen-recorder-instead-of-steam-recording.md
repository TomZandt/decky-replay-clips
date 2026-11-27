# 0001. Use gpu-screen-recorder instead of Steam's Game Recording

Status: Accepted (2026-11-27)

## Context
Steam's built-in Game Recording (a background loop recorder) was the first choice. On an NVIDIA GTX 10-series
card (Pascal, legacy 580xx driver) running a gamescope Gaming Mode session it had two problems.

1. **Solid green video.** Steam's log showed `Desktop PipeWire NV12 + NVENC H264` with `dmabuf: 0`; the
   encoder was fine but the frames gamescope handed over were all zero. This matches gamescope issue
   [#2489](https://github.com/ValveSoftware/gamescope/issues/2489) (NV12 frames zero on NVIDIA proprietary,
   a uniform-buffer alignment bug fixed in gamescope 3.17.0). Upgrading to 3.17.0 fixed the green frames.
   (The reports we found were RTX 50-series; that it also affected Pascal was our inference, and the fix
   working confirms it.)
2. **Game fps dropped from a locked 120 to about 40 while recording.** The gamescope log showed about
   2,000 `pipewire: out of buffers` warnings in one session and Steam receives raw NV12 frames through
   system memory (`dmabuf: 0`), which suggests the colour conversion and copy, not the NVENC encoder, are
   the cost. That is a plausible reading, not a measurement. Lowering the recording to 1440p60 did not
   help, because gamescope still produces every frame.

## Decision
Use [gpu-screen-recorder](https://git.dec05eba.com/gpu-screen-recorder/about/) (GSR) for an always-on
replay buffer. It captures the finished frame on the GPU and hands it straight to NVENC, and reports in
the wild show it costs far less fps than OBS-style capture. We control it from a Decky plugin.

## Consequences
- We lose Steam's clip editor and clip timeline; clips are plain MP4 files.
- Steam's own recorder must be switched off while ours runs.
- Whether GSR can capture the gamescope output on NVIDIA, and its fps cost under a real game, were not
  verified at the time of writing (desktop capture was). See the README status.
