#!/usr/bin/env bash
# Unreal Engine 5 pinned restore/setup for a CAPABLE machine only.
# Mars 2026-12-20 quality rule: do NOT install a lowered-quality Unreal
# on an incapable box. This script REFUSES to proceed below spec.
# Spec (Epic UE5.9 Linux, checked 2026-12-20): Ubuntu 22.04 rec.,
# quad-core 2.5GHz+, 32GB RAM, RTX 2080-class Vulkan GPU 8GB+ VRAM,
# NVIDIA driver 570+, ~100GB free (Linux zip ~20-41GB, unpacked 52-83GB+).
# Licence: free to download/use under Epic EULA; 5% royalty after
# $1M lifetime gross per product (games). Epic account sign-in required
# for the signed Linux download link - never share/store credentials here.
set -euo pipefail
UE_VERSION="${UE_VERSION:-5.9}"          # pinned; bump deliberately only
UE_DIR="${UE_DIR:-$HOME/UnrealEngine-$UE_VERSION}"
MIN_RAM_GB=32; MIN_FREE_GB=130

echo "== Preflight (hard gates, no lowering) =="
RAM_GB=$(awk '/MemTotal/{printf "%d", $2/1024/1024}' /proc/meminfo)
FREE_GB=$(df -BG --output=avail "$HOME" | tail -1 | tr -dc '0-9')
echo "RAM ${RAM_GB}GB (need ${MIN_RAM_GB}) | free ${FREE_GB}GB (need ${MIN_FREE_GB})"
[ "$RAM_GB" -ge "$MIN_RAM_GB" ] || { echo "BLOCKER: RAM below 32GB - use Kaggle/Blender route, do not degrade."; exit 2; }
[ "$FREE_GB" -ge "$MIN_FREE_GB" ] || { echo "BLOCKER: disk below 130GB free."; exit 2; }
command -v vulkaninfo >/dev/null || { echo "Install: sudo apt install -y vulkan-tools libvulkan1 libglvnd0 libgl1 libegl1 libxext6 clang"; exit 2; }
vulkaninfo --summary 2>/dev/null | grep -iE "deviceName|driverInfo" || true
if vulkaninfo --summary 2>/dev/null | grep -qi llvmpipe; then
  echo "BLOCKER: Vulkan is llvmpipe (CPU software) - no real GPU. Stop."; exit 2; fi
nvidia-smi -L 2>/dev/null || echo "WARN: no NVIDIA GPU seen; AMD RADV 24.2.8+ required instead."

echo "== Download (signed link, expires - paste fresh) =="
echo "1. Sign in at https://www.unrealengine.com/download (Epic account)"
echo "2. Linux build $UE_VERSION -> copy signed zip link"
echo "3. UE_ZIP_URL='<paste>' bash $0   # downloads + unpacks to $UE_DIR"
if [ -n "${UE_ZIP_URL:-}" ]; then
  mkdir -p "$UE_DIR" && cd "$UE_DIR"
  curl -L --fail -o ue-linux.zip "$UE_ZIP_URL"
  unzip -q ue-linux.zip && rm ue-linux.zip
  echo "Editor: $UE_DIR/Engine/Binaries/Linux/UnrealEditor"
fi
cat <<'EOF'
== Full-quality project settings (never lower) ==
Scalability: Cinematic. Lumen GI + Lumen reflections ON (quality Epic),
Nanite ON, Virtual Shadow Maps ON, hardware ray tracing where GPU
supports it, TSR quality Epic / 100% screen percentage, volumetrics ON,
Niagara VFX full, post: bloom, AO (GTAO quality Epic), motion blur,
depth of field, film grain/vignette per shot spec. Movie Render Queue:
anti-aliasing spatial 8 / temporal 8+, 16-bit EXR/PNG output.
Headless render example:
  UnrealEditor <Project>.uproject -game -MoviePipelineConfig=<cfg> \
    -windowed -ResX=1920 -ResY=1080 -RenderOffscreen -unattended -nosplash
EOF
echo "DONE preflight. No render is claimed by this script."
