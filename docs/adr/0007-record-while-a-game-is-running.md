# 0007. Record while a game is running

Status: Accepted (2026-11-27). Amends the auto record consequences of ADR 0004.

## Context
Auto record first started when gamescope appeared, so it recorded the Steam menus too and the start chime
played over Steam's intro video. A 15 s delay was tried and rejected as too long.

## Decision
Start recording when a Steam game process exists (a process with a non-zero `SteamGameId` or `SteamAppId`),
and stop and discard the replay when it exits. Check every 3 s. A manual stop keeps recording off until the
next game. The same environment check names clips (`gsr-on-save.py`).

## Consequences
- No menu footage and no start-up delay; recording begins within about 3 s of a launch.
- Non-Steam shortcuts that carry no Steam id do not trigger auto record. Not tested.
- Quitting a game discards anything unsaved. Clips are meant to be saved in-game.
- A quit and relaunch faster than the 3 s check may keep one continuous recording.
- Scanning `/proc/*/environ` every 3 s is cheap but is a polling design; a process-event hook would avoid it.
