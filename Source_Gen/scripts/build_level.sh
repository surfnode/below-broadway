#!/usr/bin/env bash
# build_level.sh : import assets / rebuild L_Prologue_TheCage headless. STEPS=t|m|g|l (default l), ONLY=Mesh1,Mesh2 limits glb import.
# STORY=name builds Source_Gen/scripts/stories/<name>.py instead of the prologue level.
P="$(cd "$(dirname "$0")/../.." && pwd)"; L="$P/Source_Gen/ue_build_level.log"
export STEPS="${STEPS:-l}"
timeout "${T:-560}" "${UE_ROOT:-$HOME/Unreal/UE_5.9}/Engine/Binaries/Linux/UnrealEditor-Cmd" "$P/BelowBroadway.uproject" -ExecutePythonScript="$P/Source_Gen/scripts/${STORY:+stories/}${STORY:-ue_build_prologue}.py" "-ini:EditorSettings:[/Script/UnrealEd.CrashReportsPrivacySettings]:bSendUnattendedBugReports=false" -RenderOffscreen -unattended -nosplash -nosound -stdout -FullStdOutLogOutput > "$L" 2>&1
grep -aE 'DONE_|PYFAIL|MISSING|Failed to compile' "$L" | sed -E 's/^\[[^]]*\]\[ *[0-9]+\]//' | cut -c1-300
