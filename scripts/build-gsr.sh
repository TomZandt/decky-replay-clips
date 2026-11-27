#!/bin/sh
# Build gpu-screen-recorder with a bundled FFmpeg + NVENC headers into ~/.local/gsr.
# Needed on older NVIDIA drivers (e.g. legacy 580xx / GTX 10xx) where the system FFmpeg
# demands a newer NVENC API than the driver offers ("driver supports 13.0 but FFmpeg needs 13.1").
# Build deps (Arch): meson ninja nasm cmake vulkan-headers pkgconf gcc make perl
set -e
PREFIX="$HOME/.local/gsr"
WORK=$(mktemp -d)
git clone --depth 1 https://repo.dec05eba.com/gpu-screen-recorder "$WORK/gsr"
cd "$WORK/gsr"
meson setup build --prefix="$PREFIX" --buildtype=release -Dffmpeg_static=true \
  -Dsystemd=false -Dcapabilities=false -Dnvidia_suspend_fix=false -Dportal=true
ninja -C build
ninja -C build install
echo
echo "Installed to $PREFIX/bin. Give the KMS helper capture permission (needs root, once):"
echo "  sudo setcap cap_sys_admin+ep $PREFIX/bin/gsr-kms-server"
