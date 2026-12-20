#!/bin/bash
# OpenToonz 1.4.0-morevna tcomposer headless render (same .tnz as Tahoma2D).
# AppImage is type-1 (ISO9660), no /dev/fuse on this VM: extracted with
# libarchive (pip libarchive-c), 0-byte symlink placeholders relinked,
# libGLEW.so.2.0->Tahoma libGLEW.so.2.2, libGLU from Tahoma bundle,
# libopenblas.so.0->system libblas.so.3, libXtst.so.6 from Ubuntu .deb.
# Scene must live in a project: stuff/projects/sandbox/scenes/ with
# sandbox_otprj.xml + scenes/scenes.xml containing quoted "..".
set -e
V=${1:-/var/tmp/tahoma-wire-20261220}; O=$V/opentoonz/extracted; S=$V/othome/.config/OpenToonz/stuff
export TMPDIR=$V/tmp HOME=$V/othome QT_QPA_PLATFORM=xcb QT_PLUGIN_PATH=$O/usr/plugins
export DISPLAY=127.0.0.1:77 QT_XKB_CONFIG_ROOT=/usr/share/X11/xkb
export LD_LIBRARY_PATH=$V/glfix:$O/usr/lib:$O/usr/lib/opentoonz:$O/usr/lib/pulseaudio
Xvfb :77 -nolock -listen tcp -nolisten unix -screen 0 1280x1024x24 >$V/logs/xvfb.log 2>&1 &
XPID=$!; trap "kill $XPID 2>/dev/null" EXIT; sleep 2
timeout 300 $O/usr/bin/tcomposer $S/projects/sandbox/scenes/cape-jones-dance-v2-20261220.tnz \
  -o $V/render/opentoonz/ot-dance.png -range 0 12 -TOONZROOT $S -TOONZPROJECTS $S/projects
