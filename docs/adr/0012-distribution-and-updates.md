# 0012. Distribution and updates

Status: Accepted (2026-11-27)

## Context
Decky plugins live in the user's home folder, which a system package cannot write to. The plugin needs an
external recorder that is not bundled. Decky's store pins a commit and does not follow the repo.

## Decision
- Every release attaches `Replay-Clips.zip` (a version-free name, so a link to the latest release never
  changes). `scripts/package.sh` builds it and CI runs it on each tag.
- `install-arch.sh` is attached to the release with its version stamped in, so it installs the release it
  came from. It installs the recorder with pacman, or with `--bundled` builds one for old NVIDIA drivers.
- An Arch package (`packaging/arch/`) depends on `decky-loader` and `gpu-screen-recorder` and provides
  `decky-replay-clips-setup`, which copies the plugin into the user's Decky folder.
- The plugin uses a recorder built in `~/.local/gsr` if present, otherwise the system one.
- Decky store: submit by pull request to `SteamDeckHomebrew/decky-plugin-database` (plugin as a submodule).
  Each update needs another pull request that moves the pinned commit and bumps `version` in `package.json`.

## Consequences
- Open: the store's checklist for new plugins and its rules on external software were not read; whether the
  store builds `dist/` itself (we do not commit it) is unconfirmed. See `docs/findings.md`.
- The AUR package and `install-arch.sh` have not been run end to end on a clean machine.
- Steam Deck and AMD are untested; SteamOS is immutable, so a pacman install does not survive its updates.
