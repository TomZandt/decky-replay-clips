#!/bin/sh
# Install/update the Replay Clips Decky plugin into the invoking user's Decky Loader.
# Run as root:  pkexec sh install.sh    (or: sudo sh install.sh)
set -e
if [ -n "$PKEXEC_UID" ]; then U=$(id -nu "$PKEXEC_UID"); else U=${SUDO_USER:-$(logname)}; fi
SRC=$(cd "$(dirname "$0")" && pwd)
HOME_DIR=$(getent passwd "$U" | cut -d: -f6)
BASE="$HOME_DIR/.local/var/opt/decky-loader"   # AUR decky-loader; official installs use ~/homebrew
[ -d "$HOME_DIR/homebrew" ] && [ ! -d "$BASE" ] && BASE="$HOME_DIR/homebrew"
DEST="$BASE/plugins/Replay Clips"
[ -d "$SRC/dist" ] || { echo "dist/ missing: run 'pnpm install && pnpm build' first"; exit 1; }
mkdir -p "$DEST"
cp -r "$SRC"/plugin.json "$SRC"/package.json "$SRC"/main.py "$SRC"/gsr-on-save.py \
      "$SRC"/sounds "$SRC"/dist "$SRC"/LICENSE "$DEST"/
chown -R "$U:$U" "$BASE"
# AUR package uses decky-loader@USER, the official installer uses plugin_loader
if systemctl list-unit-files "decky-loader@.service" >/dev/null 2>&1 && \
   systemctl cat "decky-loader@$U" >/dev/null 2>&1; then
  systemctl restart "decky-loader@$U"
else
  systemctl restart plugin_loader
fi
echo "Installed to $DEST and restarted Decky Loader"
