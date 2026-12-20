#!/bin/bash
# Synfig 1.5.5 AppImage staged on overlay (home quota full, see README).
# Extracted+unzisofs'd because no /dev/fuse in VM.
export TMPDIR=/opt/tools-industry-wire/tmp HOME=/opt/tools-industry-wire/home
export LD_LIBRARY_PATH=/opt/tools-industry-wire/synfig-extracted/usr/lib:/opt/tools-industry-wire/synfig-extracted/usr/lib/mlt
export SYNFIG_ROOT=/opt/tools-industry-wire/synfig-extracted/usr
export SYNFIG_MODULE_LIST=/opt/tools-industry-wire/synfig-extracted/usr/etc/synfig_modules.cfg
export MLT_REPOSITORY=/opt/tools-industry-wire/synfig-extracted/usr/lib/mlt/
export MLT_DATA=/opt/tools-industry-wire/synfig-extracted/usr/share/mlt/
exec /opt/tools-industry-wire/synfig-extracted/usr/bin/synfig "$@"
