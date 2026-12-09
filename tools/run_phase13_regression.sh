#!/usr/bin/env bash
set -euo pipefail

project=$(cd "$(dirname "$0")/.." && pwd)
engine=${GODOT:-godot}
"$engine" --headless --fixed-fps 60 --path "$project" \
	--script res://tests/phase13_regression.gd -- --stage=13
