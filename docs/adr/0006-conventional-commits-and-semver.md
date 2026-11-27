# 0006. Conventional Commits and Semantic Versioning

Status: Accepted (2026-11-27)

## Decision
Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/) (enforced by a local
`commit-msg` hook) and releases follow [Semantic Versioning](https://semver.org/). The details are in
[CONTRIBUTING.md](../../CONTRIBUTING.md). The first commit predates this rule and does not follow it.

## Consequences
- Version bumps and changelog entries can be derived from commit types.
- `0.x` is experimental; `1.0.0` waits for verified capture in Gaming Mode.
