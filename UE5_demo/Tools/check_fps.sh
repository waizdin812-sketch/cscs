#!/bin/bash
set -euo pipefail
cd /opt/Ridge
exec /opt/UE561/Engine/Binaries/Linux/UnrealEditor "$PWD/Ridge.uproject" /Game/Ridge -game \
-RenderOffscreen -vulkan -sm5 "-graphicsadapter=${RIDGE_ADAPTER:-0}" -NoTrace -NoTraceServer -windowed -NoVSync \
-ResX=1920 -ResY=1080 -ForceRes -neverfirst -unattended -nosplash -nosound \
-NoCrashDialog -NoCrashReportClient -NoLiveCoding -NoEpicPortal -NoAnalytics -NoScreenMessages \
-ddc=InstalledNoZenLocalFallback -NoZenAutoLaunch -NoShaderWorkerTrace -stdout -FullStdOutLogOutput \
-forcelogflush -NoLogTimes -NoTextureStreaming -corelimit=24 -benchmark -fps=30 -seconds=12 \
"-ExecCmds=csvprofile start,r.Shadow.Virtual.Enable,r.DynamicGlobalIlluminationMethod,r.Nanite" -NoAutoStartTraceServer \
'-csvExecCmds=139:Shot,142:Input.+key RightMouseButton,159:Shot,161:Input.+key LeftMouseButton,162:Shot,172:Input.-key LeftMouseButton,175:Input.-key RightMouseButton,177:Input.+key R,179:Input.-key R,198:Shot,200:Input.+key W,225:Input.-key W,237:Shot,241:Fly,244:BugItGo 3050 110 375 -6 -17 0,273:Shot,278:Quit'
