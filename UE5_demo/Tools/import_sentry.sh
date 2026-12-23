#!/bin/bash
set -euo pipefail
cd /opt/Ridge
export SDL_AUDIODRIVER=dummy
exec /opt/UE561/Engine/Binaries/Linux/UnrealEditor "$PWD/Ridge.uproject" -run=pythonscript '-ini:Engine:[SystemSettings]:Interchange.FeatureFlags.Import.FBX=False' -script="$PWD/Tools/import_sentry.py" -nullrhi -AllowCommandletAudio -AudioMixer -AudioMixerPlatform=AudioMixerNull -unattended -neverfirst -nop4 -NoTrace -NoTraceServer -NoAutoStartTraceServer -NoZenAutoLaunch -ddc=InstalledNoZenLocalFallback -NoAnalytics -NoCrashReportClient -stdout -FullStdOutLogOutput -corelimit=18 -LogCmds="LogEditor Warning,LogSavePackage Warning"
