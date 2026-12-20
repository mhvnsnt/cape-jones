#!/bin/bash
# Headless Tahoma2D tcomposer render on this VM.
# Fixes: libOpenGL.so.0 -> libGL.so.1 symlink; no offscreen Qt plugin bundled
# and /tmp full breaks Xvfb lock -> Xvfb -nolock over TCP + xcb.
set -e
V=${1:-/var/tmp/tahoma-wire-20261220}
T=$HOME/workspace/tools-industry/tahoma2d-1.6.3/squashfs-root
mkdir -p $V/tmp $V/glfix $V/render/dance-v2 $V/logs
ln -sf /usr/lib/x86_64-linux-gnu/libGL.so.1 $V/glfix/libOpenGL.so.0
export TMPDIR=$V/tmp QT_QPA_PLATFORM=xcb QT_PLUGIN_PATH=$T/usr/plugins
export LD_LIBRARY_PATH=$V/glfix:$T/usr/lib DISPLAY=127.0.0.1:77
Xvfb :77 -nolock -listen tcp -nolisten unix -screen 0 1280x1024x24 >$V/logs/xvfb.log 2>&1 &
XPID=$!; trap "kill $XPID 2>/dev/null" EXIT; sleep 2
timeout 600 $T/usr/bin/tcomposer $V/scene/cape-jones-dance-v2-20261220.tnz \
  -o $V/render/dance-v2/cape-jones-dance-v2.png -range 0 35
