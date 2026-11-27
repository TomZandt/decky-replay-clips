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
`gsr` (recorder build), `docs`.

Enable the check once per clone:

```sh
git config core.hooksPath .githooks
```

## Versions: Semantic Versioning

Releases follow [Semantic Versioning 2.0.0](https://semver.org/): `MAJOR.MINOR.PATCH`.
While the version is `0.x` the plugin is experimental and a breaking change bumps the **minor** number.
`1.0.0` is released once capture is verified inside Gaming Mode.

## Releasing

1. Move the `Unreleased` entries in [CHANGELOG.md](CHANGELOG.md) under a new `## [X.Y.Z] - YYYY-MM-DD` heading.
2. Set `version` in `package.json` (Decky reads the plugin version from there).
3. Commit: `chore(release): vX.Y.Z`
4. Tag and push: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push --follow-tags`
