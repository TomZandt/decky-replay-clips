# Development log

How the project got from a broken Steam recording to v1.2.0, in the order it happened (2026-11-27).
Decisions are in [docs/adr](adr/README.md), measurements in [findings.md](findings.md), remaining work in
[tickets.md](tickets.md).

## 1. The problem
Steam's built-in Game Recording produced solid green clips in Gaming Mode. Setup: Arch-based Omarchy with a
gamescope Gaming Mode (Deckshift), GTX 1070 Ti, legacy `nvidia-580xx` driver.
- The Steam log showed the "Desktop PipeWire NV12 + NVENC H264" route, and the extracted frames were all zero.
  The encoder was fine; gamescope was sending empty frames.
- This matched gamescope issue #2489. The fix (commit e6674a9) shipped in gamescope 3.17.0. An earlier idea
  that the desktop portal was to blame was wrong for Gaming Mode.
- Upgrading gamescope from 3.16.31 to 3.17.0 fixed the green clips.

## 2. The next problem
With Steam recording on, the game fell from a locked 120 fps to about 40. Lowering Steam's settings was not
the answer, so the plan changed to recording outside Steam (ADR 0001).

## 3. Building the replacement
- Decky Loader's official binary crashed with SIGILL on a CPU without AVX2, so Decky was built from the AUR
  (ADR 0003).
- The system `gpu-screen-recorder` failed on the legacy driver ("driver supports nvenc api 13.0, FFmpeg needs
  13.1"), so the recorder was built with its own FFmpeg (ADR 0002).
- The plugin: a replay buffer started and saved from the Quick Access menu, clips named like Steam's, optional
  per-clip stats read through NVML (ADR 0005), sounds for start, stop, save and error.
- Capture inside gamescope needed the recorder pointed at gamescope's Wayland socket (ADR 0009).
  Result: 1440p60 clips, not green, game still at 120 fps, GPU about 38 % and NVENC about 8 %.

## 4. Releases
| Version | What changed |
|---|---|
| 0.1.0 | First public release (experimental), desktop-verified |
| 1.0.0 | Verified in Gaming Mode; auto record follows the running game (ADR 0007) |
| 1.1.0 | Save stats with clips off by default |
| 1.2.0 | Clips list and delete, delete-oldest-over-N-GB, RAM or disk replay, confirmations, a reorganised panel, screen-relative sizing, 90 and 144 fps, Arch installer and package, release automation (ADRs 0008 to 0012) |

## 5. Lessons
- Check the real process and file names before assuming: the gamescope process is sometimes `gamescope-wl`.
- A service started by Decky has no session environment, so everything the recorder needs is set explicitly.
- Test release automation with the same path style the workflow uses: a relative output folder failed in the
  workflow although CI passed with an absolute one.
- The first tag push did not trigger the release workflow; re-pushing the tag did (ticket 13).
- Mark what is verified and what is inferred or untested, and keep that list current (findings.md).

## 6. Process notes
- Commits follow Conventional Commits and versions follow Semantic Versioning (ADR 0006, CONTRIBUTING).
- Anything destructive in the panel asks first (ADR 0011).
- Publishing, tagging and releasing were each confirmed before they were done.
