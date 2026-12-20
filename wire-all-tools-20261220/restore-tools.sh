#!/bin/bash
# Restore large tool binaries NOT in repo (GitHub size limit). Exact pinned versions.
set -e; mkdir -p ~/workspace/tools-industry; cd ~/workspace/tools-industry
dl(){ [ -f "$2" ] || curl -L -o "$2" "$1"; echo "$3  $2" | sha256sum -c -; }
dl https://github.com/synfig/synfig/releases/download/v1.5.5/SynfigStudio-1.5.5-2026.03.15-linux64-79bf7.appimage SynfigStudio-1.5.5.appimage b85aabc26f690a0c150d2143c656c17f358b73abbedf8d01007f15a7a95740e9
dl https://download.kde.org/stable/krita/5.3.5/krita-5.3.5-x86_64.AppImage krita-5.3.5-x86_64.AppImage 05bfa8e17d61c5f626842892f48c9074503708d1ddd1d87ad841dd2d2af19fa8
dl https://github.com/pencil2d/pencil/releases/download/v0.7.2/pencil2d-linux-amd64-v0.7.2.AppImage pencil2d-v0.7.2.AppImage 4034b036258b6a13d4540911ebce085f31ee18a9dacf438845ac71998d42ff91
# GDevelop 5.6.289 AppImage sha256 b63fdcc05666a70c8adf915596d09c4cfa9904496535ee86b5d65fb5a833e59a (190357670 B) - URL in unreal-gdevelop-kaggle/REPORT-20261220.md
# Tahoma2D 1.6.3, OpenToonz 1.4.0 Morevna (115474432 B md5 d18272a4), Blender 5.2.3/4.5.3, Friction 1.0.0 tarball sha256 2aacb1e60ff7821312de98dbf26c0886111aab1e0324f3b135d238864b30af94, Glaxnimate 0.6.0, Godot 4.8, Rigby2D 0.6.2: exact URLs/checksums in subfolder REPORT/README files in this repo folder.
# COA Tools 2: git clone https://github.com/Aodaruma/coa_tools2.git && git checkout a7f26343098b78c4554f5eacb08199a9c0c23cff  # DO NOT load until Mars explicit yes (security flag)
echo "restore done"
