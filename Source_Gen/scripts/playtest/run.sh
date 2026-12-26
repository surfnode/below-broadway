#!/usr/bin/env bash
# run.sh <plan file> <out dir> [null]  : drives the real game with injected input. "null" = physics only, no GPU, no shots.
D="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$D/../../.." && pwd)"
export BB_PLAN="$(realpath "$1")"; mkdir -p "$2"; export BB_OUT="$(realpath "$2")"
GFX=(-vulkan -windowed -ResX=1280 -ResY=720); [[ "${3:-}" == null ]] && GFX=(-nullrhi)
GFX+=(${BB_ARGS:-})   # extra engine flags for experiments
[[ -e "${XDG_RUNTIME_DIR:-/tmp}/bb_playtest" ]] || ln -sfn "$D" "${XDG_RUNTIME_DIR:-/tmp}/bb_playtest"   # console `py` cannot take a path with spaces
# Loading Python during the first frames sometimes crashes the renderer (5 of 19 launches; 0 of 24 without this harness, 2026-12-26).
# Only that case is retried: a crash after frame 9 is a real one and stays in the output.
for try in 1 2 3; do
timeout 200 "${UE_ROOT:-$HOME/Unreal/UE_5.9}/Engine/Binaries/Linux/UnrealEditor" "$P/BelowBroadway.uproject" "${BB_MAP:-/Game/Maps/L_Prologue_TheCage}" -game "${GFX[@]}" "-ini:EditorSettings:[/Script/UnrealEd.CrashReportsPrivacySettings]:bSendUnattendedBugReports=false" -nosound -unattended -ExecCmds="py ${XDG_RUNTIME_DIR:-/tmp}/bb_playtest/probe.py" -stdout -FullStdOutLogOutput > "$BB_OUT/run.log" 2>&1
grep -aqE "^\[[^]]*\]\[ *[0-9]\]LogCore: .*(Fatal error|Assertion failed)" "$BB_OUT/run.log" || break
echo "BBNOTE launch crash in the harness, try $try"
done
grep -aE "BB(POS|OVL|TR|ERR|SHOT)" "$BB_OUT/run.log" | sed 's/.*LogPython: //' | uniq
grep -aqE "Signal 11 caught|Assertion failed" "$BB_OUT/run.log" && echo "BBERR game crashed, see $BB_OUT/run.log"
exit 0
