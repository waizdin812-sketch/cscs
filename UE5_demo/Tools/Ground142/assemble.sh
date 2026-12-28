#!/bin/bash
# Emit a UE PythonScript commandlet input on stdout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
source_file="$here/../IslandFabric/materials.py"
sed '/^# The first two UVs/,$d' "$source_file"
sed -n '/^normal="""/,/^"""$/p' "$source_file"
cat "$here/ground_material.py"
