#!/usr/bin/env bash
# Run the phase-two input/terrain regression in the local project.
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
engine=${GODOT:-godot}
mkdir -p "$project/tmp/phase2"
for test in tests/game_smoke_test.gd tmp/verification/routes.gd tests/terrain_test.gd tests/movement_replay.gd; do
    name=$(basename "$test" .gd)
    "$engine" --headless --fixed-fps 60 --path "$project" --script "res://$test" --log-file "$project/tmp/phase2/$name.log"
done
