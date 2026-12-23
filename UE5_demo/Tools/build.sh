#!/bin/bash
set -euo pipefail
cd /opt/Ridge
export DOTNET_CLI_HOME=$HOME DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_CLI_TELEMETRY_OPTOUT=1
exec /bin/bash /opt/UE561/Engine/Build/BatchFiles/Linux/Build.sh RidgeEditor Linux Development -Project="$PWD/Ridge.uproject" -NoEngineChanges -NoHotReloadFromIDE -MaxParallelActions=8 -NoUBA
