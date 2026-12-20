#!/usr/bin/env bash
set -euo pipefail

# Libera acesso local do Docker ao servidor X11 para exibir janelas (cv2.imshow)
if command -v xhost >/dev/null 2>&1; then
    xhost +local:docker >/dev/null
fi

# Monta a pasta atual em /app para refletir edições no main.py e salvar imagens em output/
docker run --rm \
    -e DISPLAY="${DISPLAY:-:0}" \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    -v "$(pwd):/app" \
    opencv-interpolation
