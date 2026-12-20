#!/bin/bash
# Tahoma2D launcher for this VM - fixes libOpenGL.so.0 missing (GLVND name)
set -e
mkdir -p /var/tmp/glfix
ln -sf /usr/lib/x86_64-linux-gnu/libGL.so.1 /var/tmp/glfix/libOpenGL.so.0
export LD_LIBRARY_PATH=/var/tmp/glfix${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
export QT_QPA_PLATFORM=${QT_QPA_PLATFORM:-offscreen}
exec "$HOME/workspace/tools-industry/tahoma2d-1.6.3/squashfs-root/AppRun" "$@"
