# Unreal Engine — honest blocker + highest-quality route (2026-12-20)

## Checked live on this VM
RAM 7.8GB, 4 CPU, no GPU (Mesa software GL), 37GB free, /tmp 100% full.
Blender 5.2.3 LTS verified at `~/workspace/tools-industry/blender-5.2.3-linux-x64`.

## Unreal requirements (Epic UE5.9 Linux, checked 2026-12-20)
Ubuntu 22.04 rec.; quad-core 2.5GHz+; **32GB RAM**; **RTX 2080-class
Vulkan GPU 8GB+ VRAM**, NVIDIA driver 570+; Linux zip ~20-41GB,
unpacked 52-83GB+, ~100-130GB free in practice. Vulkan only RHI on
Linux; llvmpipe = CPU software, not acceptable. Licence: free under
Epic EULA (5% royalty after $1M lifetime gross/product); signed
download needs Epic account. Sources: unrealengine.com/download and
UE5.9 spec summaries read 2026-12-07/18.

## Verdict: BLOCKED here (RAM 7/32GB, GPU 0/1, disk 37/~130GB)
Installing here would fail or force lowered scalability — both banned.
No Unreal render claimed.

## Route wired instead (no quality lowered)
1. `setup-unreal-capable-machine.sh` — pinned UE 5.9, hard preflight
   gates refuse below-spec machines (verified: exit 2, RAM blocker),
   full-quality Cinematic/Lumen/Nanite/VSM + MRQ settings inside.
2. Now: Blender 5.2.3 Eevee/Cycles full preset (verified applying,
   both engines) + Kaggle T4 notebook for Cycles finals. Same gates.
3. Capable/rented GPU only with Mars's explicit spend approval.
