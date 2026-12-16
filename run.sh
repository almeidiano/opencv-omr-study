#!/usr/bin/env bash
set -euo pipefail

if [ -n "${XAUTHORITY:-}" ] && [ -f "$XAUTHORITY" ]; then
    docker run --rm \
        -e DISPLAY="$DISPLAY" \
        -e XAUTHORITY=/tmp/.Xauthority \
        -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
        -v "$XAUTHORITY:/tmp/.Xauthority:ro" \
        opencv-interpolation
else
    xhost +local:docker >/dev/null
    trap 'xhost -local:docker >/dev/null' EXIT
    docker run --rm \
        -e DISPLAY="$DISPLAY" \
        -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
        opencv-interpolation
fi
