#!/bin/bash
# Target-side launcher inside the existing private UE mount namespace.
set -euo pipefail
cd /opt/Ridge
exec /opt/UE561/Engine/Binaries/Linux/UnrealEditor "$PWD/Ridge.uproject" /Game/Ridge -game \
  -RenderOffscreen -vulkan -sm5 -graphicsadapter=0 -NoTrace -NoTraceServer -windowed -NoVSync \
  -ResX=3840 -ResY=2160 -ForceRes -neverfirst -unattended -nosplash -nosound \
  -NoCrashDialog -NoCrashReportClient -NoLiveCoding -NoEpicPortal -NoAnalytics -NoScreenMessages \
  -ddc=InstalledNoZenLocalFallback -NoZenAutoLaunch -NoShaderWorkerTrace \
  -stdout -FullStdOutLogOutput -forcelogflush -NoLogTimes -NoTextureStreaming \
  -corelimit=20 -benchmark -fps=30 -seconds=10 "-ExecCmds=csvprofile start" -NoAutoStartTraceServer \
  '-csvExecCmds=65:Shot,67:Input.+key D,83:Input.-key D,84:Input.+key W,110:Input.-key W,111:Shot,113:BugItGo 280 -548 180 -4 19 0,153:Shot,155:Fly,158:BugItGo 1600 1080 1630 -15 -27 0,205:Shot,209:BugItGo 3010 100 285 1 -17 0,248:Shot,251:Quit'

