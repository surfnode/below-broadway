#!/usr/bin/env bash
# capture.sh <take> <out dir>  : records one take of the real game (1080p48 frames, UI included, plus the game's own sound mix), then packs it to <out>/<take>.mkv
T="$1"; D="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$D/../../.." && pwd)"; mkdir -p "$2/$T"; O="$(realpath "$2")"
export BB_DIR="$D" BB_TAKE="$T" BB_OUT="$O/$T" BB_FPS="${BB_FPS:-48}" BB_SHOTS="$P/Saved_rec_$T/frames"
L="${XDG_RUNTIME_DIR:-/tmp}/bb_preview"; [[ -e "$L" ]] || ln -sfn "$D" "$L"
GFX=(-vulkan -RenderOffscreen -windowed -ResX="${BB_W:-1920}" -ResY="${BB_H:-1080}"); [[ -n "${BB_DRY:-}" ]] && GFX=(-nullrhi); [[ "${BB_DRY:-}" == sound ]] && GFX=(-vulkan -RenderOffscreen -windowed -ResX=320 -ResY=180)   # BB_DRY=1: choreography only. BB_DRY=sound: no pictures, but render small so people animate and their voices are placed right; sound goes to <out>/<take>.wav; runs repeat exactly, so it also re-records sound for existing pictures
for try in 1 2 3; do
rm -rf "$P/Saved_rec_$T"; mkdir -p "$BB_SHOTS"
timeout "${T_MAX:-1500}" "${UE_ROOT:-$HOME/Unreal/UE_5.9}/Engine/Binaries/Linux/UnrealEditor" "$P/BelowBroadway.uproject" "${BB_MAP:-/Game/Maps/L_Prologue_TheCage}" -game "${GFX[@]}" -saveddirsuffix="rec_$T" -UseFixedTimeStep -FPS="$BB_FPS" -DeterministicAudio -notexturestreaming "-ini:EditorSettings:[/Script/UnrealEd.CrashReportsPrivacySettings]:bSendUnattendedBugReports=false" -unattended -ExecCmds="py $L/rec.py" -stdout -FullStdOutLogOutput > "$BB_OUT/run.log" 2>&1
grep -aq "BBREC armed" "$BB_OUT/run.log" && ! grep -aqE "Signal 11 caught|Assertion failed|Fatal error" "$BB_OUT/run.log" && break; echo "BBNOTE $T crashed, try $try"
done
grep -aE "BB(REC|MARK|NOTE|ERR)" "$BB_OUT/run.log" | sed 's/.*LogPython: //'; W="$P/Saved_rec_$T/BouncedWavFiles/audio.wav"
[[ -n "${BB_DRY:-}" ]] && { cp "$W" "$O/$T.wav"; rm -rf "$P/Saved_rec_$T"; exit 0; }
read -r N < "$BB_OUT/range.txt" && ffmpeg -v error -y -framerate "$BB_FPS" -i "$BB_SHOTS/%05d.bmp" -i "$W" -frames:v $N -c:v hevc_nvenc -preset p5 -rc constqp -qp 12 -pix_fmt yuv444p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv -c:a pcm_s16le "$O/$T.mkv" && rm -rf "$P/Saved_rec_$T" && ffprobe -v error -show_entries stream=codec_type,duration,nb_read_frames:format=duration -of compact "$O/$T.mkv"
