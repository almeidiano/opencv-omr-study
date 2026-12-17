#!/usr/bin/env bash
set -euo pipefail

# Monta a pasta atual em /app para refletir edições no main.py e salvar imagens em output/
docker run --rm \
    -v "$(pwd):/app" \
    opencv-interpolation
