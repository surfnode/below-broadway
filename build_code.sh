#!/usr/bin/env bash
# Compile the C++ module. -NoUBA: the UBA sandbox cannot run `rm` in the post-link script on this machine, so links fail with it.
P="$(cd "$(dirname "$0")" && pwd)"
exec "${UE_ROOT:-$HOME/Unreal/UE_5.9}/Engine/Build/BatchFiles/Linux/Build.sh" BelowBroadwayEditor Linux Development -project="$P/BelowBroadway.uproject" -waitmutex -NoUBA "$@"
