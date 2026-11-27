# 0004. Capture the whole screen, not only the game

Status: Accepted (2026-11-27). Auto record behaviour amended by ADR 0007.

## Context
Steam's recorder captures the game; GSR captures a monitor through KMS (the scanned-out frame) or a window.

## Decision
Record the whole monitor. It is the simplest route that avoids the Steam PipeWire copy (ADR 0001).

## Consequences
- Clips include the Steam UI, menus, Decky panels, toasts and the overlay.
- Auto record originally ran the whole time Gaming Mode was up; ADR 0007 now ties it to a running game.
- System audio is recorded, so the plugin's own chimes appear in later clips.
- The buffer lives in RAM (about 1.8 GB for 15 minutes at High); *Stop recording* discards it, so there is
  a separate *Save and stop recording* action. ADR 0010 adds a disk option.
