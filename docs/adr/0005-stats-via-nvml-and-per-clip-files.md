# 0005. Read stats through NVML and write them per clip

Status: Accepted (2026-11-27)

## Context
Diagnosing whether the encoder or the shader cores limit fps needs GPU numbers, but logging must not cost
performance or grow without bound.
- `nvidia-smi encodersessions` never exits while a session is active, so a naive call hangs.
- Spawning `nvidia-smi` every few seconds starts processes and polls the driver from outside.
- A rolling log file needs rotation to stay bounded.

## Decision
- Read GPU load, encoder load, clocks, power, temperature and encoder session fps/latency with NVML
  (`libnvidia-ml`) via `ctypes`, in-process. Measured cost: about 0.74 ms per reading, about 0.2 % of one
  CPU core for the whole plugin while recording.
- Keep readings only in an in-memory ring covering the clip length. When a clip is saved, write
  `<clip>.stats.csv` next to it with a summary header. Nothing is written otherwise, so nothing grows.
- The recorder's own output is size-capped (3 files x 1 MB) and the per-second fps lines are only logged
  when fps is low.
- A panel checkbox turns the stats off entirely.

## Consequences
- The effect on a game's fps while the sampler runs could not be measured without a game; the checkbox
  allows an A/B test.

## Update (2026-11-27)
Save stats with clips is now off by default (ADR 0010). Existing configs keep their saved value.
