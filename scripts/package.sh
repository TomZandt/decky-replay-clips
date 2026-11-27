#!/bin/sh
# Build the release zip (version-free name, so a link to the latest release never changes).
#   scripts/package.sh [output-dir]      needs 'pnpm build' to have been run
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${1:-$ROOT/release}
[ -f "$ROOT/dist/index.js" ] || { echo "dist/ missing: run 'pnpm install && pnpm build' first"; exit 1; }
STAGE=$(mktemp -d)
mkdir -p "$STAGE/Replay Clips" "$OUT"
OUT=$(cd "$OUT" && pwd)   # absolute, because we change directory below
cd "$ROOT"
cp -r plugin.json package.json main.py gsr-on-save.py sounds dist LICENSE "$STAGE/Replay Clips/"
find "$STAGE" -name "*.map" -delete   # source maps are 1.4 MB and not needed
rm -f "$OUT/Replay-Clips.zip"
(cd "$STAGE" && python3 -m zipfile -c "$OUT/Replay-Clips.zip" "Replay Clips")
rm -rf "$STAGE"
echo "$OUT/Replay-Clips.zip"
