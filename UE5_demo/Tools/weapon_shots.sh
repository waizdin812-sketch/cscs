#!/bin/bash
set -euo pipefail
cd /opt/Ridge
exec /opt/UE561/Engine/Binaries/Linux/UnrealEditor "$PWD/Ridge.uproject" /Game/Ridge -game \
-RenderOffscreen -vulkan -sm5 "-graphicsadapter=${RIDGE_ADAPTER:-0}" -NoTrace -NoTraceServer -windowed -NoVSync \
-ResX=1920 -ResY=1080 -ForceRes -neverfirst -unattended -nosplash -nosound \
-NoCrashDialog -NoCrashReportClient -NoLiveCoding -NoEpicPortal -NoAnalytics -NoScreenMessages \
-ddc=InstalledNoZenLocalFallback -NoZenAutoLaunch -NoShaderWorkerTrace -stdout -FullStdOutLogOutput \
 -NoLogTimes -NoTextureStreaming -corelimit=24 -benchmark -fps=30 -seconds=18 \
"-ExecCmds=csvprofile start,r.Shadow.Virtual.Enable,r.DynamicGlobalIlluminationMethod,r.Nanite" -NoAutoStartTraceServer \
'-csvExecCmds=3:r.ScreenPercentage 100,152:Shot,176:Shot,177:Input.+key LeftMouseButton,178:Shot,179:Input.-key LeftMouseButton,182:Input.+key Two,183:Input.-key Two,206:Shot,208:Input.+key LeftMouseButton,209:Shot,210:Input.-key LeftMouseButton,216:Input.+key Four,217:Input.-key Four,243:Shot,246:Input.+key RightMouseButton,264:Shot,265:Input.-key RightMouseButton,271:Input.+key Three,272:Input.-key Three,296:Shot,297:Input.+key LeftMouseButton,298:Input.-key LeftMouseButton,304:Shot,321:Input.+key Five,322:Input.-key Five,346:Shot,347:Input.+key LeftMouseButton,348:Input.-key LeftMouseButton,361:Shot,401:Shot,404:Shot,408:Shot,416:Shot,431:Quit'
