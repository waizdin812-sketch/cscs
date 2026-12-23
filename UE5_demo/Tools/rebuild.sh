#!/bin/bash
# Run from a fresh target-side work directory, with private temporary/cache paths.
set -euo pipefail
: "${TMPDIR:?}" "${PY:?}"
source_dir=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e scene/Ridge && "$TMPDIR" != /tmp ]]
export TMP="$TMPDIR" TEMP="$TMPDIR" PYTHONDONTWRITEBYTECODE=1
mkdir -p scene/Ridge/Content
cp -r "$source_dir"/{Config,Tools,Source,Ridge.uproject} scene/Ridge/
"$PY" -B "$source_dir/Tools/sources.py"
"$PY" -B "$source_dir/Tools/surfaces.py"
"$PY" -B "$source_dir/Tools/fetch_close.py"
"$PY" -B "$source_dir/Tools/field.py"
"$PY" -B "$source_dir/Tools/field.py" --rig
if [[ ! -f UAL1.glb ]];then
    curl -fsSL --max-time 90 https://github.com/WaviestSun/atelier-packs/releases/download/characters-1/UAL1_Standard.glb -o UAL1.glb
fi
"$PY" -B "$source_dir/Tools/field.py" --sentry
echo "In the isolated UE runtime, run Tools/build.sh, Tools/import.sh Tools/import_rig.sh and Tools/import_sentry.sh in order."

