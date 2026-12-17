$ErrorActionPreference = "Stop"

# Monta a pasta atual em /app para refletir edições no main.py e salvar imagens em output/
docker run --rm `
    -v "${PWD}:/app" `
    opencv-interpolation
