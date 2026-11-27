# 0010. Clip storage limit and disk buffer

Status: Accepted (2026-11-27)

## Context
Clips are never removed, so a long session fills the drive. The RAM buffer (about 1.8 GB for 15 minutes at
High) competes with the game on devices with shared memory, such as a Steam Deck.

## Decision
- **Delete oldest clips over N GB** (Off, 5, 10, 20, 50, 100). Off by default, because deleting user files
  must be opt-in. It runs after each save, removes whole clips (the `.mp4` and its `.stats.csv` together),
  never removes the clip just saved, and only touches `*.mp4` and `*.stats.csv` directly in the clips
  folder. Turning it on shows how much would be deleted.
- **Keep replay in RAM or Disk** (`-replay-storage`). Verified: a 5 s disk-mode test produced a 4.5 s clip.
  The panel warns that disk mode writes constantly and may wear an SSD. Where the recorder keeps the disk
  buffer is its own choice and has not been checked.

## Consequences
- Delete and prune were tested with throwaway files, not against real clips.
- A user who turns the limit on can lose clips they wanted. The confirmation says so.
- Save stats with clips is now off by default (it writes an extra file per clip); existing configs keep
  their value.
