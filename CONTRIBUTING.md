# Contributing

## Commits: Conventional Commits

Commit messages follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<optional scope>): <short summary>

<optional body: what and why>
```

| Type | Use for | Version bump |
|---|---|---|
| `feat` | a new feature | minor |
| `fix` | a bug fix | patch |
| `perf` | a performance improvement | patch |
| `docs`, `style`, `refactor`, `test`, `build`, `ci`, `chore` | no change to behaviour | none |
| any type with `!`, or a `BREAKING CHANGE:` footer | incompatible change | major |

Suggested scopes: `backend` (`main.py`), `ui` (`src/`), `hook` (`gsr-on-save.py`), `install`,
`arch` (`packaging/arch`), `gsr` (recorder build), `docs`.

Enable the check once per clone:

```sh
git config core.hooksPath .githooks
```

## Versions: Semantic Versioning

Releases follow [Semantic Versioning 2.0.0](https://semver.org/): `MAJOR.MINOR.PATCH`.
The plugin has been stable since `1.0.0` (capture verified inside Gaming Mode on NVIDIA).

- **Major**: an incompatible change, such as a renamed or removed setting, a different clip location
  or name format, or a change that needs users to redo setup.
- **Minor**: a new feature, or a change to default behaviour (for example a new default value).
  Users keep their saved settings, so a changed default only affects new installs.
- **Patch**: a bug fix or performance improvement with no change in behaviour.

## Building and testing

```sh
pnpm install
pnpm build                          # bundles src/ into dist/
pkexec sh install.sh                # copies the plugin into Decky and restarts it
```

Before a release, test in Gaming Mode, not only on the desktop: launch a game, check the start chime,
save a clip, check it is not green and the game keeps its frame rate, then quit and check recording stops.
`gsr.log` in the Decky log folder (`~/.local/var/opt/decky-loader/logs/Replay Clips`) shows recorder output.

## Releasing

CI builds and publishes the release when a version tag is pushed.

1. Move the `Unreleased` entries in [CHANGELOG.md](CHANGELOG.md) under a new `## [X.Y.Z] - YYYY-MM-DD` heading.
   The release notes are copied from that section, so it must exist.
2. Set `version` in `package.json` (Decky reads the plugin version from there) and `pkgver` in
   `packaging/arch/PKGBUILD`.
3. `pnpm build`, then test in Gaming Mode.
4. Commit: `chore(release): vX.Y.Z`
5. Tag and push: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push --follow-tags`
6. The `Release` workflow checks the tag matches `package.json`, builds, and attaches `Replay-Clips.zip` and
   `install-arch.sh` (with the version stamped in) to a new GitHub release.
7. After the release exists, run `updpkgsums` in `packaging/arch` and update the AUR package.
8. Decky store: open a pull request in `SteamDeckHomebrew/decky-plugin-database` that moves the submodule to
   the new commit.

To build the zip by hand: `scripts/package.sh` (needs `pnpm build` first).
