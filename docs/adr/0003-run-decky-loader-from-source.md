# 0003. Run Decky Loader from source (AUR) on CPUs without AVX2

Status: Accepted (2026-11-27)

## Context
The official Decky Loader installer downloads a prebuilt `PluginLoader` binary. On an Intel Core i7-3770K
(Ivy Bridge: AVX but no AVX2) the service crashed immediately with `SIGILL` (illegal instruction) and
restart-looped. The cause is our inference from the signal and the CPU flags, not from disassembling the core.
Decky's AUR package builds from source and runs on the system Python, and it started and ran without the crash.

## Decision
Install the community AUR package `decky-loader` (service `decky-loader@<user>`, data in
`~/.local/var/opt/decky-loader`) instead of the official binary. [install.sh](../../install.sh) supports both layouts.

## Consequences
- The AUR package is unofficial and community-maintained; two of its dependencies were AUR-only too.
- Plugin directory ownership matters: Decky decides which user plugins run as from the folder owner,
  so the installer `chown`s it to the user.
