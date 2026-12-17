$ErrorActionPreference = "Stop"

Write-Host "Abrindo Threshold Playground em http://localhost:8000 (Ctrl+C para parar)"

docker run --rm -it `
    -p 8000:8000 `
    -v "${PWD}:/app" `
    opencv-interpolation `
    python web_threshold.py
