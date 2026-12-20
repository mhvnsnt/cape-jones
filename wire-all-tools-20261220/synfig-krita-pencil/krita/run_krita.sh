#!/bin/bash
export TMPDIR=/opt/tools-industry-wire/tmp HOME=/opt/tools-industry-wire/home
export XDG_RUNTIME_DIR=/opt/tools-industry-wire/tmp/runtime-root DISPLAY=127.0.0.1:99
export PYTHONHOME=/opt/tools-industry-wire/krita-extracted/squashfs-root/usr
export CAPE_WORK="$(cd "$(dirname "$0")/.." && pwd)"
exec /opt/tools-industry-wire/krita-extracted/squashfs-root/AppRun "$@"
