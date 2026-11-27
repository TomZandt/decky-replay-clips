# 0011. Panel layout, names and confirmations

Status: Accepted (2026-11-27)

## Context
The panel mixed actions, toggles and settings, one header described only some of the settings below it,
and jargon ("buffer", "bitrate", "clip length") hid what the controls did.

## Decision
Order by how often something is used mid-game:
1. Status and actions: Save last N min, Save and stop recording, Start or Stop recording.
2. Clips: the 5 newest, with size and date, tap to delete, Show all.
3. Options (apply immediately): record automatically with games, delete oldest clips over, performance log.
4. Recording quality (restarts recording): replay length, resolution, frame rate, video quality in Mbps.
5. Advanced: keep replay in RAM or Disk.

Anything that destroys data asks first: deleting a clip, stopping and discarding the replay, changing a
setting that restarts recording (with a "Save clip first" option), and turning on automatic deletion.

## Consequences
- "Save and stop" and "Save clip first" use the existing save-and-stop path, which waits for the file.
- The confirmations have not been used on a controller in Gaming Mode yet.
