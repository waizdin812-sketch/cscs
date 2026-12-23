#!/bin/bash
set -euo pipefail
cd /opt/Ridge
exec /opt/UE561/Engine/Binaries/Linux/UnrealEditor "$PWD/Ridge.uproject" /Game/Ridge -game \
-RenderOffscreen -vulkan -sm5 "-graphicsadapter=${RIDGE_ADAPTER:-0}" -NoTrace -NoTraceServer -windowed -NoVSync \
-ResX=1920 -ResY=1080 -ForceRes -neverfirst -unattended -nosplash -nosound \
-NoCrashDialog -NoCrashReportClient -NoLiveCoding -NoEpicPortal -NoAnalytics -NoScreenMessages \
-ddc=InstalledNoZenLocalFallback -NoZenAutoLaunch -NoShaderWorkerTrace -stdout -FullStdOutLogOutput \
-NoLogTimes -NoTextureStreaming -corelimit=24 -benchmark -fps=30 -seconds=19 -SentryDemo -SentrySide -forcelogflush -NoAutoStartTraceServer
