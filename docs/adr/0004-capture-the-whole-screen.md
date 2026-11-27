# 0004. Capture the whole screen, not only the game

Status: Accepted (2026-11-27)

## Context
Steam's recorder captures the game; GSR captures a monitor through KMS (the scanned-out frame) or a window.

## Decision
Record the whole monitor. It is the simplest route that avoids the Steam PipeWire copy (ADR 0001).

## Consequences
- Clips include the Steam UI, menus, Decky panels, toasts and the overlay.
- Auto record runs the whole time Gaming Mode is up, not only during games.
- System audio is recorded, so the plugin's own chimes appear in later clips.
- A possible follow-up is a "record only while a game is running" option.
- The buffer lives in RAM (about 1.8 GB for 15 minutes at High); *Stop buffer* discards it, so there is
  a separate *Save clip & stop buffer* action.
