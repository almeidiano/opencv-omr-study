#!/usr/bin/env bash
set -euo pipefail

echo "Abrindo Threshold Playground em http://localhost:8000 (Ctrl+C para parar)"

docker run --rm -it \
    -p 8000:8000 \
    -v "$(pwd):/app" \
    opencv-interpolation \
    python web_threshold.py
