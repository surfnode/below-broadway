#!/usr/bin/env bash
# Play the game. ./play_prologue.sh [map name, e.g. L_Starter]   |   ./play_prologue.sh --editor
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"
UE="${UE_ROOT:-$HOME/Unreal/UE_5.9}/Engine/Binaries/Linux/UnrealEditor"
[[ "${1:-}" == "--editor" ]] && exec "$UE" "$P/BelowBroadway.uproject" -vulkan
exec "$UE" "$P/BelowBroadway.uproject" "/Game/Maps/${1:-L_Prologue_TheCage}" -game -vulkan -ResX=1920 -ResY=1080 -windowed
