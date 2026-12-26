#!/usr/bin/env bash
# First-time setup after cloning: makes the big character models, compiles the C++ code and imports every asset.
# Needs Linux, Unreal Engine 5.9 (set UE_ROOT if it is not in ~/Unreal/UE_5.9), Python 3.11+ and about 5 GB free.
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"; cd "$P"; export UE_ROOT="${UE_ROOT:-$HOME/Unreal/UE_5.9}"
[[ -x "$UE_ROOT/Engine/Binaries/Linux/UnrealEditor" ]] || { echo "Unreal Engine 5.9 not found in $UE_ROOT. Run: UE_ROOT=/path/to/UE_5.9 ./setup.sh"; exit 1; }
[[ -x .venv/bin/python ]] || python3 -m venv .venv; .venv/bin/python -c 'import numpy, scipy, PIL, skimage' 2>/dev/null || .venv/bin/python -m pip install -q -r requirements.txt
M=Source_Gen/meshes; echo "1/3 characters (rat and people)"; ( cd Source_Gen/scripts
  [[ -f ../meshes/RatPlayable.glb && -f ../meshes/RatSibling.glb ]] || "$P/.venv/bin/python" rat_playable.py > "$P/Source_Gen/rat.log" 2>&1 & a=$!
  [[ -f ../meshes/HumanWorker.glb && -f ../meshes/HumanEMTA.glb && -f ../meshes/HumanEMTB.glb ]] || "$P/.venv/bin/python" human.py > "$P/Source_Gen/human.log" 2>&1 & b=$!
  wait $a; wait $b )
echo "2/3 code"; ./build_code.sh | tail -3
echo "3/3 assets (several minutes)"; T=3600 STEPS=tmg Source_Gen/scripts/build_level.sh; grep -aq DONE_OK Source_Gen/ue_build_level.log || { echo "Import failed, see Source_Gen/ue_build_level.log"; exit 1; }
echo "Ready. Play with ./play_prologue.sh"
