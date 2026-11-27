#!/bin/sh
# One-step install of Replay Clips on Arch Linux (and Arch-based distros such as Omarchy).
#   curl -fsSL https://github.com/TomZandt/decky-replay-clips/releases/latest/download/install-arch.sh | sh
#   sh install-arch.sh --bundled     # old NVIDIA driver (e.g. legacy 580xx): build a recorder with its own FFmpeg
# Installs the recorder (pacman), then installs this release of the plugin into Decky Loader.
# The release build stamps VERSION below, so the script always installs the release it came with.
set -e
REPO=TomZandt/decky-replay-clips
VERSION="@VERSION@"
case $VERSION in @*) REF=main; ZIP="https://github.com/$REPO/releases/latest/download/Replay-Clips.zip" ;;
  *) REF="v$VERSION"; ZIP="https://github.com/$REPO/releases/download/v$VERSION/Replay-Clips.zip" ;; esac
BUNDLED=0
[ "$1" = "--bundled" ] && BUNDLED=1

command -v pacman >/dev/null || { echo "This installer is for Arch-based systems (pacman not found)."; exit 1; }
[ "$(id -u)" -ne 0 ] || { echo "Run as your normal user, not root; it asks for sudo when needed."; exit 1; }

U=$(id -un)
HOME_DIR=$HOME
BASE="$HOME_DIR/.local/var/opt/decky-loader"            # AUR decky-loader
[ -d "$HOME_DIR/homebrew" ] && [ ! -d "$BASE" ] && BASE="$HOME_DIR/homebrew"   # official installer
[ -d "$BASE" ] || { echo "Decky Loader not found. Install it first (AUR: decky-loader)."; exit 1; }

echo "==> Recorder"
if [ "$BUNDLED" = 1 ]; then
  sudo pacman -S --needed --noconfirm meson ninja nasm cmake vulkan-headers pkgconf gcc make perl git
  TMP=$(mktemp -d); curl -fsSL "https://raw.githubusercontent.com/$REPO/$REF/scripts/build-gsr.sh" -o "$TMP/build-gsr.sh"
  sh "$TMP/build-gsr.sh"
  sudo setcap cap_sys_admin+ep "$HOME_DIR/.local/gsr/bin/gsr-kms-server"
else
  sudo pacman -S --needed --noconfirm gpu-screen-recorder
fi

echo "==> Plugin"
TMP=$(mktemp -d)
echo "Downloading $ZIP"
curl -fsSL "$ZIP" -o "$TMP/plugin.zip"
python3 -m zipfile -e "$TMP/plugin.zip" "$TMP/x"
sudo mkdir -p "$BASE/plugins"
sudo rm -rf "$BASE/plugins/Replay Clips"
sudo cp -r "$TMP/x/Replay Clips" "$BASE/plugins/"
sudo chown -R "$U:$U" "$BASE"
if systemctl cat "decky-loader@$U" >/dev/null 2>&1; then
  sudo systemctl restart "decky-loader@$U"
else
  sudo systemctl restart plugin_loader
fi
rm -rf "$TMP"
echo
echo "Done. Restart Gaming Mode, open Quick Access and pick the camera icon."
[ "$BUNDLED" = 1 ] || echo "If recording fails with an NVENC version error, rerun with: sh install-arch.sh --bundled"
