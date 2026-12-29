#!/usr/bin/env bash
set -euo pipefail
ROOT="/home/yangy/Documents/course-review"
export UV_CACHE_DIR="$ROOT/.uv-cache"
export UV_PYTHON_INSTALL_DIR="$ROOT/.uv-python"
# Local headers/libs provisioned without root for pycairo + manimpango builds.
export PKG_CONFIG_PATH="$ROOT/.sysroot/usr/lib/x86_64-linux-gnu/pkgconfig:$ROOT/.sysroot/usr/share/pkgconfig"
export CFLAGS="-I$ROOT/.sysroot/usr/include -I$ROOT/.sysroot/usr/include/x86_64-linux-gnu"
export LDFLAGS="-L$ROOT/.sysroot/usr/lib/x86_64-linux-gnu"
exec /home/yangy/.local/bin/uv "$@"
